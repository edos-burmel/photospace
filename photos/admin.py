from django.contrib import admin

from .models import Photo


@admin.register(Photo)
class PhotoAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "gallery",
        "image",
        "uploaded_at",
        "order",
        "caption",
    ]

    list_filter = [
        "uploaded_at",
    ]

    date_hierarchy = "uploaded_at"

    search_fields = [
        "gallery__title",
        "caption",
    ]

    raw_id_fields = ["gallery"]
    list_select_related = ["gallery"]
    readonly_fields = ["uploaded_at"]
    list_editable = ["order", "caption"]
