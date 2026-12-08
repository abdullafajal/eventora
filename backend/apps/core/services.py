from typing import TYPE_CHECKING, Any

from django.contrib.auth.base_user import AbstractBaseUser
from django.db import models, transaction

from .context import current_context
from .models import AuditLog

if TYPE_CHECKING:
    from apps.accounts.models import User

REDACTED = "[redacted]"
SENSITIVE_KEYS = ("password", "token", "secret")
# Personal data: we record that it changed, not its value.
PERSONAL_KEYS = {"email", "phone", "contact_email", "contact_phone", "answers"}


def _redact(key: str, value: object) -> object:
    if not isinstance(key, str):
        raise TypeError("key must be a string")

    if key in PERSONAL_KEYS or any(word in key for word in SENSITIVE_KEYS):
        return REDACTED
    return value if isinstance(value, (bool, int, float, type(None))) else str(value)[:200]


def record_audit(
    action: str,
    obj: models.Model,
    *,
    actor: "User | None" = None,
    changes: dict[str, Any] | None = None,
) -> AuditLog:
    """Write one audit entry.

    Actor resolution: explicit `actor`, then the current request's user, then
    "anonymous" for an unauthenticated request, else "system" (jobs, commands).
    """
    if not isinstance(action, str):
        raise TypeError("action must be a string")
    if not isinstance(obj, models.Model):
        raise TypeError("obj must be a model instance")
    if actor is not None and not isinstance(actor, AbstractBaseUser):
        raise TypeError("actor must be a user or None")
    if changes is not None and not isinstance(changes, dict):
        raise TypeError("changes must be a dict or None")

    context = current_context.get()
    request = context.request if context else None
    if actor is None and request is not None:
        user = getattr(request, "user", None)
        if user is not None and user.is_authenticated:
            actor = user

    if actor is not None:
        actor_type, label = AuditLog.ActorType.USER, f"user:{actor.pk}"
    elif request is not None:
        actor_type = label = AuditLog.ActorType.ANONYMOUS
    else:
        actor_type = label = AuditLog.ActorType.SYSTEM

    return AuditLog.objects.create(
        actor=actor,
        actor_type=actor_type,
        actor_label=label,
        action=action,
        object_type=obj._meta.label_lower,
        object_id=str(obj.pk),
        changes={key: _redact(key, value) for key, value in (changes or {}).items()},
        request_id=context.request_id if context else "",
        ip_address=request.META.get("REMOTE_ADDR") if request else None,
    )


@transaction.atomic
def create_with_audit[ModelT: models.Model](
    model: type[ModelT], *, actor: "User | None" = None, **data: Any
) -> ModelT:
    if not (isinstance(model, type) and issubclass(model, models.Model)):
        raise TypeError("model must be a model class")

    obj = model(**data)
    obj.full_clean()
    obj.save()
    record_audit(AuditLog.Action.CREATE, obj, actor=actor, changes=data)
    return obj


@transaction.atomic
def update_with_audit[ModelT: models.Model](
    obj: ModelT, *, actor: "User | None" = None, **data: Any
) -> ModelT:
    """Apply changed values only, validate, save and audit the new values."""
    if not isinstance(obj, models.Model):
        raise TypeError("obj must be a model instance")

    changed = {key: value for key, value in data.items() if getattr(obj, key) != value}
    if not changed:
        return obj
    for key, value in changed.items():
        setattr(obj, key, value)
    obj.full_clean()
    obj.save()
    record_audit(AuditLog.Action.UPDATE, obj, actor=actor, changes=changed)
    return obj
