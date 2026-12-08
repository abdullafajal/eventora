from django.urls import path

from . import views

PREFIX = "events/<int:event_id>/fields/"

urlpatterns = [
    path(PREFIX, views.FieldListView.as_view(), name="field-list"),
    path(f"{PREFIX}reorder/", views.FieldReorderView.as_view(), name="field-reorder"),
    path(f"{PREFIX}<int:pk>/", views.FieldDetailView.as_view(), name="field-detail"),
]
