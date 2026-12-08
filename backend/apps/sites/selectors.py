from typing import Any

from apps.accounts.models import Organization
from apps.pages.themes import electric_theme

from .models import SiteDesign, SiteSection


def site_document(organization: Organization) -> dict[str, Any]:
    """Theme and blocks of a site, with a ready-made starting design if none was saved."""
    if not isinstance(organization, Organization):
        raise TypeError("organization must be an Organization")

    design = SiteDesign.objects.filter(organization=organization).first()
    if design is None:
        return {"theme": electric_theme(), "sections": default_sections(organization)}
    return {
        "theme": design.theme,
        "sections": list(
            SiteSection.objects.filter(design=design).values(
                "id", "section_type", "title", "content", "style"
            )
        ),
    }


def default_sections(organization: Organization) -> list[dict[str, Any]]:
    if not isinstance(organization, Organization):
        raise TypeError("organization must be an Organization")

    blocks: list[tuple[str, str, dict[str, Any], dict[str, str]]] = [
        (
            "hero",
            "",
            {
                "kicker": "Welcome to",
                "heading": organization.name,
                "text": organization.description[:300],
                "button_label": "See events",
                "button_url": "#events",
                "image": "",
            },
            {},
        ),
        ("band", "", {"words": "Events · Register free · Join us"}, {"tone": "primary"}),
        ("events", "Our events", {"empty_text": "No upcoming events right now."}, {}),
    ]
    return [
        {"id": None, "section_type": kind, "title": title, "content": content, "style": style}
        for kind, title, content, style in blocks
    ]
