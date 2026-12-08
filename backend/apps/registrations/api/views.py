from typing import Any

from django.db.models import QuerySet
from django.http import HttpResponse, StreamingHttpResponse
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.api.permissions import current_user
from apps.core.cache import cached
from apps.core.exceptions import BusinessRuleError
from apps.core.pagination import DefaultPagination
from apps.events import selectors as event_selectors
from apps.events.api.permissions import EventScopedAPIView
from apps.events.cache import DASHBOARD_TIMEOUT, organization_scope
from apps.events.models import Event
from apps.registrations import selectors, services
from apps.registrations.models import Registration
from apps.registrations.tickets import render_ticket

from .public import cached_public_payload, event_payload
from .serializers import (
    ConfirmationSerializer,
    ParticipantDetailSerializer,
    ParticipantFilterSerializer,
    ParticipantSerializer,
    RegisterSerializer,
)


class PublicAPIView(APIView):
    # No cookie authentication: visitors are anonymous, so no CSRF token is involved.
    authentication_classes: list[Any] = []
    permission_classes = [AllowAny]


class PublicEventView(PublicAPIView):
    def get(self, request: Request, slug: str) -> Response:
        return Response(cached_public_payload(slug))


class PublicRegisterView(PublicAPIView):
    throttle_scope = "registration"

    def post(self, request: Request, slug: str) -> Response:
        event = get_object_or_404(event_selectors.public_events(), slug=slug)
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        registration = services.register_participant(
            event=event,
            ticket_id=serializer.validated_data["ticket_category"],
            answers=serializer.validated_data["answers"],
        )
        return Response(ConfirmationSerializer(registration).data, status=status.HTTP_201_CREATED)


class PublicConfirmationView(PublicAPIView):
    def get(self, request: Request, code: str) -> Response:
        registration = get_object_or_404(
            Registration.objects.select_related("event", "ticket_category"),
            code=code,
            event__deleted_at__isnull=True,
        )
        return Response(ConfirmationSerializer(registration).data)


class PreviewView(EventScopedAPIView):
    """Same payload as the public page, available to the owner before publishing."""

    def get(self, request: Request, event_id: int) -> Response:
        return Response(event_payload(self.event))


class ParticipantScopedView(EventScopedAPIView):
    def filtered(self) -> QuerySet[Registration]:
        filters = ParticipantFilterSerializer(data=self.request.query_params)
        filters.is_valid(raise_exception=True)
        return selectors.participants(self.event, **filters.validated_data)


class ParticipantListView(ParticipantScopedView):
    def get(self, request: Request, event_id: int) -> Response:
        paginator = DefaultPagination()
        page = paginator.paginate_queryset(self.filtered(), request, view=self)
        return paginator.get_paginated_response(ParticipantSerializer(page, many=True).data)


class ParticipantDetailView(ParticipantScopedView):
    def get(self, request: Request, event_id: int, pk: int) -> Response:
        registration = get_object_or_404(selectors.participants(self.event), pk=pk)
        return Response(ParticipantDetailSerializer(registration).data)


class ParticipantExportView(ParticipantScopedView):
    def get(self, request: Request, event_id: int) -> StreamingHttpResponse:
        rows = services.export_csv(
            event=self.event, registrations=self.filtered(), actor=current_user(request)
        )
        response = StreamingHttpResponse(rows, content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = (
            f'attachment; filename="{self.event.slug}-participants.csv"'
        )
        return response


class StatsView(EventScopedAPIView):
    def get(self, request: Request, event_id: int) -> Response:
        event = self.event  # Ownership is checked before the cache is touched.
        data = cached(
            organization_scope(event.organization_id),
            f"stats:{event.pk}",
            DASHBOARD_TIMEOUT,
            self._build,
        )
        return Response(data)

    def _build(self) -> dict[str, Any]:
        tickets = event_selectors.tickets_with_availability(self.event)
        return {
            "total_registrations": self.event.registration_count,
            "seats_remaining": event_selectors.seats_remaining(self.event, tickets),
            "registration_state": event_selectors.registration_state(self.event, tickets),
            "tickets": [
                {
                    "id": t.pk,
                    "name": t.name,
                    "quantity": t.quantity,
                    "sold": t.sold,
                    "remaining": t.remaining,
                }
                for t in tickets
            ],
            "over_time": selectors.registrations_over_time(self.event),
        }


class PublicTicketView(PublicAPIView):
    """PNG ticket. Whoever holds the unguessable registration code may download it."""

    def get(self, request: Request, code: str) -> HttpResponse:
        registration = get_object_or_404(
            Registration.objects.select_related("event", "ticket_category"),
            code=code,
            event__deleted_at__isnull=True,
        )
        if registration.event.status == Event.Status.CANCELLED:
            raise BusinessRuleError("This event has been cancelled.")
        response = HttpResponse(render_ticket(registration), content_type="image/png")
        response["Content-Disposition"] = f'attachment; filename="ticket-{code}.png"'
        response["Cache-Control"] = "private, no-store"
        return response
