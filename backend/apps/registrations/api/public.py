"""The public event payload, shared by the live page and the organizer's preview."""

from typing import Any

from django.shortcuts import get_object_or_404

from apps.core.cache import cached
from apps.events import selectors
from apps.events.cache import PUBLIC_TIMEOUT, public_scope, public_timeout
from apps.events.models import Event
from apps.formbuilder.api.serializers import FormFieldSerializer
from apps.formbuilder.models import FormField
from apps.pages.api.serializers import PageSerializer


def event_payload(event: Event) -> dict[str, Any]:
    """Only fields that are meant to be public are listed here."""
    if not isinstance(event, Event):
        raise TypeError("event must be an Event")

    tickets = selectors.tickets_with_availability(event)
    return {
        "slug": event.slug,
        "name": event.name,
        "description": event.description,
        "category": event.get_category_display(),
        "date": event.date.isoformat(),
        "start_time": event.start_time.strftime("%H:%M"),
        "end_time": event.end_time.strftime("%H:%M"),
        "mode": event.mode,
        "venue": event.venue,
        "organizer_name": event.organizer_name,
        "contact_email": event.contact_email,
        "contact_phone": event.contact_phone,
        "banner": event.banner.url if event.banner else None,
        "logo": event.logo.url if event.logo else None,
        "organization": event.organization.name,
        "organization_slug": event.organization.slug,
        "registration_state": selectors.registration_state(event, tickets),
        "seats_remaining": selectors.seats_remaining(event, tickets),
        "tickets": [
            {
                "id": t.pk,
                "name": t.name,
                "description": t.description,
                "remaining": t.remaining,
            }
            for t in tickets
        ],
        "page": PageSerializer(event.page).data,
        "fields": FormFieldSerializer(FormField.objects.filter(event=event), many=True).data,
    }


def cached_public_payload(slug: str) -> dict[str, Any]:
    """The visitor's view of an event. Raises Http404 (never cached) if not visible."""
    if not isinstance(slug, str):
        raise TypeError("slug must be a string")

    scope = public_scope(slug)
    # Remember how long this event may be cached, alongside the payload itself.
    event_timeout = cached(
        scope,
        "timeout",
        PUBLIC_TIMEOUT,
        lambda: public_timeout(get_object_or_404(selectors.public_events(), slug=slug)),
    )
    return cached(
        scope,
        "payload",
        event_timeout,
        lambda: event_payload(get_object_or_404(selectors.public_events(), slug=slug)),
    )
