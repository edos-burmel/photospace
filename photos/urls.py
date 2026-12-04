from django.urls import path

from . import views

app_name = "photos"

urlpatterns = [path("<int:gallery_id>/upload/", views.upload_images, name="upload")]
