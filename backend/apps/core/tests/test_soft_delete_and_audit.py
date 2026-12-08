import pytest
from django.test import RequestFactory

from apps.accounts.models import Organization
from apps.core.context import RequestContext, current_context
from apps.core.models import AuditLog
from apps.core.services import record_audit, update_with_audit

pytestmark = pytest.mark.django_db


def test_soft_delete_hides_row_and_restore_brings_it_back(organization: Organization) -> None:
    organization.delete()

    assert not Organization.objects.filter(pk=organization.pk).exists()
    assert Organization.all_objects.get(pk=organization.pk).is_deleted

    organization.restore()
    assert Organization.objects.filter(pk=organization.pk).exists()


def test_queryset_delete_is_soft_and_audited(organization: Organization) -> None:
    Organization.objects.all().delete()

    assert Organization.all_objects.count() == 1
    assert AuditLog.objects.filter(
        action=AuditLog.Action.DELETE, object_id=str(organization.pk)
    ).exists()


def test_actor_is_system_outside_a_request(organization: Organization) -> None:
    entry = record_audit(AuditLog.Action.UPDATE, organization)

    assert (entry.actor, entry.actor_label) == (None, "system")


def test_actor_is_anonymous_for_unauthenticated_request(organization: Organization) -> None:
    from django.contrib.auth.models import AnonymousUser

    request = RequestFactory().get("/")
    request.user = AnonymousUser()
    token = current_context.set(RequestContext(request=request, request_id="abc"))
    try:
        entry = record_audit(AuditLog.Action.UPDATE, organization)
    finally:
        current_context.reset(token)

    assert (entry.actor_type, entry.request_id) == ("anonymous", "abc")


def test_personal_data_is_redacted(organization: Organization) -> None:
    update_with_audit(organization, phone="+91 9000000000", name="New name")

    entry = AuditLog.objects.filter(action=AuditLog.Action.UPDATE).get()
    assert entry.changes == {"phone": "[redacted]", "name": "New name"}


def test_audit_log_is_append_only(organization: Organization) -> None:
    entry = AuditLog.objects.first()
    assert entry is not None

    with pytest.raises(TypeError):
        entry.save()
    with pytest.raises(TypeError):
        AuditLog.objects.all().delete()


def test_services_reject_wrong_types(organization: Organization) -> None:
    with pytest.raises(TypeError):
        record_audit(123, organization)  # type: ignore[arg-type]
