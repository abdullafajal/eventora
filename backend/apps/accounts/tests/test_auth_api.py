import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from apps.accounts.models import Organization, User

pytestmark = pytest.mark.django_db

SIGNUP = {
    "name": "Tech Club",
    "email": "Club@Example.com",
    "phone": "+91 9876543210",
    "password": "Str0ng-pass-123",
}


def test_register_sets_httponly_cookies_and_hashes_password(api: APIClient) -> None:
    response = api.post(reverse("register"), SIGNUP)

    assert response.status_code == 201
    assert response.cookies["access_token"]["httponly"]
    user = User.objects.get(email="club@example.com")
    assert user.password != SIGNUP["password"]
    assert api.get(reverse("me")).data["name"] == "Tech Club"


def test_duplicate_email_is_rejected(api: APIClient) -> None:
    api.post(reverse("register"), SIGNUP)
    response = api.post(reverse("register"), SIGNUP)

    assert response.status_code == 400
    assert "email" in response.data["errors"]


def test_logout_blacklists_the_refresh_token(api: APIClient) -> None:
    api.post(reverse("register"), SIGNUP)
    old_refresh = api.cookies["refresh_token"].value

    assert api.post(reverse("logout")).status_code == 204
    api.cookies["refresh_token"] = old_refresh
    assert api.post(reverse("refresh")).status_code == 401


def test_cookie_auth_requires_csrf_token_for_writes(organization: Organization) -> None:
    client = APIClient(enforce_csrf_checks=True)
    client.get(reverse("csrf"))
    csrf = client.cookies["csrftoken"].value
    credentials = {"email": organization.owner.email, "password": "Str0ng-pass-123"}
    assert client.post(reverse("login"), credentials, HTTP_X_CSRFTOKEN=csrf).status_code == 200

    csrf = client.cookies["csrftoken"].value
    assert client.patch(reverse("me"), {"name": "X"}).status_code == 403
    assert client.patch(reverse("me"), {"name": "X"}, HTTP_X_CSRFTOKEN=csrf).status_code == 200


def test_deactivated_organization_is_blocked(api: APIClient, organization: Organization) -> None:
    organization.is_active = False
    organization.save()
    api.force_authenticate(organization.owner)

    assert api.get(reverse("me")).status_code == 403


def test_me_requires_login(api: APIClient) -> None:
    assert api.get(reverse("me")).status_code == 401
