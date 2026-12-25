from django.urls import path

from . import views

app_name = "favorites"

urlpatterns = [
    path(
        "<uuid:public_token>/<int:photo_id>/toggle-favorite/",
        views.toggle_favorite,
        name="toggle_favorite",
    ),
]
