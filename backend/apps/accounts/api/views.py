from django.conf import settings
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from rest_framework import status
from rest_framework.generics import RetrieveUpdateAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.serializers import BaseSerializer
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.tokens import RefreshToken

from apps.accounts import services
from apps.accounts.api.permissions import current_organization, current_user
from apps.accounts.models import Organization, User
from apps.core.exceptions import BusinessRuleError

from .permissions import IsActiveOrganization
from .serializers import LoginSerializer, OrganizationSerializer, RegisterSerializer


def set_auth_cookies(response: Response, *, access: str, refresh: str) -> None:
    if not isinstance(response, Response):
        raise TypeError("response must be a Response")
    if not isinstance(access, str):
        raise TypeError("access must be a string")
    if not isinstance(refresh, str):
        raise TypeError("refresh must be a string")

    for name, value, lifetime in (
        (settings.AUTH_COOKIE_ACCESS, access, settings.SIMPLE_JWT["ACCESS_TOKEN_LIFETIME"]),
        (settings.AUTH_COOKIE_REFRESH, refresh, settings.SIMPLE_JWT["REFRESH_TOKEN_LIFETIME"]),
    ):
        response.set_cookie(
            name,
            value,
            max_age=int(lifetime.total_seconds()),  # type: ignore[attr-defined]
            httponly=True,
            secure=settings.AUTH_COOKIE_SECURE,
            samesite="Lax",
        )


def clear_auth_cookies(response: Response) -> None:
    if not isinstance(response, Response):
        raise TypeError("response must be a Response")

    response.delete_cookie(settings.AUTH_COOKIE_ACCESS, samesite="Lax")
    response.delete_cookie(settings.AUTH_COOKIE_REFRESH, samesite="Lax")


def session_response(
    user: User, organization: Organization, status_code: int = status.HTTP_200_OK
) -> Response:
    if not isinstance(user, User):
        raise TypeError("user must be a User")
    if not isinstance(organization, Organization):
        raise TypeError("organization must be an Organization")
    if not isinstance(status_code, int) or isinstance(status_code, bool):
        raise TypeError("status_code must be an integer")

    refresh = RefreshToken.for_user(user)
    response = Response(OrganizationSerializer(organization).data, status=status_code)
    set_auth_cookies(response, access=str(refresh.access_token), refresh=str(refresh))
    return response


@method_decorator(ensure_csrf_cookie, name="get")
class CsrfView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request: Request) -> Response:
        return Response(status=status.HTTP_204_NO_CONTENT)


@method_decorator(csrf_protect, name="dispatch")
class PublicAuthView(APIView):
    """Base for endpoints usable without a session (an expired cookie must not block them)."""

    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_scope: str | None = "auth"


class RegisterView(PublicAuthView):
    def post(self, request: Request) -> Response:
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        organization = services.register_organization(**serializer.validated_data)
        return session_response(organization.owner, organization, status.HTTP_201_CREATED)


class LoginView(PublicAuthView):
    def post(self, request: Request) -> Response:
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = services.login(**serializer.validated_data)
        organization = getattr(user, "organization", None)
        if organization is None:
            raise BusinessRuleError("This account has no organization.", status_code=403)
        return session_response(user, organization)


class RefreshView(PublicAuthView):
    throttle_scope = None

    def post(self, request: Request) -> Response:
        token = request.COOKIES.get(settings.AUTH_COOKIE_REFRESH, "")
        serializer = TokenRefreshSerializer(data={"refresh": token})
        try:
            serializer.is_valid(raise_exception=True)
        except Exception:  # Any invalid, expired or blacklisted token means "log in again".
            response = Response(
                {"detail": "Session expired.", "errors": {}},
                status=status.HTTP_401_UNAUTHORIZED,
            )
            clear_auth_cookies(response)
            return response
        response = Response(status=status.HTTP_204_NO_CONTENT)
        set_auth_cookies(response, **serializer.validated_data)
        return response


class LogoutView(PublicAuthView):
    throttle_scope = None

    def post(self, request: Request) -> Response:
        token = request.COOKIES.get(settings.AUTH_COOKIE_REFRESH)
        if token:
            try:
                services.logout(token)
            except TokenError:
                pass  # Already unusable; clearing the cookies is enough.
        response = Response(status=status.HTTP_204_NO_CONTENT)
        clear_auth_cookies(response)
        return response


class MeView(RetrieveUpdateAPIView):
    serializer_class = OrganizationSerializer
    permission_classes = [IsAuthenticated, IsActiveOrganization]
    http_method_names = ["get", "patch"]

    def get_object(self) -> Organization:
        return current_organization(self.request)

    def perform_update(self, serializer: BaseSerializer) -> None:
        assert isinstance(serializer.instance, Organization)
        services.update_organization(
            serializer.instance, actor=current_user(self.request), **serializer.validated_data
        )
