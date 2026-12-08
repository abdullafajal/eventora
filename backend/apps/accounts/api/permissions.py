from rest_framework.exceptions import NotAuthenticated, PermissionDenied
from rest_framework.permissions import BasePermission
from rest_framework.request import Request
from rest_framework.views import APIView

from apps.accounts.models import Organization, User


class IsActiveOrganization(BasePermission):
    """The user owns an organization that has not been deactivated."""

    message = "An active organization account is required."

    def has_permission(self, request: Request, view: APIView) -> bool:
        organization = getattr(request.user, "organization", None)
        return bool(organization and organization.is_active and not organization.is_deleted)


def current_user(request: Request) -> User:
    """The logged-in user, typed. Raises 401 for anonymous requests."""
    if not isinstance(request, Request):
        raise TypeError("request must be a DRF Request")

    if not isinstance(request.user, User):
        raise NotAuthenticated()
    return request.user


def current_organization(request: Request) -> Organization:
    if not isinstance(request, Request):
        raise TypeError("request must be a DRF Request")

    organization = getattr(current_user(request), "organization", None)
    if organization is None:
        raise PermissionDenied("An active organization account is required.")
    return organization
