"""Read-only numbers for the organization dashboard charts."""

import datetime
from typing import Any

from django.db.models import Count, QuerySet
from django.db.models.functions import TruncDate
from django.utils import timezone

from apps.accounts.models import Organization
from apps.registrations.models import Registration

from .models import Event
from .selectors import seats_remaining, tickets_with_availability

RANGES = (7, 30, 90)
TOP_TICKETS = 3
TOP_EVENTS = 6


def _live_registrations(organization: Organization) -> QuerySet[Registration]:
    if not isinstance(organization, Organization):
        raise TypeError("organization must be an Organization")

    return Registration.objects.filter(
        event__organization=organization, event__deleted_at__isnull=True
    )


def _daily(rows: QuerySet[Registration], start: datetime.date, days: int) -> list[dict[str, Any]]:
    """One entry per day, including days with no registrations."""
    if not isinstance(start, datetime.date):
        raise TypeError("start must be a date")
    if not isinstance(days, int) or isinstance(days, bool):
        raise TypeError("days must be an integer")

    counted = {
        row["day"]: row["count"]
        for row in rows.annotate(day=TruncDate("created_at"))
        .values("day")
        .annotate(count=Count("id"))
        .order_by()
    }
    return [
        {"day": day.isoformat(), "count": counted.get(day, 0)}
        for day in (start + datetime.timedelta(days=i) for i in range(days))
    ]


def _ticket_mix(
    everything: QuerySet[Registration], in_range: QuerySet[Registration]
) -> list[dict[str, Any]]:
    """The biggest categories plus "Other".

    The categories are chosen from all-time totals, so a name keeps its place (and chart
    colour) when the date range changes.
    """
    top = [
        row["ticket_category__name"]
        for row in everything.values("ticket_category__name")
        .annotate(count=Count("id"))
        .order_by("-count", "ticket_category__name")[:TOP_TICKETS]
    ]
    counted = {
        row["ticket_category__name"]: row["count"]
        for row in in_range.values("ticket_category__name").annotate(count=Count("id")).order_by()
    }
    mix = [{"name": name, "count": counted.pop(name, 0), "other": False} for name in top]
    if counted:
        mix.append({"name": "Other", "count": sum(counted.values()), "other": True})
    return mix


def _seats(organization: Organization) -> dict[str, int]:
    """Seats taken and offered across published events that have not happened yet."""
    if not isinstance(organization, Organization):
        raise TypeError("organization must be an Organization")

    taken = total = 0
    for event in Event.objects.filter(
        organization=organization,
        status=Event.Status.PUBLISHED,
        date__gte=timezone.localdate(),
    ):
        tickets = tickets_with_availability(event)
        sold = sum(ticket.sold for ticket in tickets)
        taken += sold
        total += sold + seats_remaining(event, tickets)
    return {"taken": taken, "total": total}


def dashboard_analytics(organization: Organization, days: int) -> dict[str, Any]:
    if not isinstance(organization, Organization):
        raise TypeError("organization must be an Organization")
    if not isinstance(days, int) or isinstance(days, bool):
        raise TypeError("days must be an integer")

    start = timezone.localdate() - datetime.timedelta(days=days - 1)
    everything = _live_registrations(organization)
    in_range = everything.filter(created_at__date__gte=start)
    previous = everything.filter(
        created_at__date__gte=start - datetime.timedelta(days=days),
        created_at__date__lt=start,
    )
    by_event = (
        in_range.values("event_id", "event__name")
        .annotate(count=Count("id"))
        .order_by("-count", "event__name")[:TOP_EVENTS]
    )
    return {
        "days": days,
        "total": in_range.count(),
        "previous_total": previous.count(),
        "daily": _daily(in_range, start, days),
        "ticket_mix": _ticket_mix(everything, in_range),
        "by_event": [
            {"event_id": row["event_id"], "name": row["event__name"], "count": row["count"]}
            for row in by_event
        ],
        "seats": _seats(organization),
    }
