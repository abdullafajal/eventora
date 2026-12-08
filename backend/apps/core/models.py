from typing import TYPE_CHECKING, Any, NoReturn

from django.conf import settings
from django.db import models, transaction
from django.utils import timezone

if TYPE_CHECKING:
    from apps.accounts.models import User


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class SoftDeleteQuerySet(models.QuerySet):
    def alive(self) -> models.QuerySet:
        return self.filter(deleted_at__isnull=True)

    def dead(self) -> models.QuerySet:
        return self.filter(deleted_at__isnull=False)

    @transaction.atomic
    def delete(self) -> tuple[int, dict[str, int]]:
        """Soft delete row by row so every deletion gets its own audit entry."""
        count = 0
        for obj in self.alive():
            obj.soft_delete()
            count += 1
        return count, {self.model._meta.label: count}


class ActiveManager(models.Manager.from_queryset(SoftDeleteQuerySet)):  # type: ignore[misc]
    def get_queryset(self) -> models.QuerySet:
        return super().get_queryset().alive()


class SoftDeleteModel(TimeStampedModel):
    """Rows are marked with `deleted_at` instead of being removed.

    Soft delete never cascades on its own: services decide what happens to related rows.
    """

    deleted_at = models.DateTimeField(null=True, blank=True, editable=False, db_index=True)

    objects = ActiveManager()
    all_objects = models.Manager.from_queryset(SoftDeleteQuerySet)()

    class Meta:
        abstract = True

    @property
    def is_deleted(self) -> bool:
        return self.deleted_at is not None

    @transaction.atomic
    def soft_delete(self, actor: "User | None" = None) -> None:
        from .services import record_audit

        if self.is_deleted:
            return
        self.deleted_at = timezone.now()
        self.save(update_fields=["deleted_at", "updated_at"])
        record_audit(AuditLog.Action.DELETE, self, actor=actor)

    @transaction.atomic
    def restore(self, actor: "User | None" = None) -> None:
        from .services import record_audit

        if not self.is_deleted:
            return
        self.deleted_at = None
        self.save(update_fields=["deleted_at", "updated_at"])
        record_audit(AuditLog.Action.RESTORE, self, actor=actor)

    def delete(
        self, using: str | None = None, keep_parents: bool = False
    ) -> tuple[int, dict[str, int]]:
        self.soft_delete()
        return 1, {self._meta.label: 1}

    def hard_delete(self) -> tuple[int, dict[str, int]]:
        """Physically remove the row. Only for deliberate maintenance, never from the API."""
        return super().delete()


class AuditLogQuerySet(models.QuerySet):
    def update(self, **kwargs: Any) -> NoReturn:
        raise TypeError("Audit logs are append-only")

    def delete(self) -> NoReturn:
        raise TypeError("Audit logs are append-only")


class AuditLog(models.Model):
    class Action(models.TextChoices):
        CREATE = "create"
        UPDATE = "update"
        DELETE = "soft_delete"
        RESTORE = "restore"
        PUBLISH = "publish"
        UNPUBLISH = "unpublish"
        CLOSE = "close_registrations"
        REOPEN = "reopen_registrations"
        CANCEL = "cancel"
        LOGIN = "login"
        LOGOUT = "logout"
        EXPORT = "export"

    class ActorType(models.TextChoices):
        USER = "user"
        ANONYMOUS = "anonymous"
        SYSTEM = "system"

    # PROTECT: an account that appears in the audit trail cannot be physically removed.
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT, related_name="+"
    )
    actor_type = models.CharField(max_length=10, choices=ActorType.choices)
    actor_label = models.CharField(max_length=40)
    action = models.CharField(max_length=30, choices=Action.choices)
    object_type = models.CharField(max_length=80)
    object_id = models.CharField(max_length=40)
    changes = models.JSONField(default=dict, blank=True)
    request_id = models.CharField(max_length=32, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = AuditLogQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at", "-id"]
        indexes = [models.Index(fields=["object_type", "object_id"])]

    def __str__(self) -> str:
        return f"{self.actor_label} {self.action} {self.object_type}:{self.object_id}"

    def save(self, *args: Any, **kwargs: Any) -> None:
        if not self._state.adding:
            raise TypeError("Audit logs are append-only")
        super().save(*args, **kwargs)

    def delete(self, *args: Any, **kwargs: Any) -> NoReturn:
        raise TypeError("Audit logs are append-only")
