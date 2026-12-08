from collections.abc import Callable
from typing import Any

from django.contrib.auth.base_user import AbstractBaseUser
from django.contrib.auth.models import PermissionsMixin
from django.core.validators import FileExtensionValidator
from django.db import models

from apps.core.models import SoftDeleteModel
from apps.core.validators import phone_validator, validate_image_size

from .managers import UserManager

IMAGE_VALIDATORS: list[Callable[[Any], None]] = [
    FileExtensionValidator(["jpg", "jpeg", "png", "webp"]),
    validate_image_size,
]


class User(AbstractBaseUser, PermissionsMixin, SoftDeleteModel):
    # Unique across deleted rows too: Django requires a plain unique USERNAME_FIELD,
    # and a deleted account's email should not be silently taken over.
    email = models.EmailField(unique=True)
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    objects = UserManager()  # type: ignore[misc]

    def __str__(self) -> str:
        return self.email


class Organization(SoftDeleteModel):
    owner = models.OneToOneField(User, on_delete=models.PROTECT, related_name="organization")
    name = models.CharField(max_length=150)
    # Subdomain of the public site. Unique even after soft delete, so links are never reused.
    slug = models.SlugField(max_length=50, unique=True)
    phone = models.CharField(max_length=20, validators=[phone_validator])
    description = models.TextField(blank=True, max_length=2000)
    logo = models.ImageField(upload_to="org-logos/", blank=True, validators=IMAGE_VALIDATORS)
    # Platform admins can deactivate an organization.
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name
