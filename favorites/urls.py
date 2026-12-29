from django.urls import path

from . import views

app_name = "favorites"

urlpatterns = [
    path(
        "<uuid:public_token>/<int:photo_id>/toggle-favorite/",
        views.toggle_favorite,
        name="toggle_favorite",
    ),
    path(
        "<uuid:public_token>/<int:photo_id>/download/",
        views.download_photo,
        name="download_photo",
    ),
    path(
        "<uuid:public_token>/download-zip/",
        views.download_gallery_zip,
        name="download_gallery_zip",
    ),
]
