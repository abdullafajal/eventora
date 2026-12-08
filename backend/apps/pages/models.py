from django.db import models

from apps.accounts.models import IMAGE_VALIDATORS
from apps.core.models import SoftDeleteModel

from .themes import electric_theme


class LandingPage(SoftDeleteModel):
    class Template(models.TextChoices):
        CLASSIC = "classic", "Classic"
        SPOTLIGHT = "spotlight", "Spotlight"

    event = models.OneToOneField("events.Event", on_delete=models.PROTECT, related_name="page")
    template = models.CharField(max_length=20, choices=Template.choices, default=Template.CLASSIC)
    headline = models.CharField(max_length=150)
    subheadline = models.CharField(max_length=300, blank=True)
    highlights = models.JSONField(default=list, blank=True)
    theme = models.JSONField(default=electric_theme)

    def __str__(self) -> str:
        return f"Page for event {self.event_id}"


class PageSection(SoftDeleteModel):
    class Type(models.TextChoices):
        ABOUT = "about", "About the Event"
        SCHEDULE = "schedule", "Event Schedule"
        SPEAKERS = "speakers", "Speakers / Guests"
        SPONSORS = "sponsors", "Sponsors"
        VENUE = "venue", "Venue Details"
        FAQ = "faq", "FAQs"
        CONTACT = "contact", "Contact Information"
        CARDS = "cards", "Cards"
        BAND = "band", "Moving strip"
        GALLERY = "gallery", "Gallery"
        VIDEO = "video", "Video"
        CTA = "cta", "Call to action"

    page = models.ForeignKey(LandingPage, on_delete=models.PROTECT, related_name="sections")
    section_type = models.CharField(max_length=20, choices=Type.choices)
    title = models.CharField(max_length=100)
    # Shape depends on section_type; validated by api/serializers.py.
    content = models.JSONField(default=dict, blank=True)
    # Look of this block: tone, alignment, width.
    style = models.JSONField(default=dict, blank=True)
    position = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["position", "id"]

    def __str__(self) -> str:
        return f"{self.section_type} on page {self.page_id}"


class PageImage(SoftDeleteModel):
    """Images used inside sections (speaker photos, sponsor logos, gallery)."""

    page = models.ForeignKey(LandingPage, on_delete=models.PROTECT, related_name="images")
    image = models.ImageField(upload_to="page-images/", validators=IMAGE_VALIDATORS)

    def __str__(self) -> str:
        return self.image.name or ""
