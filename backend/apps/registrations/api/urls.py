from django.urls import path

from . import views

EVENT = "events/<int:event_id>/"

urlpatterns = [
    path("public/events/<slug:slug>/", views.PublicEventView.as_view(), name="public-event"),
    path(
        "public/events/<slug:slug>/register/",
        views.PublicRegisterView.as_view(),
        name="public-register",
    ),
    path(
        "public/registrations/<str:code>/",
        views.PublicConfirmationView.as_view(),
        name="public-confirmation",
    ),
    path(
        "public/registrations/<str:code>/ticket/",
        views.PublicTicketView.as_view(),
        name="public-ticket",
    ),
    path(f"{EVENT}preview/", views.PreviewView.as_view(), name="preview"),
    path(f"{EVENT}stats/", views.StatsView.as_view(), name="stats"),
    path(f"{EVENT}registrations/", views.ParticipantListView.as_view(), name="participants"),
    path(
        f"{EVENT}registrations/export/",
        views.ParticipantExportView.as_view(),
        name="participants-export",
    ),
    path(
        f"{EVENT}registrations/<int:pk>/",
        views.ParticipantDetailView.as_view(),
        name="participant-detail",
    ),
]
