from typing import Any

from django.db.models import QuerySet
from django.http import Http404
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.filters import SearchFilter
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.serializers import BaseSerializer
from rest_framework.views import APIView

from apps.accounts.api.permissions import IsActiveOrganization, current_organization, current_user
from apps.core.cache import cached
from apps.events import selectors, services
from apps.events.analytics import dashboard_analytics
from apps.events.cache import DASHBOARD_TIMEOUT, organization_scope
from apps.events.models import Event, TicketCategory

from .permissions import EventScopedAPIView, OrganizationAPIView
from .serializers import (
    AnalyticsQuerySerializer,
    DashboardSerializer,
    EventSerializer,
    TicketSerializer,
)

STATE_ACTIONS = {
    "publish": services.publish_event,
    "unpublish": services.unpublish_event,
    "close-registrations": services.close_registrations,
    "reopen-registrations": services.reopen_registrations,
    "cancel": services.cancel_event,
}


class EventViewSet(viewsets.ModelViewSet):
    serializer_class = EventSerializer
    permission_classes = [IsAuthenticated, IsActiveOrganization]
    http_method_names = ["get", "post", "patch", "delete"]
    filter_backends = [SearchFilter]
    search_fields = ["name"]
    lookup_value_regex = r"\d+"

    def get_queryset(self) -> QuerySet[Event]:
        events = selectors.events_for_organization(current_organization(self.request))
        when = self.request.query_params.get("when")
        if when == "upcoming":
            return events.filter(date__gte=timezone.localdate()).order_by("date", "start_time")
        if when == "past":
            return events.filter(date__lt=timezone.localdate())
        return events.order_by("-date", "-id")

    def perform_create(self, serializer: BaseSerializer) -> None:
        serializer.instance = services.create_event(
            organization=current_organization(self.request),
            actor=current_user(self.request),
            **serializer.validated_data,
        )

    def perform_update(self, serializer: BaseSerializer) -> None:
        assert isinstance(serializer.instance, Event)
        services.update_event(
            serializer.instance, actor=current_user(self.request), **serializer.validated_data
        )

    def perform_destroy(self, instance: Event) -> None:
        services.delete_event(instance, actor=current_user(self.request))

    @action(detail=True, methods=["post"], url_path=f"(?P<change>{'|'.join(STATE_ACTIONS)})")
    def change_state(self, request: Request, pk: str, change: str) -> Response:
        event = STATE_ACTIONS[change](self.get_object(), actor=current_user(request))
        return Response(self.get_serializer(event).data)


class TicketListView(EventScopedAPIView):
    def get(self, request: Request, event_id: int) -> Response:
        tickets = selectors.tickets_with_availability(self.event)
        return Response(TicketSerializer(tickets, many=True).data)

    def post(self, request: Request, event_id: int) -> Response:
        serializer = TicketSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ticket = services.create_ticket(
            event=self.event, actor=current_user(request), **serializer.validated_data
        )
        return Response(TicketSerializer(ticket).data, status=status.HTTP_201_CREATED)


class TicketDetailView(EventScopedAPIView):
    def _ticket(self) -> TicketCategory:
        return get_object_or_404(TicketCategory, pk=self.kwargs["pk"], event=self.event)

    def patch(self, request: Request, event_id: int, pk: int) -> Response:
        serializer = TicketSerializer(self._ticket(), data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        assert isinstance(serializer.instance, TicketCategory)
        ticket = services.update_ticket(
            serializer.instance, actor=current_user(request), **serializer.validated_data
        )
        return Response(TicketSerializer(ticket).data)

    def delete(self, request: Request, event_id: int, pk: int) -> Response:
        services.delete_ticket(self._ticket(), actor=current_user(request))
        return Response(status=status.HTTP_204_NO_CONTENT)


class DashboardView(OrganizationAPIView):
    def get(self, request: Request) -> Response:
        organization = current_organization(request)
        data = cached(
            organization_scope(organization.pk),
            f"dashboard:{timezone.localdate()}",  # Upcoming/past changes at midnight.
            DASHBOARD_TIMEOUT,
            lambda: DashboardSerializer(selectors.dashboard_summary(organization)).data,
        )
        return Response(data)


class PublicOrganizationView(APIView):
    authentication_classes: list[Any] = []
    permission_classes = [AllowAny]

    def get(self, request: Request, slug: str) -> Response:
        organization = selectors.public_organization(slug)
        if organization is None:
            raise Http404
        data = cached(
            organization_scope(organization.pk),
            f"site:{timezone.localdate()}",
            DASHBOARD_TIMEOUT,
            lambda: selectors.organization_site(organization),
        )
        return Response(data)


class DashboardAnalyticsView(OrganizationAPIView):
    def get(self, request: Request) -> Response:
        query = AnalyticsQuerySerializer(data=request.query_params)
        query.is_valid(raise_exception=True)
        days = int(query.validated_data["days"])
        organization = current_organization(request)
        data = cached(
            organization_scope(organization.pk),
            f"analytics:{days}:{timezone.localdate()}",
            DASHBOARD_TIMEOUT,
            lambda: dashboard_analytics(organization, days),
        )
        return Response(data)
