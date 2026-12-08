"""Cache invalidation on every save, including soft delete and restore.

Signals fit here: it is a side effect that must happen whichever code path writes.
QuerySet.update() and bulk operations do not send signals; call invalidate_event there.
"""

from typing import Any

from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from apps.accounts.models import Organization
from apps.core.cache import invalidate
from apps.formbuilder.models import FormField
from apps.pages.models import LandingPage, PageImage, PageSection
from apps.registrations.models import Registration
from apps.sites.models import SiteDesign, SiteSection

from .cache import invalidate_event, organization_scope
from .models import Event, TicketCategory

# How to reach the event from each model that appears in cached data.
EVENT_OF = {
    Event: lambda obj: obj,
    TicketCategory: lambda obj: obj.event,
    FormField: lambda obj: obj.event,
    Registration: lambda obj: obj.event,
    LandingPage: lambda obj: obj.event,
    PageSection: lambda obj: obj.page.event,
    PageImage: lambda obj: obj.page.event,
}


@receiver([post_save, post_delete])
def invalidate_event_data(sender: type, instance: Any, **kwargs: Any) -> None:
    if sender in EVENT_OF:
        invalidate_event(EVENT_OF[sender](instance))


@receiver([post_save, post_delete], sender=Organization)
def invalidate_organization_data(sender: type, instance: Organization, **kwargs: Any) -> None:
    # The organization's name and active flag show on every one of its public pages.
    invalidate(organization_scope(instance.pk))
    for event in Event.all_objects.filter(organization=instance):
        invalidate_event(event)


@receiver([post_save, post_delete], sender=SiteDesign)
@receiver([post_save, post_delete], sender=SiteSection)
def invalidate_site_design(sender: type, instance: Any, **kwargs: Any) -> None:
    design = instance if sender is SiteDesign else instance.design
    invalidate(organization_scope(design.organization_id))
