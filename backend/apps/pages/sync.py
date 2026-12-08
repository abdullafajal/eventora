"""Save a whole drag-and-drop document: the list of blocks in their new order."""

from typing import Any

from django.core.exceptions import ValidationError
from django.db import models, transaction

from apps.accounts.models import User
from apps.core.services import create_with_audit, update_with_audit

MAX_BLOCKS = 30


@transaction.atomic
def sync_sections(
    *,
    model: type[models.Model],
    parent_field: str,
    parent: models.Model,
    blocks: list[dict[str, Any]],
    actor: User,
) -> None:
    """Create, update, reorder and soft delete rows so they match `blocks`.

    Blocks with an `id` update that row; blocks without one are new. Rows that are not
    mentioned are soft deleted. Every change is audited and invalidates caches.
    """
    if not (isinstance(model, type) and issubclass(model, models.Model)):
        raise TypeError("model must be a model class")
    if not isinstance(parent_field, str):
        raise TypeError("parent_field must be a string")
    if not isinstance(parent, models.Model):
        raise TypeError("parent must be a model instance")
    if not isinstance(blocks, list):
        raise TypeError("blocks must be a list")
    if not isinstance(actor, User):
        raise TypeError("actor must be a User")

    if len(blocks) > MAX_BLOCKS:
        raise ValidationError({"sections": f"A page can have at most {MAX_BLOCKS} blocks."})

    manager = model._default_manager
    existing = {row.pk: row for row in manager.select_for_update().filter(**{parent_field: parent})}
    wanted = [block["id"] for block in blocks if block.get("id")]
    if len(set(wanted)) != len(wanted) or not set(wanted) <= set(existing):
        # Also stops anyone from editing a block that belongs to another page.
        raise ValidationError({"sections": "The page changed. Reload and try again."})

    for position, block in enumerate(blocks):
        data: dict[str, Any] = {k: block[k] for k in ("title", "content", "style") if k in block}
        data["position"] = position
        if block.get("id"):
            row = existing[block["id"]]
            if row.section_type != block["section_type"]:  # type: ignore[attr-defined]
                raise ValidationError({"sections": "A block's type cannot be changed."})
            update_with_audit(row, actor=actor, **data)
        else:
            create_with_audit(
                model,
                actor=actor,
                section_type=block["section_type"],
                **{parent_field: parent},
                **data,
            )

    for pk, row in existing.items():
        if pk not in wanted:
            row.soft_delete(actor=actor)  # type: ignore[attr-defined]
