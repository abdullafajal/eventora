"""Validate a visitor's answers against the event's current form definition."""

import datetime
import math
from typing import Any

from django.core.exceptions import ValidationError
from django.core.validators import validate_email

from apps.core.validators import phone_validator

from .models import FormField

DEFAULT_MAX_LENGTH: dict[str, int] = {FormField.Type.LONG_TEXT: 2000}
SHORT_MAX_LENGTH = 255


def _is_empty(value: object) -> bool:
    return value is None or value == [] or (isinstance(value, str) and not value.strip())


def _clean_text(field: FormField, value: object) -> str:
    if not isinstance(value, str):
        raise ValidationError("Enter text.")
    value = value.strip()
    max_length = field.rules.get("max_length") or DEFAULT_MAX_LENGTH.get(
        field.field_type, SHORT_MAX_LENGTH
    )
    if len(value) > max_length:
        raise ValidationError(f"Use at most {max_length} characters.")
    min_length = field.rules.get("min_length")
    if min_length and len(value) < min_length:
        raise ValidationError(f"Use at least {min_length} characters.")
    return value


def _clean_number(field: FormField, value: object) -> int | float:
    if isinstance(value, bool):
        raise ValidationError("Enter a number.")
    try:
        number = float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError) as error:
        raise ValidationError("Enter a number.") from error
    if not math.isfinite(number):
        raise ValidationError("Enter a number.")
    minimum, maximum = field.rules.get("min"), field.rules.get("max")
    if minimum is not None and number < minimum:
        raise ValidationError(f"Must be at least {minimum}.")
    if maximum is not None and number > maximum:
        raise ValidationError(f"Must be at most {maximum}.")
    return int(number) if number.is_integer() else number


def clean_value(field: FormField, value: object) -> Any:
    """Return the cleaned value of one non-empty answer, or raise ValidationError."""
    if not isinstance(field, FormField):
        raise TypeError("field must be a FormField")

    kind = field.field_type
    if kind == FormField.Type.NUMBER:
        return _clean_number(field, value)
    if kind == FormField.Type.CHECKBOX:
        if not isinstance(value, list) or any(item not in field.options for item in value):
            raise ValidationError("Choose from the listed options.")
        return list(dict.fromkeys(value))
    if kind in {FormField.Type.DROPDOWN, FormField.Type.RADIO}:
        if value not in field.options:
            raise ValidationError("Choose one of the listed options.")
        return value
    if kind == FormField.Type.DATE:
        try:
            return datetime.date.fromisoformat(str(value)).isoformat()
        except ValueError as error:
            raise ValidationError("Enter a valid date (YYYY-MM-DD).") from error

    cleaned = _clean_text(field, value)
    if kind == FormField.Type.EMAIL:
        validate_email(cleaned)
        return cleaned.lower()
    if kind == FormField.Type.PHONE:
        phone_validator(cleaned)
    return cleaned


def clean_answers(fields: list[FormField], answers: dict[str, Any]) -> list[dict[str, Any]]:
    """Return a snapshot of every field with its cleaned value.

    The snapshot keeps label and type, so old registrations stay readable after the
    organizer edits the form. Unknown keys are ignored.
    """
    if not isinstance(fields, list):
        raise TypeError("fields must be a list")
    if not isinstance(answers, dict):
        raise TypeError("answers must be a dict")

    snapshot: list[dict[str, Any]] = []
    errors: dict[str, list[str]] = {}
    for field in fields:
        value = answers.get(field.key)
        if _is_empty(value):
            if field.required:
                errors[field.key] = ["This field is required."]
            value = None
        else:
            try:
                value = clean_value(field, value)
            except ValidationError as error:
                errors[field.key] = error.messages
        snapshot.append(
            {
                "key": field.key,
                "label": field.label,
                "type": field.field_type,
                "role": field.role,
                "value": value,
            }
        )
    if errors:
        raise ValidationError(errors)
    return snapshot
