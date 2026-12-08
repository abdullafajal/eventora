from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response

from apps.accounts.api.permissions import current_user
from apps.events.api.permissions import EventScopedAPIView
from apps.formbuilder import services
from apps.formbuilder.models import FormField
from apps.pages.api.serializers import ReorderSerializer

from .serializers import FormFieldSerializer


class FieldListView(EventScopedAPIView):
    def get(self, request: Request, event_id: int) -> Response:
        fields = FormField.objects.filter(event=self.event)
        return Response(FormFieldSerializer(fields, many=True).data)

    def post(self, request: Request, event_id: int) -> Response:
        serializer = FormFieldSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        field = services.add_field(
            event=self.event, actor=current_user(request), **serializer.validated_data
        )
        return Response(FormFieldSerializer(field).data, status=status.HTTP_201_CREATED)


class FieldDetailView(EventScopedAPIView):
    def _field(self) -> FormField:
        return get_object_or_404(FormField, pk=self.kwargs["pk"], event=self.event)

    def patch(self, request: Request, event_id: int, pk: int) -> Response:
        serializer = FormFieldSerializer(self._field(), data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        assert isinstance(serializer.instance, FormField)
        field = services.update_field(
            serializer.instance, actor=current_user(request), **serializer.validated_data
        )
        return Response(FormFieldSerializer(field).data)

    def delete(self, request: Request, event_id: int, pk: int) -> Response:
        services.delete_field(self._field(), actor=current_user(request))
        return Response(status=status.HTTP_204_NO_CONTENT)


class FieldReorderView(EventScopedAPIView):
    def post(self, request: Request, event_id: int) -> Response:
        serializer = ReorderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        services.reorder_fields(
            event=self.event, actor=current_user(request), ids=serializer.validated_data["ids"]
        )
        return Response(status=status.HTTP_204_NO_CONTENT)
