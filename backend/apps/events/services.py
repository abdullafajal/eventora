"""All writes for events and ticket categories."""

import logging
import secrets
from typing import Any

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.utils.text import slugify

from apps.accounts.models import Organization, User
from apps.core.exceptions import BusinessRuleError
from apps.core.models import AuditLog
from apps.core.services import create_with_audit, record_audit, update_with_audit
from apps.formbuilder import services as form_services
from apps.pages import services as page_services

from .models import Event, TicketCategory

logger = logging.getLogger(__name__)


def _unique_slug(name: str) -> str:
    if not isinstance(name, str):
        raise TypeError("name must be a string")

    base = slugify(name)[:150] or "event"
    slug = base
    while Event.all_objects.filter(slug=slug).exists():
        slug = f"{base}-{secrets.token_hex(2)}"
    return slug


def _validate_event(data: dict[str, Any], event: Event | None = None) -> None:
    """Cross-field rules. For updates, missing values come from the existing event."""
    if not isinstance(data, dict):
        raise TypeError("data must be a dict")
    if event is not None and not isinstance(event, Event):
        raise TypeError("event must be an Event or None")

    def value(key: str) -> Any:
        return data[key] if key in data else getattr(event, key, None)

    errors: dict[str, str] = {}
    start, end = value("start_time"), value("end_time")
    if start and end and end <= start:
        errors["end_time"] = "End time must be after the start time."
    if value("mode") == Event.Mode.OFFLINE and not value("venue"):
        errors["venue"] = "Venue is required for an offline event."
    opens, closes = value("registration_start"), value("registration_end")
    if opens and closes and closes <= opens:
        errors["registration_end"] = "Registration must end after it starts."
    if value("capacity") == 0:
        errors["capacity"] = "Capacity must be at least 1, or empty for no limit."
    if errors:
        raise ValidationError(errors)


@transaction.atomic
def create_event(*, organization: Organization, actor: User, **data: Any) -> Event:
    """Create the event together with its default landing page and registration form."""
    if not isinstance(organization, Organization):
        raise TypeError("organization must be an Organization")
    if not isinstance(actor, User):
        raise TypeError("actor must be a User")

    _validate_event(data)
    event = create_with_audit(
        Event,
        actor=actor,
        organization=organization,
        slug=_unique_slug(data["name"]),
        **data,
    )
    page_services.create_default_page(event=event, actor=actor)
    form_services.create_default_fields(event=event, actor=actor)
    logger.info("Event created event_id=%s organization_id=%s", event.pk, organization.pk)
    return event


@transaction.atomic
def update_event(event: Event, *, actor: User, **data: Any) -> Event:
    if not isinstance(event, Event):
        raise TypeError("event must be an Event")
    if not isinstance(actor, User):
        raise TypeError("actor must be a User")

    _validate_event(data, event)
    return update_with_audit(event, actor=actor, **data)


@transaction.atomic
def _set_state(event: Event, *, actor: User, action: str, **changes: Any) -> Event:
    if not isinstance(event, Event):
        raise TypeError("event must be an Event")
    if not isinstance(actor, User):
        raise TypeError("actor must be a User")
    if not isinstance(action, str):
        raise TypeError("action must be a string")

    for key, value in changes.items():
        setattr(event, key, value)
    event.save(update_fields=[*changes, "updated_at"])
    record_audit(action, event, actor=actor, changes=changes)
    logger.info("Event %s event_id=%s", action, event.pk)
    return event


def _ensure_not_cancelled(event: Event) -> None:
    if not isinstance(event, Event):
        raise TypeError("event must be an Event")

    if event.status == Event.Status.CANCELLED:
        raise BusinessRuleError("This event has been cancelled.")


def publish_event(event: Event, *, actor: User) -> Event:
    _ensure_not_cancelled(event)
    if not event.ticket_categories.filter(deleted_at__isnull=True).exists():
        raise BusinessRuleError("Add at least one ticket category before publishing.")
    return _set_state(
        event, actor=actor, action=AuditLog.Action.PUBLISH, status=Event.Status.PUBLISHED
    )


def unpublish_event(event: Event, *, actor: User) -> Event:
    _ensure_not_cancelled(event)
    return _set_state(
        event, actor=actor, action=AuditLog.Action.UNPUBLISH, status=Event.Status.DRAFT
    )


def close_registrations(event: Event, *, actor: User) -> Event:
    _ensure_not_cancelled(event)
    return _set_state(event, actor=actor, action=AuditLog.Action.CLOSE, registrations_closed=True)


def reopen_registrations(event: Event, *, actor: User) -> Event:
    _ensure_not_cancelled(event)
    return _set_state(event, actor=actor, action=AuditLog.Action.REOPEN, registrations_closed=False)


def cancel_event(event: Event, *, actor: User) -> Event:
    _ensure_not_cancelled(event)
    return _set_state(
        event, actor=actor, action=AuditLog.Action.CANCEL, status=Event.Status.CANCELLED
    )


def delete_event(event: Event, *, actor: User) -> None:
    """Soft delete the event only.

    Its page, form, tickets and registrations are reached through the event, so they
    become hidden with it and come back if the event is restored.
    """
    if not isinstance(event, Event):
        raise TypeError("event must be an Event")
    if not isinstance(actor, User):
        raise TypeError("actor must be a User")

    event.soft_delete(actor=actor)
    logger.info("Event deleted event_id=%s", event.pk)


def create_ticket(*, event: Event, actor: User, **data: Any) -> TicketCategory:
    if not isinstance(event, Event):
        raise TypeError("event must be an Event")
    if not isinstance(actor, User):
        raise TypeError("actor must be a User")

    try:
        return create_with_audit(TicketCategory, actor=actor, event=event, **data)
    except IntegrityError as error:
        raise ValidationError({"name": "This ticket category already exists."}) from error


@transaction.atomic
def update_ticket(ticket: TicketCategory, *, actor: User, **data: Any) -> TicketCategory:
    if not isinstance(ticket, TicketCategory):
        raise TypeError("ticket must be a TicketCategory")
    if not isinstance(actor, User):
        raise TypeError("actor must be a User")

    # Lock the event so no registration slips in while the quantity changes.
    Event.objects.select_for_update().get(pk=ticket.event_id)
    sold = ticket.registrations.filter(deleted_at__isnull=True).count()
    if "quantity" in data and data["quantity"] < sold:
        raise ValidationError({"quantity": f"{sold} seats are already taken."})
    return update_with_audit(ticket, actor=actor, **data)


@transaction.atomic
def delete_ticket(ticket: TicketCategory, *, actor: User) -> None:
    if not isinstance(ticket, TicketCategory):
        raise TypeError("ticket must be a TicketCategory")
    if not isinstance(actor, User):
        raise TypeError("actor must be a User")

    event = Event.objects.select_for_update().get(pk=ticket.event_id)
    if ticket.registrations.filter(deleted_at__isnull=True).exists():
        raise BusinessRuleError("This category has registrations and cannot be deleted.")
    if (
        event.status == Event.Status.PUBLISHED
        and event.ticket_categories.filter(deleted_at__isnull=True).count() == 1
    ):
        raise BusinessRuleError("A published event needs at least one ticket category.")
    ticket.soft_delete(actor=actor)
