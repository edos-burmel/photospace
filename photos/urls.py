from django.urls import path

from . import views

app_name = "photos"

urlpatterns = [
    path("<int:gallery_id>/upload/", views.upload_images, name="upload"),
    path("<int:photo_id>/set-cover/", views.set_cover_gallery_photo, name="set_cover"),
    path("<int:photo_id>/delete/", views.delete_photo, name="delete"),
    path("<int:photo_id>/update/", views.update_photo_meta, name="update"),
]
