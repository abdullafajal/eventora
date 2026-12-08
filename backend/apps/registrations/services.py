import csv
import io
import logging
import secrets
from collections.abc import Iterator
from typing import Any

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import QuerySet

from apps.accounts.models import User
from apps.core.exceptions import BusinessRuleError
from apps.core.models import AuditLog
from apps.core.services import record_audit
from apps.events import selectors as event_selectors
from apps.events.models import Event
from apps.formbuilder.models import FormField
from apps.formbuilder.validation import clean_answers

from .models import Registration
from .tasks import send_confirmation_email

logger = logging.getLogger(__name__)

# No 0/O or 1/I, so codes are easy to read aloud.
CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
CLOSED_MESSAGES = {
    "not_published": "This event is not accepting registrations.",
    "cancelled": "This event has been cancelled.",
    "closed": "Registrations are closed.",
    "not_started": "Registration has not started yet.",
    "ended": "Registration has ended.",
    "no_tickets": "No tickets are available.",
    "full": "All seats are taken.",
}
ALREADY_REGISTERED = "This email is already registered for the event."


def _new_code() -> str:
    return "EV-" + "".join(secrets.choice(CODE_ALPHABET) for _ in range(10))


@transaction.atomic
def register_participant(*, event: Event, ticket_id: int, answers: dict[str, Any]) -> Registration:
    """Register a visitor without ever overbooking.

    The event row is locked first, so registrations for one event run one at a time
    and the seat counts below cannot change under our feet.
    """
    if not isinstance(event, Event):
        raise TypeError("event must be an Event")
    if not isinstance(ticket_id, int) or isinstance(ticket_id, bool):
        raise TypeError("ticket_id must be an integer")
    if not isinstance(answers, dict):
        raise TypeError("answers must be a dict")

    event = Event.objects.select_for_update().get(pk=event.pk)
    tickets = event_selectors.tickets_with_availability(event)
    state = event_selectors.registration_state(event, tickets)
    if state != event_selectors.RegistrationState.OPEN:
        raise BusinessRuleError(CLOSED_MESSAGES[state])

    ticket = next((t for t in tickets if t.pk == ticket_id), None)
    if ticket is None:
        raise ValidationError({"ticket_category": "Choose a valid ticket category."})
    if ticket.remaining <= 0:
        raise BusinessRuleError(f"No seats left in {ticket.name}.")

    snapshot = clean_answers(list(FormField.objects.filter(event=event)), answers)
    by_role = {item["role"]: item["value"] for item in snapshot if item["role"]}

    if Registration.objects.filter(event=event, email__iexact=by_role["email"]).exists():
        raise BusinessRuleError(ALREADY_REGISTERED)
    try:
        registration = Registration.objects.create(
            event=event,
            ticket_category=ticket,
            code=_new_code(),
            full_name=by_role["name"],
            email=by_role["email"],
            phone=by_role.get("phone") or "",
            answers=snapshot,
        )
    except IntegrityError as error:
        raise BusinessRuleError(ALREADY_REGISTERED) from error

    record_audit(AuditLog.Action.CREATE, registration)
    logger.info("Registration created registration_id=%s event_id=%s", registration.pk, event.pk)
    # Queue the email only after the row is committed. robust=True: a broker outage is
    # logged and must not turn a saved registration into an error page.
    transaction.on_commit(lambda: send_confirmation_email.delay(registration.pk), robust=True)
    return registration


def _safe_cell(value: object) -> str:
    """Stop spreadsheet programs from running a participant's text as a formula."""
    if value is None:
        return ""
    text = ", ".join(map(str, value)) if isinstance(value, list) else str(value)
    return f"'{text}" if text.startswith(("=", "+", "-", "@", "\t", "\r")) else text


def export_csv(
    *, event: Event, registrations: QuerySet[Registration], actor: User
) -> Iterator[str]:
    """Audit the export, then yield CSV rows one at a time."""
    if not isinstance(event, Event):
        raise TypeError("event must be an Event")
    if not isinstance(registrations, QuerySet):
        raise TypeError("registrations must be a QuerySet")
    if not isinstance(actor, User):
        raise TypeError("actor must be a User")

    record_audit(AuditLog.Action.EXPORT, event, actor=actor)
    logger.info("Participants exported event_id=%s", event.pk)

    # Columns: every field ever answered, including fields removed from the form later.
    columns: dict[str, str] = {}
    for field in FormField.all_objects.filter(event=event):
        columns[field.key] = f"{field.label} (removed)" if field.is_deleted else field.label

    def line(cells: list[object]) -> str:
        buffer = io.StringIO()
        csv.writer(buffer).writerow([_safe_cell(cell) for cell in cells])
        return buffer.getvalue()

    def rows() -> Iterator[str]:
        yield line(["Registration ID", "Ticket", "Registered at", *columns.values()])
        for item in registrations.iterator(chunk_size=500):
            values = {answer["key"]: answer["value"] for answer in item.answers}
            yield line(
                [
                    item.code,
                    item.ticket_category.name,
                    item.created_at.isoformat(timespec="seconds"),
                    *(values.get(key) for key in columns),
                ]
            )

    return rows()
