"""Give existing organizations a subdomain."""

from django.db import migrations

from apps.accounts.subdomains import unique_subdomain


def fill(apps, schema_editor) -> None:
    organizations = apps.get_model("accounts", "Organization")._default_manager
    for organization in organizations.filter(slug="").order_by("id"):
        organization.slug = unique_subdomain(
            organization.name, lambda label: organizations.filter(slug=label).exists()
        )
        organization.save(update_fields=["slug"])


class Migration(migrations.Migration):
    dependencies = [("accounts", "0002_organization_slug")]
    operations = [migrations.RunPython(fill, migrations.RunPython.noop)]
