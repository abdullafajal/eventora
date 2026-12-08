"""Rename existing duplicate labels so the unique constraint can be added."""

from django.db import migrations


def rename_duplicates(apps, schema_editor) -> None:
    form_field = apps.get_model("formbuilder", "FormField")
    seen: set[tuple[int, str]] = set()
    for field in form_field._default_manager.filter(deleted_at__isnull=True).order_by("id"):
        label, number = field.label.strip(), 1
        while (field.event_id, label.lower()) in seen:
            number += 1
            label = f"{field.label.strip()[:110]} ({number})"
        seen.add((field.event_id, label.lower()))
        if label != field.label:
            field.label = label
            field.save(update_fields=["label"])


class Migration(migrations.Migration):
    dependencies = [("formbuilder", "0001_initial")]
    operations = [migrations.RunPython(rename_duplicates, migrations.RunPython.noop)]
