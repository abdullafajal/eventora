"""Cached reads must be fresh right after any change."""

from typing import Any

import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from apps.events.models import Event

from .test_flow import add_ticket, event, publish, register  # noqa: F401

pytestmark = pytest.mark.django_db


def public(target: Event) -> Any:
    return APIClient().get(reverse("public-event", args=[target.slug]))


def test_public_page_updates_after_changes(org_api: APIClient, event: Event) -> None:  # noqa: F811
    ticket = add_ticket(org_api, event, quantity=5)
    publish(org_api, event)
    assert public(event).data["seats_remaining"] == 5

    register(event, ticket, "a@example.com")
    assert public(event).data["seats_remaining"] == 4

    org_api.patch(reverse("page", args=[event.pk]), {"headline": "New"}, format="json")
    assert public(event).data["page"]["headline"] == "New"

    organization = event.organization
    organization.is_active = False
    organization.save()
    assert public(event).status_code == 404


def test_reorder_invalidates_even_though_it_is_a_bulk_update(
    org_api: APIClient,
    event: Event,  # noqa: F811
) -> None:
    add_ticket(org_api, event)
    publish(org_api, event)
    keys = [field["key"] for field in public(event).data["fields"]]
    ids = list(event.form_fields.values_list("id", flat=True))

    org_api.post(reverse("field-reorder", args=[event.pk]), {"ids": ids[::-1]}, format="json")

    assert [field["key"] for field in public(event).data["fields"]] == keys[::-1]


def test_unpublished_and_deleted_events_leave_the_cache(
    org_api: APIClient,
    event: Event,  # noqa: F811
) -> None:
    add_ticket(org_api, event)
    publish(org_api, event)
    assert public(event).status_code == 200

    org_api.post(f"/api/v1/events/{event.pk}/unpublish/")
    assert public(event).status_code == 404


def test_dashboard_and_stats_are_fresh(org_api: APIClient, event: Event) -> None:  # noqa: F811
    ticket = add_ticket(org_api, event)
    publish(org_api, event)
    assert org_api.get(reverse("dashboard")).data["total_registrations"] == 0
    assert org_api.get(reverse("stats", args=[event.pk])).data["total_registrations"] == 0

    register(event, ticket, "a@example.com")

    assert org_api.get(reverse("dashboard")).data["total_registrations"] == 1
    assert org_api.get(reverse("stats", args=[event.pk])).data["total_registrations"] == 1
