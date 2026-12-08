"""The design of an organization's public site."""

from django.db import models

from apps.accounts.models import IMAGE_VALIDATORS, Organization
from apps.core.models import SoftDeleteModel
from apps.pages.themes import electric_theme


class SiteDesign(SoftDeleteModel):
    organization = models.OneToOneField(
        Organization, on_delete=models.PROTECT, related_name="site_design"
    )
    theme = models.JSONField(default=electric_theme)

    def __str__(self) -> str:
        return f"Site of organization {self.organization_id}"


class SiteSection(SoftDeleteModel):
    class Type(models.TextChoices):
        HERO = "hero", "Hero banner"
        EVENTS = "events", "Our events"
        ABOUT = "about", "Text and image"
        CARDS = "cards", "Cards"
        BAND = "band", "Moving strip"
        GALLERY = "gallery", "Gallery"
        VIDEO = "video", "Video"
        CTA = "cta", "Call to action"
        SPEAKERS = "speakers", "People"
        SPONSORS = "sponsors", "Sponsors"
        VENUE = "venue", "Location"
        FAQ = "faq", "FAQs"
        CONTACT = "contact", "Contact"

    design = models.ForeignKey(SiteDesign, on_delete=models.PROTECT, related_name="sections")
    section_type = models.CharField(max_length=20, choices=Type.choices)
    title = models.CharField(max_length=100, blank=True)
    content = models.JSONField(default=dict, blank=True)
    style = models.JSONField(default=dict, blank=True)
    position = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["position", "id"]

    def __str__(self) -> str:
        return f"{self.section_type} on site {self.design_id}"


class SiteImage(SoftDeleteModel):
    organization = models.ForeignKey(
        Organization, on_delete=models.PROTECT, related_name="site_images"
    )
    image = models.ImageField(upload_to="site-images/", validators=IMAGE_VALIDATORS)

    def __str__(self) -> str:
        return self.image.name or ""
