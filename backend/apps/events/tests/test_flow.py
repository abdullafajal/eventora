"""End-to-end API tests: create event -> publish -> register -> manage participants."""

import datetime
from typing import Any

import pytest
from django.core import mail
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.models import Organization
from apps.events.models import Event
from apps.registrations.models import Registration

pytestmark = pytest.mark.django_db


def event_data(**overrides: Any) -> dict[str, Any]:
    return {
        "name": "TechFest 2027",
        "description": "Annual tech festival",
        "category": "technology",
        "date": (timezone.localdate() + datetime.timedelta(days=30)).isoformat(),
        "start_time": "10:00",
        "end_time": "17:00",
        "mode": "offline",
        "venue": "Main Hall",
        "organizer_name": "Tech Club",
        "contact_email": "hello@example.com",
        "contact_phone": "+91 9876543210",
        **overrides,
    }


@pytest.fixture
def event(org_api: APIClient) -> Event:
    response = org_api.post(reverse("event-list"), event_data())
    assert response.status_code == 201, response.data
    return Event.objects.get(pk=response.data["id"])


def add_ticket(client: APIClient, event: Event, quantity: int = 2) -> int:
    response = client.post(
        reverse("ticket-list", args=[event.pk]), {"name": "General", "quantity": quantity}
    )
    assert response.status_code == 201, response.data
    return response.data["id"]


def publish(client: APIClient, event: Event) -> None:
    response = client.post(f"/api/v1/events/{event.pk}/publish/")
    assert response.status_code == 200, response.data


def register(event: Event, ticket_id: int, email: str, **extra: Any) -> Any:
    fields = {f.role: f.key for f in event.form_fields.all()}
    answers = {
        fields["name"]: extra.get("name", "Asha"),
        fields["email"]: email,
        fields["phone"]: "9876543210",
    }
    return APIClient().post(
        reverse("public-register", args=[event.slug]),
        {"ticket_category": ticket_id, "answers": answers},
        format="json",
    )


def test_new_event_has_slug_page_and_default_form(event: Event) -> None:
    assert event.slug == "techfest-2027"
    assert event.page.sections.count() == 1
    assert [f.role for f in event.form_fields.all()] == ["name", "email", "phone"]


def test_draft_is_hidden_publicly_but_previewable(org_api: APIClient, event: Event) -> None:
    assert APIClient().get(reverse("public-event", args=[event.slug])).status_code == 404
    assert org_api.get(reverse("preview", args=[event.pk])).status_code == 200


def test_publishing_needs_a_ticket(org_api: APIClient, event: Event) -> None:
    assert org_api.post(f"/api/v1/events/{event.pk}/publish/").status_code == 409


def test_registration_saves_answers_and_sends_email(
    org_api: APIClient, event: Event, django_capture_on_commit_callbacks: Any
) -> None:
    ticket = add_ticket(org_api, event)
    publish(org_api, event)

    with django_capture_on_commit_callbacks(execute=True):
        response = register(event, ticket, "asha@example.com")

    assert response.status_code == 201, response.data
    saved = Registration.objects.get(code=response.data["code"])
    assert len(saved.answers) == 3
    assert mail.outbox[0].to == ["asha@example.com"]
    filename, content, mimetype = mail.outbox[0].attachments[0]
    assert (filename, mimetype) == (f"ticket-{saved.code}.png", "image/png")


def test_no_overbooking_and_no_duplicate_email(org_api: APIClient, event: Event) -> None:
    ticket = add_ticket(org_api, event, quantity=1)
    publish(org_api, event)

    assert register(event, ticket, "a@example.com").status_code == 201
    assert register(event, ticket, "b@example.com").status_code == 409
    payload = APIClient().get(reverse("public-event", args=[event.slug])).data
    assert (payload["registration_state"], payload["seats_remaining"]) == ("full", 0)


def test_event_capacity_and_end_date_stop_registration(org_api: APIClient, event: Event) -> None:
    ticket = add_ticket(org_api, event, quantity=10)
    publish(org_api, event)
    Event.objects.filter(pk=event.pk).update(capacity=1)

    assert register(event, ticket, "a@example.com").status_code == 201
    assert register(event, ticket, "b@example.com").status_code == 409

    Event.objects.filter(pk=event.pk).update(
        capacity=None, registration_end=timezone.now() - datetime.timedelta(minutes=1)
    )
    assert register(event, ticket, "c@example.com").status_code == 409


def test_dynamic_fields_are_validated(org_api: APIClient, event: Event) -> None:
    ticket = add_ticket(org_api, event)
    publish(org_api, event)
    field = org_api.post(
        reverse("field-list", args=[event.pk]),
        {"label": "Year", "field_type": "dropdown", "required": True, "options": ["1", "2"]},
        format="json",
    ).data

    response = register(event, ticket, "not-an-email")

    assert response.status_code == 400
    assert field["key"] in response.data["errors"]
    assert not Registration.objects.exists()


def test_name_and_email_fields_cannot_be_removed(org_api: APIClient, event: Event) -> None:
    field = event.form_fields.get(role="email")

    response = org_api.delete(reverse("field-detail", args=[event.pk, field.pk]))

    assert response.status_code == 409


def test_other_organization_cannot_touch_the_event(
    org_api: APIClient, event: Event, make_org: Any
) -> None:
    ticket = add_ticket(org_api, event)
    other: Organization = make_org("other@example.com", "Other")
    intruder = APIClient()
    intruder.force_authenticate(other.owner)

    urls = [
        reverse("event-detail", args=[event.pk]),
        reverse("page", args=[event.pk]),
        reverse("field-list", args=[event.pk]),
        reverse("ticket-list", args=[event.pk]),
        reverse("participants", args=[event.pk]),
        reverse("participants-export", args=[event.pk]),
        reverse("stats", args=[event.pk]),
        reverse("preview", args=[event.pk]),
    ]
    assert [intruder.get(url).status_code for url in urls] == [404] * len(urls)
    assert intruder.delete(reverse("ticket-detail", args=[event.pk, ticket])).status_code == 404
    assert intruder.post(f"/api/v1/events/{event.pk}/publish/").status_code == 404
    assert intruder.get(reverse("event-list")).data["count"] == 0


def test_search_filter_and_csv_export(org_api: APIClient, event: Event) -> None:
    ticket = add_ticket(org_api, event, quantity=5)
    publish(org_api, event)
    register(event, ticket, "asha@example.com", name="=HYPERLINK(1)")
    register(event, ticket, "ravi@example.com", name="Ravi")

    found = org_api.get(reverse("participants", args=[event.pk]), {"search": "ravi"})
    assert found.data["count"] == 1

    export: Any = org_api.get(reverse("participants-export", args=[event.pk]))
    content = b"".join(export.streaming_content).decode()
    assert "'=HYPERLINK(1)" in content and "ravi@example.com" in content


def test_page_sections_reorder_and_reject_unsafe_links(org_api: APIClient, event: Event) -> None:
    url = reverse("section-list", args=[event.pk])
    unsafe = {
        "section_type": "sponsors",
        "content": {"items": [{"name": "X", "url": "javascript:1"}]},
    }
    assert org_api.post(url, unsafe, format="json").status_code == 400

    faq = org_api.post(url, {"section_type": "faq"}, format="json").data
    about = event.page.sections.get(section_type="about")
    response = org_api.post(
        reverse("section-reorder", args=[event.pk]), {"ids": [faq["id"], about.pk]}, format="json"
    )

    assert response.status_code == 204
    sections = org_api.get(reverse("page", args=[event.pk])).data["sections"]
    assert [s["section_type"] for s in sections] == ["faq", "about"]


def test_deleted_event_disappears(org_api: APIClient, event: Event) -> None:
    assert org_api.delete(reverse("event-detail", args=[event.pk])).status_code == 204
    assert org_api.get(reverse("dashboard")).data["total_events"] == 0
    assert Event.all_objects.filter(pk=event.pk).exists()


def test_field_labels_are_unique_ignoring_case(org_api: APIClient, event: Event) -> None:
    url = reverse("field-list", args=[event.pk])

    response = org_api.post(url, {"label": " email ", "field_type": "short_text"}, format="json")
    assert response.status_code == 400
    assert "label" in response.data["errors"]

    company = org_api.post(url, {"label": "Company", "field_type": "short_text"}, format="json")
    detail = reverse("field-detail", args=[event.pk, company.data["id"]])
    assert org_api.patch(detail, {"label": "PHONE"}, format="json").status_code == 400
    assert org_api.patch(detail, {"label": "company"}, format="json").status_code == 200

    org_api.delete(detail)
    again = org_api.post(url, {"label": "Company", "field_type": "short_text"}, format="json")
    assert again.status_code == 201


def test_ticket_download_needs_a_valid_code_and_a_live_event(
    org_api: APIClient, event: Event
) -> None:
    ticket = add_ticket(org_api, event)
    publish(org_api, event)
    code = register(event, ticket, "a@example.com", name="A very long name " * 10).data["code"]
    url = reverse("public-ticket", args=[code])

    response = APIClient().get(url)
    assert response.status_code == 200
    assert response["Content-Type"] == "image/png"
    assert response.content.startswith(b"\x89PNG")
    assert APIClient().get(reverse("public-ticket", args=["EV-WRONG"])).status_code == 404

    org_api.post(f"/api/v1/events/{event.pk}/cancel/")
    assert APIClient().get(url).status_code == 409
