import logging
from typing import Any

from django.core.files import File
from django.db import transaction

from apps.accounts.models import Organization, User
from apps.core.services import create_with_audit, update_with_audit
from apps.pages.sync import sync_sections

from .models import SiteDesign, SiteImage, SiteSection

logger = logging.getLogger(__name__)


@transaction.atomic
def save_site(
    organization: Organization,
    *,
    actor: User,
    theme: dict[str, str],
    sections: list[dict[str, Any]],
) -> SiteDesign:
    if not isinstance(organization, Organization):
        raise TypeError("organization must be an Organization")
    if not isinstance(actor, User):
        raise TypeError("actor must be a User")
    if not isinstance(theme, dict):
        raise TypeError("theme must be a dict")
    if not isinstance(sections, list):
        raise TypeError("sections must be a list")

    # Lock the organization so two saves cannot create two designs.
    Organization.objects.select_for_update().get(pk=organization.pk)
    design = SiteDesign.objects.filter(organization=organization).first()
    if design is None:
        design = create_with_audit(SiteDesign, actor=actor, organization=organization, theme=theme)
    else:
        update_with_audit(design, actor=actor, theme=theme)
    sync_sections(
        model=SiteSection,
        parent_field="design",
        parent=design,
        blocks=sections,
        actor=actor,
    )
    logger.info("Organization site saved organization_id=%s", organization.pk)
    return design


def add_image(organization: Organization, *, actor: User, image: File) -> SiteImage:
    if not isinstance(organization, Organization):
        raise TypeError("organization must be an Organization")
    if not isinstance(actor, User):
        raise TypeError("actor must be a User")
    if not isinstance(image, File):
        raise TypeError("image must be a File")

    return create_with_audit(SiteImage, actor=actor, organization=organization, image=image)
