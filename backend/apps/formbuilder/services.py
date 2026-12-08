import logging
import secrets
from typing import TYPE_CHECKING, Any

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Max
from django.utils.text import slugify

from apps.accounts.models import User
from apps.core.exceptions import BusinessRuleError
from apps.core.models import AuditLog
from apps.core.services import create_with_audit, record_audit, update_with_audit

from .models import FormField

if TYPE_CHECKING:
    from apps.events.models import Event

logger = logging.getLogger(__name__)

MAX_FIELDS = 30
DEFAULT_FIELDS: list[dict[str, Any]] = [
    {"label": "Full name", "field_type": "short_text", "required": True, "role": "name"},
    {"label": "Email", "field_type": "email", "required": True, "role": "email"},
    {"label": "Phone", "field_type": "phone", "required": True, "role": "phone"},
]


def _check_label(event_id: int, label: str, exclude_id: int | None = None) -> None:
    """Two live fields with the same label would be indistinguishable in exports."""
    if not isinstance(event_id, int) or isinstance(event_id, bool):
        raise TypeError("event_id must be an integer")
    if not isinstance(label, str):
        raise TypeError("label must be a string")
    if exclude_id is not None and (not isinstance(exclude_id, int) or isinstance(exclude_id, bool)):
        raise TypeError("exclude_id must be an integer or None")

    same = FormField.objects.filter(event_id=event_id, label__iexact=label.strip())
    if same.exclude(pk=exclude_id).exists():
        raise ValidationError({"label": f'A field named "{label.strip()}" already exists.'})


def _check_definition(field_type: str, options: list[str], rules: dict[str, Any]) -> None:
    if not isinstance(field_type, str):
        raise TypeError("field_type must be a string")
    if not isinstance(options, list):
        raise TypeError("options must be a list")
    if not isinstance(rules, dict):
        raise TypeError("rules must be a dict")

    if field_type in FormField.CHOICE_TYPES and not options:
        raise ValidationError({"options": "Add at least one option."})
    if len(set(options)) != len(options):
        raise ValidationError({"options": "Options must be different from each other."})
    for low, high, message in (
        ("min", "max", "Minimum cannot be greater than maximum."),
        ("min_length", "max_length", "Min length cannot be greater than max length."),
    ):
        if rules.get(low) is not None and rules.get(high) is not None:
            if rules[low] > rules[high]:
                raise ValidationError({"rules": message})


@transaction.atomic
def add_field(*, event: "Event", actor: User, **data: Any) -> FormField:
    from apps.events.models import Event  # Local import: events.services imports this module.

    if not isinstance(event, Event):
        raise TypeError("event must be an Event")
    if not isinstance(actor, User):
        raise TypeError("actor must be a User")

    fields = FormField.objects.filter(event=event)
    if fields.count() >= MAX_FIELDS:
        raise BusinessRuleError(f"A form can have at most {MAX_FIELDS} fields.")
    data.setdefault("options", [])
    data.setdefault("rules", {})
    if data["field_type"] not in FormField.CHOICE_TYPES:
        data["options"] = []
    data["label"] = data["label"].strip()
    _check_label(event.pk, data["label"])
    _check_definition(data["field_type"], data["options"], data["rules"])

    last = fields.aggregate(last=Max("position"))["last"]
    key = f"{slugify(data['label'])[:40] or 'field'}-{secrets.token_hex(3)}"
    return create_with_audit(
        FormField,
        actor=actor,
        event=event,
        key=key,
        position=0 if last is None else last + 1,
        **data,
    )


@transaction.atomic
def create_default_fields(*, event: "Event", actor: User) -> None:
    for definition in DEFAULT_FIELDS:
        add_field(event=event, actor=actor, **definition)


def update_field(field: FormField, *, actor: User, **data: Any) -> FormField:
    if not isinstance(field, FormField):
        raise TypeError("field must be a FormField")
    if not isinstance(actor, User):
        raise TypeError("actor must be a User")

    if field.is_locked and (
        data.get("required") is False
        or data.get("field_type", field.field_type) != field.field_type
    ):
        raise BusinessRuleError("Full name and email are always required and keep their type.")
    if field.role and data.get("field_type", field.field_type) != field.field_type:
        raise BusinessRuleError("The type of a built-in field cannot be changed.")
    field_type = data.get("field_type", field.field_type)
    if field_type not in FormField.CHOICE_TYPES:
        data["options"] = []
    _check_definition(
        field_type, data.get("options", field.options), data.get("rules", field.rules)
    )
    if "label" in data:
        data["label"] = data["label"].strip()
        _check_label(field.event_id, data["label"], exclude_id=field.pk)
    return update_with_audit(field, actor=actor, **data)


def delete_field(field: FormField, *, actor: User) -> None:
    if not isinstance(field, FormField):
        raise TypeError("field must be a FormField")
    if not isinstance(actor, User):
        raise TypeError("actor must be a User")

    if field.is_locked:
        raise BusinessRuleError("Full name and email cannot be removed.")
    field.soft_delete(actor=actor)


@transaction.atomic
def reorder_fields(*, event: "Event", actor: User, ids: list[int]) -> None:
    if not isinstance(actor, User):
        raise TypeError("actor must be a User")
    if not isinstance(ids, list):
        raise TypeError("ids must be a list")

    from apps.events.cache import invalidate_event  # Local: events.services imports us.

    fields = {f.pk: f for f in FormField.objects.select_for_update().filter(event=event)}
    if sorted(ids) != sorted(fields):
        raise ValidationError({"ids": "Send every field id of this form exactly once."})
    for position, pk in enumerate(ids):
        fields[pk].position = position
    # bulk_update skips save hooks, so the action is audited once on the event.
    FormField.objects.bulk_update(fields.values(), ["position"])
    invalidate_event(event)
    record_audit(AuditLog.Action.UPDATE, event, actor=actor, changes={"field_order": ids})
