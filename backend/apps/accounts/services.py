import logging
from typing import Any

from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.files import File
from django.db import IntegrityError, transaction
from rest_framework_simplejwt.tokens import RefreshToken

from apps.core.exceptions import BusinessRuleError
from apps.core.models import AuditLog
from apps.core.services import create_with_audit, record_audit, update_with_audit

from .models import Organization, User
from .subdomains import unique_subdomain

logger = logging.getLogger(__name__)

EMAIL_TAKEN = {"email": "An account with this email already exists."}


@transaction.atomic
def register_organization(
    *,
    email: str,
    password: str,
    name: str,
    phone: str,
    description: str = "",
    logo: File | None = None,
) -> Organization:
    for field, value in (
        ("email", email),
        ("password", password),
        ("name", name),
        ("phone", phone),
        ("description", description),
    ):
        if not isinstance(value, str):
            raise TypeError(f"{field} must be a string")
    if logo is not None and not isinstance(logo, File):
        raise TypeError("logo must be a File or None")

    email = email.strip().lower()
    if User.all_objects.filter(email=email).exists():
        raise ValidationError(EMAIL_TAKEN)
    try:
        validate_password(password, User(email=email))
    except ValidationError as error:
        raise ValidationError({"password": error.messages}) from error

    try:
        user = User.objects.create_user(email=email, password=password)
    except IntegrityError as error:  # Two sign-ups with the same email at the same moment.
        raise ValidationError(EMAIL_TAKEN) from error

    record_audit(AuditLog.Action.CREATE, user, actor=user)
    logger.info("Organization account created user_id=%s", user.pk)
    return create_with_audit(
        Organization,
        actor=user,
        owner=user,
        name=name,
        slug=unique_subdomain(
            name, lambda label: Organization.all_objects.filter(slug=label).exists()
        ),
        phone=phone,
        description=description,
        logo=logo,
    )


def update_organization(organization: Organization, *, actor: User, **data: Any) -> Organization:
    if not isinstance(organization, Organization):
        raise TypeError("organization must be an Organization")
    if not isinstance(actor, User):
        raise TypeError("actor must be a User")

    return update_with_audit(organization, actor=actor, **data)


def login(*, email: str, password: str) -> User:
    if not isinstance(email, str):
        raise TypeError("email must be a string")
    if not isinstance(password, str):
        raise TypeError("password must be a string")

    user = authenticate(email=email, password=password)
    if user is None:
        logger.warning("Failed login attempt")  # No email: logs must not hold personal data.
        raise BusinessRuleError("Invalid email or password.", status_code=400)
    organization = getattr(user, "organization", None)
    if organization is not None and not organization.is_active:
        logger.warning("Login blocked for deactivated organization user_id=%s", user.pk)
        raise BusinessRuleError("This organization has been deactivated.", status_code=403)
    record_audit(AuditLog.Action.LOGIN, user, actor=user)
    return user


def logout(raw_refresh_token: str) -> None:
    """Blacklist the refresh token so it cannot be used again."""
    if not isinstance(raw_refresh_token, str):
        raise TypeError("raw_refresh_token must be a string")

    token = RefreshToken(raw_refresh_token)  # type: ignore[arg-type]  # Stub is too narrow.
    token.blacklist()
    user = User.objects.filter(pk=token["user_id"]).first()
    if user:
        record_audit(AuditLog.Action.LOGOUT, user, actor=user)
