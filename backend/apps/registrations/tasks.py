import logging
from smtplib import SMTPException

from celery import shared_task
from django.conf import settings
from django.core.mail import EmailMessage

from .models import Registration
from .tickets import render_ticket, ticket_url

logger = logging.getLogger(__name__)


@shared_task(
    autoretry_for=(SMTPException, OSError),
    retry_backoff=True,
    retry_kwargs={"max_retries": 5},
)
def send_confirmation_email(registration_id: int) -> None:
    if not isinstance(registration_id, int) or isinstance(registration_id, bool):
        raise TypeError("registration_id must be an integer")

    registration = (
        Registration.objects.select_related("event", "ticket_category")
        .filter(pk=registration_id)
        .first()
    )
    if registration is None:
        logger.warning("Confirmation email skipped, registration_id=%s missing", registration_id)
        return

    event = registration.event
    where = event.venue if event.mode == event.Mode.OFFLINE else event.online_url or "Online"
    body = (
        f"Hi {registration.full_name},\n\n"
        f"Your registration for {event.name} is confirmed.\n\n"
        f"Registration ID: {registration.code}\n"
        f"Ticket: {registration.ticket_category.name}\n"
        f"Date: {event.date:%d %B %Y}, {event.start_time:%H:%M} - {event.end_time:%H:%M}\n"
        f"Venue: {where}\n\n"
        f"Your ticket with QR code is attached. You can also view it here:\n"
        f"{ticket_url(registration)}\n\n"
        f"Sent by {settings.SITE_NAME}\n"
    )
    message = EmailMessage(
        f"You are registered: {event.name}",
        body,
        settings.DEFAULT_FROM_EMAIL,
        [registration.email],
    )
    message.attach(f"ticket-{registration.code}.png", render_ticket(registration), "image/png")
    message.send()
    logger.info("Confirmation email sent registration_id=%s", registration_id)
