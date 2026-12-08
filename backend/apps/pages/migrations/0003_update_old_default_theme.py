"""Pages still on the old default look move to the new one. Customised themes are kept."""

from django.db import migrations

from apps.pages.themes import electric_theme

OLD_DEFAULT = {
    "primary_color": "#E97108",
    "background_color": "#0B0B0F",
    "text_color": "#FFF8EF",
    "font": "sans",
}


def update(apps, schema_editor) -> None:
    pages = apps.get_model("pages", "LandingPage")._default_manager
    for page in pages.filter(theme=OLD_DEFAULT):
        page.theme = electric_theme()
        page.save(update_fields=["theme"])


class Migration(migrations.Migration):
    dependencies = [("pages", "0002_pagesection_style_alter_pagesection_section_type")]
    operations = [migrations.RunPython(update, migrations.RunPython.noop)]
