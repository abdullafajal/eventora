from typing import TYPE_CHECKING, Any

from django.contrib.auth.base_user import BaseUserManager

from apps.core.models import SoftDeleteQuerySet

if TYPE_CHECKING:
    from .models import User


class UserManager(BaseUserManager.from_queryset(SoftDeleteQuerySet)):  # type: ignore[misc]
    """Active (not soft-deleted) users only, so deleted accounts cannot log in."""

    def get_queryset(self) -> SoftDeleteQuerySet:
        return super().get_queryset().alive()

    def get_by_natural_key(self, email: str | None) -> "User":
        return self.get(email__iexact=email)

    def create_user(self, email: str, password: str | None = None, **extra: Any) -> "User":
        if not isinstance(email, str):
            raise TypeError("email must be a string")
        if password is not None and not isinstance(password, str):
            raise TypeError("password must be a string or None")

        user = self.model(email=self.normalize_email(email).lower(), **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email: str, password: str | None = None, **extra: Any) -> "User":
        extra.update(is_staff=True, is_superuser=True)
        return self.create_user(email, password, **extra)
