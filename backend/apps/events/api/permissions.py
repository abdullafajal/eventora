"""Tenant isolation: every event-related URL resolves the event through the owner."""

from functools import cached_property

from django.shortcuts import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from apps.accounts.api.permissions import IsActiveOrganization, current_organization
from apps.events import selectors
from apps.events.models import Event


class OrganizationAPIView(APIView):
    permission_classes = [IsAuthenticated, IsActiveOrganization]


class EventScopedAPIView(OrganizationAPIView):
    """For URLs with `<int:event_id>`. Another organization's event is a plain 404."""

    @cached_property
    def event(self) -> Event:
        events = selectors.events_for_organization(current_organization(self.request))
        return get_object_or_404(events, pk=self.kwargs["event_id"])
