from django.urls import path
from rest_framework.routers import SimpleRouter

from . import views

router = SimpleRouter()
router.register("events", views.EventViewSet, basename="event")

urlpatterns = [
    path(
        "public/organizations/<slug:slug>/",
        views.PublicOrganizationView.as_view(),
        name="public-organization",
    ),
    path("dashboard/", views.DashboardView.as_view(), name="dashboard"),
    path(
        "dashboard/analytics/",
        views.DashboardAnalyticsView.as_view(),
        name="dashboard-analytics",
    ),
    path("events/<int:event_id>/tickets/", views.TicketListView.as_view(), name="ticket-list"),
    path(
        "events/<int:event_id>/tickets/<int:pk>/",
        views.TicketDetailView.as_view(),
        name="ticket-detail",
    ),
    *router.urls,
]
