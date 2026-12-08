from django.urls import path

from . import views

PREFIX = "events/<int:event_id>/page/"

urlpatterns = [
    path(PREFIX, views.PageView.as_view(), name="page"),
    path(f"{PREFIX}document/", views.PageDocumentView.as_view(), name="page-document"),
    path(f"{PREFIX}images/", views.PageImageView.as_view(), name="page-images"),
    path(f"{PREFIX}sections/", views.SectionListView.as_view(), name="section-list"),
    path(f"{PREFIX}sections/reorder/", views.SectionReorderView.as_view(), name="section-reorder"),
    path(f"{PREFIX}sections/<int:pk>/", views.SectionDetailView.as_view(), name="section-detail"),
]
