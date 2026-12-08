"""Turn an organization name into a safe, unused subdomain label."""

import secrets
from collections.abc import Callable

from django.utils.text import slugify

# Names the platform itself may need.
RESERVED = frozenset(
    "admin api app assets auth blog cdn dashboard help localhost login mail media "
    "signup static status support www".split()
)


def unique_subdomain(name: str, is_taken: Callable[[str], bool]) -> str:
    if not isinstance(name, str):
        raise TypeError("name must be a string")
    if not callable(is_taken):
        raise TypeError("is_taken must be callable")

    # DNS labels allow letters, digits and inner hyphens only.
    base = "-".join(filter(None, slugify(name).replace("_", "-").split("-")))
    base = base[:40].strip("-") or "org"
    label = base
    while label in RESERVED or is_taken(label):
        label = f"{base}-{secrets.token_hex(2)}"
    return label
