from django.urls import path

from . import views

app_name = "sharing"

urlpatterns = [
    path("<uuid:public_token>/", views.public_gallery_detail, name="public_detail"),
    path("<int:gallery_id>/toggle-public/", views.toggle_public, name="toggle_public"),
    path(
        "<int:gallery_id>/regenerate-token/",
        views.regenerate_token,
        name="regenerate_token",
    ),
]
