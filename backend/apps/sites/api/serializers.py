from typing import Any

from rest_framework import serializers

from apps.pages.api.serializers import BlockSerializer, ThemeSerializer
from apps.sites.models import SiteImage, SiteSection


class SiteBlockSerializer(BlockSerializer):
    section_type = serializers.ChoiceField(choices=SiteSection.Type.choices)


class SiteDocumentSerializer(serializers.Serializer):
    theme = ThemeSerializer()
    sections = SiteBlockSerializer(many=True)


class SiteImageSerializer(serializers.ModelSerializer):
    url = serializers.SerializerMethodField()

    class Meta:
        model = SiteImage
        fields = ["id", "image", "url"]
        extra_kwargs: dict[str, Any] = {"image": {"write_only": True}}

    def get_url(self, obj: SiteImage) -> str:
        return obj.image.url
