from django.db import models
from django.db.models.functions import Lower

from apps.core.models import SoftDeleteModel


class Registration(SoftDeleteModel):
    event = models.ForeignKey(
        "events.Event", on_delete=models.PROTECT, related_name="registrations"
    )
    ticket_category = models.ForeignKey(
        "events.TicketCategory", on_delete=models.PROTECT, related_name="registrations"
    )
    # Public, unguessable id shown to the participant.
    code = models.CharField(max_length=20, unique=True)
    # Copied out of the answers so participants can be searched and indexed.
    full_name = models.CharField(max_length=255)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    # Snapshot of every submitted field: [{key, label, type, role, value}].
    answers = models.JSONField(default=list)

    class Meta:
        ordering = ["-created_at", "-id"]
        indexes = [models.Index(fields=["event", "created_at"])]
        constraints = [
            models.UniqueConstraint(
                "event",
                Lower("email"),
                condition=models.Q(deleted_at__isnull=True),
                name="one_live_registration_per_email_per_event",
            )
        ]

    def __str__(self) -> str:
        return self.code
