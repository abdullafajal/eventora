"""The landing page builder stores JSON, so every shape is validated here.

Only listed keys are kept, links must be http(s), and images must be our own uploads.
"""

from typing import Any

from django.core.validators import URLValidator
from rest_framework import serializers

from apps.pages.models import LandingPage, PageImage, PageSection

HEX_COLOR = r"^#[0-9a-fA-F]{6}$"
FONTS = ["sans", "serif", "mono", "display"]


def text(max_length: int, required: bool = False) -> serializers.CharField:
    if not isinstance(max_length, int) or isinstance(max_length, bool):
        raise TypeError("max_length must be an integer")
    if not isinstance(required, bool):
        raise TypeError("required must be a boolean")

    return serializers.CharField(
        max_length=max_length,
        required=required,
        allow_blank=not required,
        default="" if not required else serializers.empty,
    )


class WebLinkField(serializers.CharField):
    def __init__(self) -> None:
        super().__init__(required=False, allow_blank=True, default="", max_length=500)
        self.validators.append(self._check)

    def _check(self, value: str) -> None:
        if value:
            URLValidator(schemes=["http", "https"])(value)


class ImagePathField(serializers.CharField):
    def __init__(self) -> None:
        super().__init__(required=False, allow_blank=True, default="", max_length=300)

    def to_internal_value(self, data: Any) -> str:
        value = super().to_internal_value(data)
        uploads = ("/media/page-images/", "/media/site-images/")
        if value and (not value.startswith(uploads) or ".." in value):
            raise serializers.ValidationError("Upload the image first, then use its URL.")
        return value


class LinkField(serializers.CharField):
    """A button target: a web address, an anchor on this page or a path on this site."""

    def __init__(self) -> None:
        super().__init__(required=False, allow_blank=True, default="", max_length=500)

    def to_internal_value(self, data: Any) -> str:
        value = super().to_internal_value(data)
        is_local = value.startswith("#") or (value.startswith("/") and not value.startswith("//"))
        if value and not is_local:
            URLValidator(schemes=["http", "https"])(value)
        return value


class HeroContent(serializers.Serializer):
    kicker = text(80)
    heading = text(150)
    text = serializers.CharField(max_length=600, required=False, allow_blank=True, default="")
    button_label = serializers.CharField(max_length=40, required=False, allow_blank=True)
    button_url = LinkField()
    image = ImagePathField()


class CtaContent(serializers.Serializer):
    text = serializers.CharField(max_length=600, required=False, allow_blank=True, default="")
    button_label = serializers.CharField(max_length=40, required=False, allow_blank=True)
    button_url = LinkField()


class BandContent(serializers.Serializer):
    words = text(200)


class VideoContent(serializers.Serializer):
    url = WebLinkField()


class EventsContent(serializers.Serializer):
    empty_text = text(200)


class CardItem(serializers.Serializer):
    title = text(80, required=True)
    text = serializers.CharField(max_length=400, required=False, allow_blank=True, default="")


class GalleryItem(serializers.Serializer):
    image = ImagePathField()
    caption = text(150)


class CardsContent(serializers.Serializer):
    items = CardItem(  # type: ignore[call-arg]
        many=True, max_length=12, required=False, default=list
    )


class GalleryContent(serializers.Serializer):
    items = GalleryItem(  # type: ignore[call-arg]
        many=True, max_length=24, required=False, default=list
    )


class AboutContent(serializers.Serializer):
    body = text(5000)
    image = ImagePathField()


class ScheduleItem(serializers.Serializer):
    time = text(40)
    title = text(120, required=True)
    description = text(500)


class SpeakerItem(serializers.Serializer):
    name = text(100, required=True)
    role = text(150)
    bio = text(600)
    image = ImagePathField()


class SponsorItem(serializers.Serializer):
    name = text(100, required=True)
    url = WebLinkField()
    image = ImagePathField()


class FaqItem(serializers.Serializer):
    question = text(250, required=True)
    answer = text(1500, required=True)


class VenueContent(serializers.Serializer):
    address = text(500)
    map_url = WebLinkField()
    notes = text(1000)


class ContactContent(serializers.Serializer):
    email = serializers.EmailField(required=False, allow_blank=True, default="")
    phone = text(20)
    website = WebLinkField()


class ScheduleContent(serializers.Serializer):
    items = ScheduleItem(  # type: ignore[call-arg]  # ListSerializer option.
        many=True, max_length=50, required=False, default=list
    )


class SpeakersContent(serializers.Serializer):
    items = SpeakerItem(  # type: ignore[call-arg]  # ListSerializer option.
        many=True, max_length=50, required=False, default=list
    )


class SponsorsContent(serializers.Serializer):
    items = SponsorItem(  # type: ignore[call-arg]  # ListSerializer option.
        many=True, max_length=50, required=False, default=list
    )


class FaqContent(serializers.Serializer):
    items = FaqItem(  # type: ignore[call-arg]  # ListSerializer option.
        many=True, max_length=50, required=False, default=list
    )


CONTENT_SERIALIZERS: dict[str, type[serializers.Serializer]] = {
    PageSection.Type.ABOUT: AboutContent,
    PageSection.Type.SCHEDULE: ScheduleContent,
    PageSection.Type.SPEAKERS: SpeakersContent,
    PageSection.Type.SPONSORS: SponsorsContent,
    PageSection.Type.VENUE: VenueContent,
    PageSection.Type.FAQ: FaqContent,
    PageSection.Type.CONTACT: ContactContent,
    "hero": HeroContent,
    "events": EventsContent,
    "cards": CardsContent,
    "band": BandContent,
    "gallery": GalleryContent,
    "video": VideoContent,
    "cta": CtaContent,
}


class StyleSerializer(serializers.Serializer):
    tone = serializers.ChoiceField(
        choices=["plain", "primary", "secondary", "tertiary"], required=False
    )
    align = serializers.ChoiceField(choices=["left", "center"], required=False)
    width = serializers.ChoiceField(choices=["normal", "wide", "narrow"], required=False)


def clean_content(section_type: str, content: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(section_type, str):
        raise TypeError("section_type must be a string")
    if not isinstance(content, dict):
        raise TypeError("content must be a dict")

    serializer = CONTENT_SERIALIZERS[section_type](data=content)
    if not serializer.is_valid():
        raise serializers.ValidationError({"content": serializer.errors})
    return serializer.validated_data


class BlockSerializer(serializers.Serializer):
    """One block of a drag-and-drop document. Subclasses set the allowed types."""

    id = serializers.IntegerField(required=False, allow_null=True)
    section_type = serializers.ChoiceField(choices=PageSection.Type.choices)
    title = serializers.CharField(max_length=100, required=False, allow_blank=True)
    content = serializers.DictField(required=False)
    style = StyleSerializer(required=False)  # type: ignore[assignment]  # Same name as Field.style.

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        attrs["content"] = clean_content(attrs["section_type"], attrs.get("content", {}))
        attrs["style"] = dict(attrs.get("style", {}))
        return attrs


class SectionSerializer(serializers.ModelSerializer):
    style = StyleSerializer(required=False)  # type: ignore[assignment]  # Same name as Field.style.
    title = serializers.CharField(max_length=100, required=False)
    content = serializers.DictField(required=False)

    class Meta:
        model = PageSection
        fields = ["id", "section_type", "title", "content", "style", "position"]
        read_only_fields = ["id", "position"]

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        if self.instance and "section_type" in attrs:
            raise serializers.ValidationError({"section_type": "The type cannot be changed."})
        if "content" in attrs:
            section_type = self.instance.section_type if self.instance else attrs["section_type"]
            attrs["content"] = clean_content(section_type, attrs["content"])
        return attrs


class ThemeSerializer(serializers.Serializer):
    primary_color = serializers.RegexField(HEX_COLOR)
    background_color = serializers.RegexField(HEX_COLOR)
    text_color = serializers.RegexField(HEX_COLOR)
    secondary_color = serializers.RegexField(HEX_COLOR, required=False)
    tertiary_color = serializers.RegexField(HEX_COLOR, required=False)
    font = serializers.ChoiceField(choices=FONTS)


class PageSerializer(serializers.ModelSerializer):
    theme = ThemeSerializer(required=False)
    highlights = serializers.ListField(
        child=serializers.CharField(max_length=150), max_length=10, required=False
    )
    sections = serializers.SerializerMethodField()

    class Meta:
        model = LandingPage
        fields = ["template", "headline", "subheadline", "highlights", "theme", "sections"]

    def get_sections(self, page: LandingPage) -> list[dict[str, Any]]:
        sections = PageSection.objects.filter(page=page)
        return list(SectionSerializer(sections, many=True).data)


class PageDocumentSerializer(serializers.Serializer):
    template = serializers.ChoiceField(choices=LandingPage.Template.choices)
    headline = serializers.CharField(max_length=150)
    subheadline = serializers.CharField(max_length=300, required=False, allow_blank=True)
    highlights = serializers.ListField(
        child=serializers.CharField(max_length=150), max_length=10, required=False
    )
    theme = ThemeSerializer()
    sections = BlockSerializer(many=True)


class ReorderSerializer(serializers.Serializer):
    ids = serializers.ListField(child=serializers.IntegerField(), max_length=100)


class PageImageSerializer(serializers.ModelSerializer):
    url = serializers.SerializerMethodField()

    class Meta:
        model = PageImage
        fields = ["id", "image", "url"]
        extra_kwargs = {"image": {"write_only": True}}

    def get_url(self, obj: PageImage) -> str:
        return obj.image.url
