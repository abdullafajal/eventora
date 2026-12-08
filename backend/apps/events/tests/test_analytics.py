from collections.abc import Callable

import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from apps.accounts.models import Organization
from apps.events.models import Event

from .test_flow import add_ticket, event, publish, register  # noqa: F401

pytestmark = pytest.mark.django_db


def test_analytics_counts_and_is_fresh(org_api: APIClient, event: Event) -> None:  # noqa: F811
    url = reverse("dashboard-analytics")
    ticket = add_ticket(org_api, event, quantity=10)
    publish(org_api, event)
    assert org_api.get(url, {"days": 7}).data["total"] == 0

    register(event, ticket, "a@example.com")
    data = org_api.get(url, {"days": 7}).data

    assert (data["total"], data["previous_total"]) == (1, 0)
    assert len(data["daily"]) == 7 and data["daily"][-1]["count"] == 1
    assert data["ticket_mix"] == [{"name": "General", "count": 1, "other": False}]
    assert data["by_event"][0]["count"] == 1
    assert data["seats"] == {"taken": 1, "total": 10}


def test_analytics_is_private_and_validates_range(
    org_api: APIClient,
    event: Event,  # noqa: F811
    make_org: Callable[..., Organization],
) -> None:
    url = reverse("dashboard-analytics")
    ticket = add_ticket(org_api, event)
    publish(org_api, event)
    register(event, ticket, "a@example.com")
    other = APIClient()
    other.force_authenticate(make_org("other@example.com", "Other").owner)

    assert other.get(url).data["total"] == 0
    assert APIClient().get(url).status_code == 401
    assert org_api.get(url, {"days": 5000}).status_code == 400
