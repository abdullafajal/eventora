"""Create a demo organization with one published event. Safe to run repeatedly."""

import datetime
import random
from typing import Any

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError, CommandParser
from django.db import transaction
from django.utils import timezone

from apps.accounts import services as account_services
from apps.accounts.models import User
from apps.events import services
from apps.events.cache import invalidate_event
from apps.events.models import Event, TicketCategory
from apps.formbuilder.models import FormField
from apps.registrations.models import Registration

EMAIL = "demo@eventora.local"
PASSWORD = "Demo-pass-2027"
SAMPLE_VALUES = {"name": "full_name", "email": "email", "phone": "phone"}


class Command(BaseCommand):
    help = "Seed demo data for local development."

    def add_arguments(self, parser: CommandParser) -> None:
        parser.add_argument(
            "--with-registrations",
            action="store_true",
            help="Add sample registrations spread over the last 60 days (for the charts).",
        )

    @transaction.atomic
    def handle(self, *args: Any, **options: Any) -> None:
        if not settings.DEBUG:
            raise CommandError("seed_demo has a public password and runs only with DEBUG=True.")
        if User.all_objects.filter(email=EMAIL).exists():
            self.stdout.write("Demo data already exists.")
        else:
            self._create_demo()
        if options["with_registrations"]:
            self._add_registrations()

    def _create_demo(self) -> None:
        organization = account_services.register_organization(
            email=EMAIL, password=PASSWORD, name="Demo Tech Club", phone="+91 9876543210"
        )
        owner = organization.owner
        event = services.create_event(
            organization=organization,
            actor=owner,
            name="TechFest 2027",
            description="A day of talks, workshops and a hack challenge.",
            category="technology",
            date=timezone.localdate() + datetime.timedelta(days=45),
            start_time=datetime.time(10, 0),
            end_time=datetime.time(17, 0),
            venue="Main Auditorium",
            organizer_name="Demo Tech Club",
            contact_email=EMAIL,
            contact_phone="+91 9876543210",
        )
        for name, quantity in (("General", 200), ("Student Pass", 100), ("VIP", 20)):
            services.create_ticket(event=event, actor=owner, name=name, quantity=quantity)
        services.publish_event(event, actor=owner)
        self.stdout.write(f"Demo login: {EMAIL} / {PASSWORD}  Event: /event/{event.slug}")

    def _add_registrations(self) -> None:
        """Written directly, so no confirmation emails go out for made-up people."""
        event = Event.objects.filter(
            organization__owner__email=EMAIL, status=Event.Status.PUBLISHED
        ).first()
        if event is None:
            raise CommandError("The demo organization has no published event.")
        if Registration.objects.filter(event=event, email__startswith="sample").exists():
            self.stdout.write("Sample registrations already exist.")
            return

        tickets = list(TicketCategory.objects.filter(event=event))
        picker = random.Random(7)  # The same picture every time.
        for number in range(1, 141):
            registration = Registration.objects.create(
                event=event,
                ticket_category=picker.choices(tickets, weights=[6, 3, 1][: len(tickets)])[0],
                code=f"EV-SAMPLE{number:04d}",
                full_name=f"Sample Participant {number}",
                email=f"sample{number}@example.com",
                phone=f"90000 {number:05d}",
                answers=[],
            )
            # Same snapshot shape as a real submission, so the details view has content.
            registration.answers = [
                {
                    "key": field.key,
                    "label": field.label,
                    "type": field.field_type,
                    "role": field.role,
                    "value": getattr(registration, SAMPLE_VALUES[field.role]),
                }
                for field in FormField.objects.filter(event=event)
                if field.role in SAMPLE_VALUES
            ]
            registration.save(update_fields=["answers"])
            age = datetime.timedelta(days=int(picker.triangular(0, 60, 0)))
            Registration.objects.filter(pk=registration.pk).update(created_at=timezone.now() - age)
        invalidate_event(event)  # update() sends no signal.
        self.stdout.write("Added 140 sample registrations.")
