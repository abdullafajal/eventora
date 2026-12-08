"""JWT stored in httpOnly cookies, so page scripts can never read the tokens.

Cookies are sent automatically by the browser, therefore CSRF must be enforced.
"""

from typing import Any

from django.conf import settings
from django.http import HttpResponse
from rest_framework.authentication import CSRFCheck
from rest_framework.exceptions import PermissionDenied
from rest_framework.request import Request
from rest_framework_simplejwt.authentication import JWTAuthentication


def enforce_csrf(request: Request) -> None:
    if not isinstance(request, Request):
        raise TypeError("request must be a DRF Request")

    check = CSRFCheck(lambda req: HttpResponse())
    check.process_request(request)
    reason = check.process_view(request, None, (), {})  # type: ignore[arg-type]
    if reason:
        raise PermissionDenied(f"CSRF check failed: {reason}")


class CookieJWTAuthentication(JWTAuthentication):
    def authenticate(self, request: Request) -> tuple[Any, Any] | None:
        raw_token = request.COOKIES.get(settings.AUTH_COOKIE_ACCESS)
        if not raw_token:
            return None
        token = self.get_validated_token(raw_token)  # type: ignore[arg-type]
        user = self.get_user(token)
        enforce_csrf(request)
        return user, token

    def authenticate_header(self, request: Request) -> str:
        return "Cookie"
