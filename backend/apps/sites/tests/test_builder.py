"""The drag-and-drop documents for organization sites and event pages."""

from typing import Any

import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from apps.accounts.models import Organization
from apps.core.models import AuditLog
from apps.events.tests.test_flow import add_ticket, event, publish  # noqa: F401
from apps.pages.themes import electric_theme
from apps.sites.models import SiteSection

pytestmark = pytest.mark.django_db


def block(kind: str, **content: Any) -> dict[str, Any]:
    return {"section_type": kind, "title": kind, "content": content, "style": {}}


def save(client: APIClient, sections: list[dict[str, Any]]) -> Any:
    return client.put(
        reverse("site"), {"theme": electric_theme(), "sections": sections}, format="json"
    )


def test_save_creates_reorders_and_soft_deletes(org_api: APIClient) -> None:
    assert [b["section_type"] for b in org_api.get(reverse("site")).data["sections"]] == [
        "hero",
        "band",
        "events",
    ]
    first = save(org_api, [block("hero", heading="Hi"), block("events"), block("faq")]).data
    hero, events, _ = first["sections"]

    second = save(org_api, [events, hero]).data

    assert [b["id"] for b in second["sections"]] == [events["id"], hero["id"]]
    assert SiteSection.all_objects.count() == 3 and SiteSection.objects.count() == 2
    assert AuditLog.objects.filter(
        object_type="org_sites.sitesection", action=AuditLog.Action.DELETE
    ).exists()


def test_public_site_is_fresh_after_save(org_api: APIClient, organization: Organization) -> None:
    url = reverse("public-organization", args=[organization.slug])
    assert APIClient().get(url).data["sections"][0]["section_type"] == "hero"

    save(org_api, [block("cta", text="Join")])

    assert [b["section_type"] for b in APIClient().get(url).data["sections"]] == ["cta"]


def test_blocks_of_another_organization_cannot_be_touched(
    org_api: APIClient, make_org: Any
) -> None:
    mine = save(org_api, [block("faq")]).data["sections"][0]
    other = make_org("other@example.com", "Other")
    intruder = APIClient()
    intruder.force_authenticate(other.owner)

    response = save(intruder, [mine])

    assert response.status_code == 400
    assert SiteSection.objects.get(pk=mine["id"]).design.organization != other


@pytest.mark.parametrize(
    "bad",
    [
        block("cta", button_url="javascript:alert(1)"),
        block("hero", button_url="//evil.example"),
        block("video", url="javascript:1"),
        block("about", image="https://evil.example/x.png"),
        {**block("faq"), "style": {"tone": "url(x)"}},
    ],
)
def test_unsafe_content_is_rejected(org_api: APIClient, bad: dict[str, Any]) -> None:
    assert save(org_api, [bad]).status_code == 400


def test_event_page_document_saves_blocks(org_api: APIClient, event: Any) -> None:  # noqa: F811
    url = reverse("page-document", args=[event.pk])
    page = org_api.get(reverse("page", args=[event.pk])).data
    page["headline"] = "Dragged"
    page["sections"] = [block("band", words="A · B"), *page["sections"]]

    response = org_api.put(url, page, format="json")

    assert response.status_code == 200, response.data
    assert response.data["headline"] == "Dragged"
    assert [s["section_type"] for s in response.data["sections"]] == ["band", "about"]
