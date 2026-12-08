"""Cache scopes and timeouts for event data."""

from django.utils import timezone

from apps.core.cache import invalidate

from .models import Event

PUBLIC_TIMEOUT = 60
DASHBOARD_TIMEOUT = 60


def public_scope(slug: str) -> str:
    if not isinstance(slug, str):
        raise TypeError("slug must be a string")
    return f"public:{slug}"


def organization_scope(organization_id: int) -> str:
    if not isinstance(organization_id, int) or isinstance(organization_id, bool):
        raise TypeError("organization_id must be an integer")
    return f"org:{organization_id}"


def invalidate_event(event: Event) -> None:
    """Drop everything cached for this event and for its organization's dashboard."""
    if not isinstance(event, Event):
        raise TypeError("event must be an Event")

    invalidate(public_scope(event.slug))
    invalidate(organization_scope(event.organization_id))


def public_timeout(event: Event) -> int:
    """Never cache past the moment registration opens or closes."""
    if not isinstance(event, Event):
        raise TypeError("event must be an Event")

    now = timezone.now()
    upcoming = [
        int((moment - now).total_seconds())
        for moment in (event.registration_start, event.registration_end)
        if moment and moment > now
    ]
    return min([PUBLIC_TIMEOUT, *upcoming])
