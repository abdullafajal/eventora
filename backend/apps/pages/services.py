import logging
from typing import TYPE_CHECKING, Any

from django.core.exceptions import ValidationError
from django.core.files import File
from django.db import transaction
from django.db.models import Max

from apps.accounts.models import User
from apps.core.models import AuditLog
from apps.core.services import create_with_audit, record_audit, update_with_audit

from .models import LandingPage, PageImage, PageSection
from .sync import sync_sections

if TYPE_CHECKING:
    from apps.events.models import Event

logger = logging.getLogger(__name__)

MAX_SECTIONS = 20


@transaction.atomic
def create_default_page(*, event: "Event", actor: User) -> LandingPage:
    from apps.events.models import Event  # Local import: events.services imports this module.

    if not isinstance(event, Event):
        raise TypeError("event must be an Event")
    if not isinstance(actor, User):
        raise TypeError("actor must be a User")

    page = create_with_audit(LandingPage, actor=actor, event=event, headline=event.name)
    add_section(
        page, actor=actor, section_type=PageSection.Type.ABOUT, content={"body": event.description}
    )
    return page


def update_page(page: LandingPage, *, actor: User, **data: Any) -> LandingPage:
    if not isinstance(page, LandingPage):
        raise TypeError("page must be a LandingPage")
    if not isinstance(actor, User):
        raise TypeError("actor must be a User")

    return update_with_audit(page, actor=actor, **data)


@transaction.atomic
def add_section(
    page: LandingPage,
    *,
    actor: User,
    section_type: str,
    title: str = "",
    content: dict[str, Any] | None = None,
) -> PageSection:
    if not isinstance(page, LandingPage):
        raise TypeError("page must be a LandingPage")
    if not isinstance(actor, User):
        raise TypeError("actor must be a User")
    if not isinstance(section_type, str):
        raise TypeError("section_type must be a string")
    if not isinstance(title, str):
        raise TypeError("title must be a string")
    if content is not None and not isinstance(content, dict):
        raise TypeError("content must be a dict or None")

    sections = PageSection.objects.filter(page=page)
    if sections.count() >= MAX_SECTIONS:
        raise ValidationError(f"A page can have at most {MAX_SECTIONS} sections.")
    last = sections.aggregate(last=Max("position"))["last"]
    return create_with_audit(
        PageSection,
        actor=actor,
        page=page,
        section_type=section_type,
        title=title or PageSection.Type(section_type).label,
        content=content or {},
        position=0 if last is None else last + 1,
    )


def update_section(section: PageSection, *, actor: User, **data: Any) -> PageSection:
    if not isinstance(section, PageSection):
        raise TypeError("section must be a PageSection")
    if not isinstance(actor, User):
        raise TypeError("actor must be a User")

    return update_with_audit(section, actor=actor, **data)


@transaction.atomic
def reorder_sections(page: LandingPage, *, actor: User, ids: list[int]) -> None:
    if not isinstance(page, LandingPage):
        raise TypeError("page must be a LandingPage")
    if not isinstance(actor, User):
        raise TypeError("actor must be a User")
    if not isinstance(ids, list):
        raise TypeError("ids must be a list")

    from apps.events.cache import invalidate_event  # Local: events.services imports us.

    sections = {s.pk: s for s in PageSection.objects.select_for_update().filter(page=page)}
    if sorted(ids) != sorted(sections):
        raise ValidationError({"ids": "Send every section id of this page exactly once."})
    for position, pk in enumerate(ids):
        sections[pk].position = position
    # bulk_update skips save hooks, so the action is audited once on the page.
    PageSection.objects.bulk_update(sections.values(), ["position"])
    invalidate_event(page.event)
    record_audit(AuditLog.Action.UPDATE, page, actor=actor, changes={"section_order": ids})


def add_image(page: LandingPage, *, actor: User, image: File) -> PageImage:
    if not isinstance(page, LandingPage):
        raise TypeError("page must be a LandingPage")
    if not isinstance(actor, User):
        raise TypeError("actor must be a User")
    if not isinstance(image, File):
        raise TypeError("image must be a File")

    result = create_with_audit(PageImage, actor=actor, page=page, image=image)
    logger.info("Page image uploaded page_id=%s image_id=%s", page.pk, result.pk)
    return result


@transaction.atomic
def save_document(
    page: LandingPage, *, actor: User, sections: list[dict[str, Any]], **data: Any
) -> LandingPage:
    """Save everything the drag-and-drop builder holds, all or nothing."""
    if not isinstance(page, LandingPage):
        raise TypeError("page must be a LandingPage")
    if not isinstance(actor, User):
        raise TypeError("actor must be a User")
    if not isinstance(sections, list):
        raise TypeError("sections must be a list")

    update_with_audit(page, actor=actor, **data)
    sync_sections(model=PageSection, parent_field="page", parent=page, blocks=sections, actor=actor)
    logger.info("Event page saved page_id=%s", page.pk)
    return page
