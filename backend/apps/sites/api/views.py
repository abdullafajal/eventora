from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response

from apps.accounts.api.permissions import current_organization, current_user
from apps.events.api.permissions import OrganizationAPIView
from apps.sites import selectors, services

from .serializers import SiteDocumentSerializer, SiteImageSerializer


class SiteView(OrganizationAPIView):
    """The logged-in organization's own site. There is no way to address another one."""

    def get(self, request: Request) -> Response:
        return Response(selectors.site_document(current_organization(request)))

    def put(self, request: Request) -> Response:
        serializer = SiteDocumentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        organization = current_organization(request)
        services.save_site(organization, actor=current_user(request), **serializer.validated_data)
        return Response(selectors.site_document(organization))


class SiteImageView(OrganizationAPIView):
    def post(self, request: Request) -> Response:
        serializer = SiteImageSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        image = services.add_image(
            current_organization(request),
            actor=current_user(request),
            image=serializer.validated_data["image"],
        )
        return Response(SiteImageSerializer(image).data, status=status.HTTP_201_CREATED)
