from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response

from apps.accounts.api.permissions import current_user
from apps.events.api.permissions import EventScopedAPIView
from apps.pages import services
from apps.pages.models import LandingPage, PageImage, PageSection

from .serializers import (
    PageDocumentSerializer,
    PageImageSerializer,
    PageSerializer,
    ReorderSerializer,
    SectionSerializer,
)


class PageScopedAPIView(EventScopedAPIView):
    def page(self) -> LandingPage:
        return get_object_or_404(LandingPage, event=self.event)

    def section(self) -> PageSection:
        return get_object_or_404(PageSection, pk=self.kwargs["pk"], page=self.page())


class PageView(PageScopedAPIView):
    def get(self, request: Request, event_id: int) -> Response:
        return Response(PageSerializer(self.page()).data)

    def patch(self, request: Request, event_id: int) -> Response:
        serializer = PageSerializer(self.page(), data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        assert isinstance(serializer.instance, LandingPage)
        data = dict(serializer.validated_data)
        if "theme" in data:
            data["theme"] = {**serializer.instance.theme, **data["theme"]}
        page = services.update_page(serializer.instance, actor=current_user(request), **data)
        return Response(PageSerializer(page).data)


class SectionListView(PageScopedAPIView):
    def post(self, request: Request, event_id: int) -> Response:
        serializer = SectionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        section = services.add_section(
            self.page(), actor=current_user(request), **serializer.validated_data
        )
        return Response(SectionSerializer(section).data, status=status.HTTP_201_CREATED)


class SectionDetailView(PageScopedAPIView):
    def patch(self, request: Request, event_id: int, pk: int) -> Response:
        serializer = SectionSerializer(self.section(), data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        assert isinstance(serializer.instance, PageSection)
        section = services.update_section(
            serializer.instance, actor=current_user(request), **serializer.validated_data
        )
        return Response(SectionSerializer(section).data)

    def delete(self, request: Request, event_id: int, pk: int) -> Response:
        self.section().soft_delete(actor=current_user(request))
        return Response(status=status.HTTP_204_NO_CONTENT)


class SectionReorderView(PageScopedAPIView):
    def post(self, request: Request, event_id: int) -> Response:
        serializer = ReorderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        services.reorder_sections(
            self.page(), actor=current_user(request), ids=serializer.validated_data["ids"]
        )
        return Response(status=status.HTTP_204_NO_CONTENT)


class PageImageView(PageScopedAPIView):
    def get(self, request: Request, event_id: int) -> Response:
        images = PageImage.objects.filter(page=self.page()).order_by("-id")
        return Response(PageImageSerializer(images, many=True).data)

    def post(self, request: Request, event_id: int) -> Response:
        serializer = PageImageSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        image = services.add_image(
            self.page(), actor=current_user(request), image=serializer.validated_data["image"]
        )
        return Response(PageImageSerializer(image).data, status=status.HTTP_201_CREATED)


class PageDocumentView(PageScopedAPIView):
    def put(self, request: Request, event_id: int) -> Response:
        serializer = PageDocumentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        page = services.save_document(
            self.page(), actor=current_user(request), **serializer.validated_data
        )
        return Response(PageSerializer(page).data)
