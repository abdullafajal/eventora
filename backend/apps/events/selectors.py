"""Read-only queries for events. Nothing here changes data."""

from django.db.models import Count, Q, QuerySet
from django.utils import timezone

from apps.accounts.models import Organization
from apps.registrations.models import Registration
from apps.sites.selectors import site_document

from .models import Event, TicketCategory

LIVE_REGISTRATION = Q(registrations__deleted_at__isnull=True)


class RegistrationState:
    OPEN = "open"
    NOT_PUBLISHED = "not_published"
    CANCELLED = "cancelled"
    CLOSED = "closed"
    NOT_STARTED = "not_started"
    ENDED = "ended"
    NO_TICKETS = "no_tickets"
    FULL = "full"


def events_for_organization(organization: Organization) -> QuerySet[Event]:
    """The only way the dashboard loads events, so one organization never sees another's."""
    if not isinstance(organization, Organization):
        raise TypeError("organization must be an Organization")

    return Event.objects.filter(organization=organization).annotate(
        registration_count=Count("registrations", filter=LIVE_REGISTRATION)
    )


def public_events() -> QuerySet[Event]:
    """Events visible to visitors: published or cancelled, from active organizations."""
    return Event.objects.filter(
        status__in=[Event.Status.PUBLISHED, Event.Status.CANCELLED],
        organization__is_active=True,
        organization__deleted_at__isnull=True,
    ).select_related("organization")


def tickets_with_availability(event: Event) -> list[TicketCategory]:
    """Ticket categories with `sold` and `remaining` attributes."""
    if not isinstance(event, Event):
        raise TypeError("event must be an Event")

    tickets = list(
        TicketCategory.objects.filter(event=event).annotate(
            sold=Count("registrations", filter=LIVE_REGISTRATION)
        )
    )
    for ticket in tickets:
        ticket.remaining = max(ticket.quantity - ticket.sold, 0)
    return tickets


def seats_remaining(event: Event, tickets: list[TicketCategory]) -> int:
    """Seats left overall: limited by both the ticket quantities and the event capacity."""
    if not isinstance(event, Event):
        raise TypeError("event must be an Event")
    if not isinstance(tickets, list):
        raise TypeError("tickets must be a list")

    remaining = sum(ticket.remaining for ticket in tickets)
    if event.capacity is not None:
        total = Registration.objects.filter(event=event).count()
        remaining = min(remaining, max(event.capacity - total, 0))
    return remaining


def registration_state(event: Event, tickets: list[TicketCategory]) -> str:
    """Whether a visitor can register now, and if not, why."""
    if not isinstance(event, Event):
        raise TypeError("event must be an Event")
    if not isinstance(tickets, list):
        raise TypeError("tickets must be a list")

    now = timezone.now()
    if event.status == Event.Status.CANCELLED:
        return RegistrationState.CANCELLED
    if event.status != Event.Status.PUBLISHED:
        return RegistrationState.NOT_PUBLISHED
    if event.registrations_closed:
        return RegistrationState.CLOSED
    if event.registration_start and now < event.registration_start:
        return RegistrationState.NOT_STARTED
    # Without an explicit end date, registration stops after the event day.
    if (event.registration_end and now > event.registration_end) or (
        event.date < timezone.localdate()
    ):
        return RegistrationState.ENDED
    if not tickets:
        return RegistrationState.NO_TICKETS
    if seats_remaining(event, tickets) <= 0:
        return RegistrationState.FULL
    return RegistrationState.OPEN


def dashboard_summary(organization: Organization) -> dict[str, object]:
    if not isinstance(organization, Organization):
        raise TypeError("organization must be an Organization")

    today = timezone.localdate()
    events = events_for_organization(organization)
    registrations = Registration.objects.filter(
        event__organization=organization, event__deleted_at__isnull=True
    )
    return {
        "total_events": events.count(),
        "active_events": events.filter(status=Event.Status.PUBLISHED, date__gte=today).count(),
        "total_registrations": registrations.count(),
        "upcoming_events": events.filter(date__gte=today).order_by("date", "start_time")[:5],
        "past_events": events.filter(date__lt=today).order_by("-date")[:5],
        "recent_registrations": registrations.select_related("event", "ticket_category")[:8],
    }


def public_organization(slug: str) -> Organization | None:
    if not isinstance(slug, str):
        raise TypeError("slug must be a string")

    return Organization.objects.filter(slug=slug, is_active=True).first()


def _event_card(event: Event) -> dict[str, object]:
    if not isinstance(event, Event):
        raise TypeError("event must be an Event")

    tickets = tickets_with_availability(event)
    return {
        "slug": event.slug,
        "name": event.name,
        "summary": event.description[:180],
        "category": event.get_category_display(),
        "date": event.date.isoformat(),
        "start_time": event.start_time.strftime("%H:%M"),
        "mode": event.mode,
        "venue": event.venue,
        "banner": event.banner.url if event.banner else None,
        "registration_state": registration_state(event, tickets),
        "seats_remaining": seats_remaining(event, tickets),
    }


def organization_site(organization: Organization) -> dict[str, object]:
    """Everything shown on an organization's public site: published events only."""
    if not isinstance(organization, Organization):
        raise TypeError("organization must be an Organization")

    today = timezone.localdate()
    published = Event.objects.filter(organization=organization, status=Event.Status.PUBLISHED)
    return {
        **site_document(organization),
        "name": organization.name,
        "slug": organization.slug,
        "description": organization.description,
        "logo": organization.logo.url if organization.logo else None,
        "upcoming": [
            _event_card(e) for e in published.filter(date__gte=today).order_by("date")[:24]
        ],
        "past": [_event_card(e) for e in published.filter(date__lt=today).order_by("-date")[:12]],
    }
