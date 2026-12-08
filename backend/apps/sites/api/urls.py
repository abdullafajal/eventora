from django.urls import path

from . import views

urlpatterns = [
    path("site/", views.SiteView.as_view(), name="site"),
    path("site/images/", views.SiteImageView.as_view(), name="site-images"),
]
