from collections.abc import Callable

import pytest
from django.core.cache import cache
from rest_framework.test import APIClient

from apps.accounts import services as account_services
from apps.accounts.models import Organization


@pytest.fixture(autouse=True)
def _clear_cache() -> None:
    cache.clear()  # Throttle counters live in the cache.


@pytest.fixture
def make_org(db: None) -> Callable[..., Organization]:
    def _make(email: str = "org@example.com", name: str = "Acme") -> Organization:
        return account_services.register_organization(
            email=email, password="Str0ng-pass-123", name=name, phone="+91 9876543210"
        )

    return _make


@pytest.fixture
def organization(make_org: Callable[..., Organization]) -> Organization:
    return make_org()


@pytest.fixture
def api() -> APIClient:
    return APIClient()


@pytest.fixture
def org_api(organization: Organization) -> APIClient:
    client = APIClient()
    client.force_authenticate(organization.owner)
    return client
