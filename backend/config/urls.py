from django.conf import settings
from django.conf.urls.static import static
from django.urls import URLPattern, URLResolver, include, path

urlpatterns: list[URLPattern | URLResolver] = [
    path("api/v1/", include("apps.core.api.urls")),
    path("api/v1/auth/", include("apps.accounts.api.urls")),
    path("api/v1/", include("apps.events.api.urls")),
    path("api/v1/", include("apps.pages.api.urls")),
    path("api/v1/", include("apps.formbuilder.api.urls")),
    path("api/v1/", include("apps.registrations.api.urls")),
    path("api/v1/", include("apps.sites.api.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
