import datetime

from django.db.models import Count, Q, QuerySet
from django.db.models.functions import TruncDate

from apps.events.models import Event

from .models import Registration


def participants(
    event: Event,
    *,
    search: str = "",
    ticket_id: int | None = None,
    date_from: datetime.date | None = None,
    date_to: datetime.date | None = None,
) -> QuerySet[Registration]:
    if not isinstance(event, Event):
        raise TypeError("event must be an Event")
    if not isinstance(search, str):
        raise TypeError("search must be a string")
    if ticket_id is not None and (not isinstance(ticket_id, int) or isinstance(ticket_id, bool)):
        raise TypeError("ticket_id must be an integer or None")
    for name, value in (("date_from", date_from), ("date_to", date_to)):
        if value is not None and not isinstance(value, datetime.date):
            raise TypeError(f"{name} must be a date or None")

    result = Registration.objects.filter(event=event).select_related("ticket_category")
    if search:
        result = result.filter(
            Q(full_name__icontains=search)
            | Q(email__icontains=search)
            | Q(phone__icontains=search)
            | Q(code__iexact=search)
        )
    if ticket_id is not None:
        result = result.filter(ticket_category_id=ticket_id)
    if date_from:
        result = result.filter(created_at__date__gte=date_from)
    if date_to:
        result = result.filter(created_at__date__lte=date_to)
    return result


def registrations_over_time(event: Event) -> list[dict[str, object]]:
    if not isinstance(event, Event):
        raise TypeError("event must be an Event")

    rows = (
        Registration.objects.filter(event=event)
        .annotate(day=TruncDate("created_at"))
        .values("day")
        .annotate(count=Count("id"))
        .order_by("day")
    )
    return list(rows)
