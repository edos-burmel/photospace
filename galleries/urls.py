from django.urls import path

from . import views

app_name = "galleries"

urlpatterns = [
    path("", views.gallery_list, name="list"),
    path("create/", views.gallery_create, name="create"),
    path("<int:pk>/", views.gallery_detail, name="detail"),
    path("<int:pk>/edit/", views.gallery_update, name="update"),
    path("<int:pk>/delete/", views.gallery_delete, name="delete"),
]
