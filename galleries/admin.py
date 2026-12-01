from django.contrib import admin

from .models import Gallery


@admin.register(Gallery)
class GalleryAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "title",
        "owner",
        "is_public",
        "created_at",
        "updated_at",
    ]

    list_filter = [
        "is_public",
        "created_at",
        "updated_at",
    ]

    date_hierarchy = "created_at"

    search_fields = [
        "title",
        "description",
        "=public_token",
        "owner__username",
        "owner__email",
    ]

    raw_id_fields = ["owner"]
    list_select_related = ["owner"]
    readonly_fields = ["public_token", "created_at", "updated_at"]
