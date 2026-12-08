from typing import TYPE_CHECKING

from django.db import models

from apps.accounts.models import IMAGE_VALIDATORS, Organization
from apps.core.models import SoftDeleteModel
from apps.core.validators import phone_validator


class Event(SoftDeleteModel):
    class Category(models.TextChoices):
        TECHNOLOGY = "technology", "Technology"
        BUSINESS = "business", "Business"
        EDUCATION = "education", "Education"
        CULTURAL = "cultural", "Cultural"
        SPORTS = "sports", "Sports"
        OTHER = "other", "Other"

    class Mode(models.TextChoices):
        OFFLINE = "offline", "Offline"
        ONLINE = "online", "Online"

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"
        CANCELLED = "cancelled", "Cancelled"

    organization = models.ForeignKey(Organization, on_delete=models.PROTECT, related_name="events")
    name = models.CharField(max_length=150)
    # Unique even after soft delete: an old public link must never point to a new event.
    slug = models.SlugField(max_length=170, unique=True)
    description = models.TextField(max_length=5000)
    category = models.CharField(max_length=20, choices=Category.choices)
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    mode = models.CharField(max_length=10, choices=Mode.choices, default=Mode.OFFLINE)
    venue = models.CharField(max_length=300, blank=True)
    online_url = models.URLField(blank=True)
    organizer_name = models.CharField(max_length=150)
    contact_email = models.EmailField()
    contact_phone = models.CharField(max_length=20, validators=[phone_validator])
    banner = models.ImageField(upload_to="event-banners/", blank=True, validators=IMAGE_VALIDATORS)
    logo = models.ImageField(upload_to="event-logos/", blank=True, validators=IMAGE_VALIDATORS)

    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT)
    capacity = models.PositiveIntegerField(null=True, blank=True)
    registration_start = models.DateTimeField(null=True, blank=True)
    registration_end = models.DateTimeField(null=True, blank=True)
    registrations_closed = models.BooleanField(default=False)

    if TYPE_CHECKING:
        registration_count: int  # Added by selectors.events_for_organization.

    class Meta:
        ordering = ["-date", "-id"]
        indexes = [models.Index(fields=["organization", "date"])]

    def __str__(self) -> str:
        return self.name


class TicketCategory(SoftDeleteModel):
    event = models.ForeignKey(Event, on_delete=models.PROTECT, related_name="ticket_categories")
    name = models.CharField(max_length=80)
    description = models.CharField(max_length=300, blank=True)
    quantity = models.PositiveIntegerField()

    if TYPE_CHECKING:
        sold: int  # Added by selectors.tickets_with_availability.
        remaining: int

    class Meta:
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(
                fields=["event", "name"],
                condition=models.Q(deleted_at__isnull=True),
                name="unique_live_ticket_name_per_event",
            )
        ]

    def __str__(self) -> str:
        return f"{self.event_id}:{self.name}"
