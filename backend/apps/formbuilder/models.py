from django.db import models
from django.db.models.functions import Lower

from apps.core.models import SoftDeleteModel


class FormField(SoftDeleteModel):
    class Type(models.TextChoices):
        SHORT_TEXT = "short_text", "Short text"
        LONG_TEXT = "long_text", "Long text"
        EMAIL = "email", "Email"
        PHONE = "phone", "Phone"
        NUMBER = "number", "Number"
        DROPDOWN = "dropdown", "Dropdown"
        RADIO = "radio", "Radio"
        CHECKBOX = "checkbox", "Checkbox"
        DATE = "date", "Date"

    CHOICE_TYPES = {Type.DROPDOWN, Type.RADIO, Type.CHECKBOX}

    class Role(models.TextChoices):
        """Fields the platform relies on (confirmation email, participant search)."""

        NONE = "", "None"
        NAME = "name", "Full name"
        EMAIL = "email", "Email"
        PHONE = "phone", "Phone"

    event = models.ForeignKey("events.Event", on_delete=models.PROTECT, related_name="form_fields")
    # Stable identifier used in submitted answers. Never reused, even after deletion.
    key = models.CharField(max_length=60)
    label = models.CharField(max_length=120)
    field_type = models.CharField(max_length=15, choices=Type.choices)
    required = models.BooleanField(default=False)
    options = models.JSONField(default=list, blank=True)
    rules = models.JSONField(default=dict, blank=True)
    role = models.CharField(max_length=10, choices=Role.choices, blank=True)
    position = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["position", "id"]
        constraints = [
            models.UniqueConstraint(fields=["event", "key"], name="unique_field_key_per_event"),
            models.UniqueConstraint(
                "event",
                Lower("label"),
                condition=models.Q(deleted_at__isnull=True),
                name="unique_live_field_label_per_event",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.event_id}:{self.key}"

    @property
    def is_locked(self) -> bool:
        """Name and email are always collected and always required."""
        return self.role in {self.Role.NAME, self.Role.EMAIL}
