import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from apps.accounts.models import Organization
from apps.accounts.subdomains import unique_subdomain
from apps.events.models import Event

from .test_flow import add_ticket, event, publish  # noqa: F401

pytestmark = pytest.mark.django_db


def test_subdomain_is_safe_unique_and_not_reserved() -> None:
    assert unique_subdomain("Acme_Tech  Club!", lambda label: False) == "acme-tech-club"
    assert unique_subdomain("admin", lambda label: False).startswith("admin-")
    assert unique_subdomain("acme", lambda label: label == "acme").startswith("acme-")


def test_site_lists_only_published_events_and_stays_fresh(
    org_api: APIClient,
    event: Event,  # noqa: F811
    organization: Organization,
) -> None:
    url = reverse("public-organization", args=[organization.slug])
    assert APIClient().get(url).data["upcoming"] == []

    add_ticket(org_api, event)
    publish(org_api, event)
    assert [card["slug"] for card in APIClient().get(url).data["upcoming"]] == [event.slug]

    org_api.post(f"/api/v1/events/{event.pk}/unpublish/")
    assert APIClient().get(url).data["upcoming"] == []


def test_deactivated_organization_has_no_site(organization: Organization) -> None:
    organization.is_active = False
    organization.save()

    url = reverse("public-organization", args=[organization.slug])
    assert APIClient().get(url).status_code == 404
