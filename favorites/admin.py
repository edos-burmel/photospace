from django.contrib import admin

from .models import Favorite


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = [
        "visitor_token",
        "photo",
        "created_at",
    ]
    list_select_related = ["photo"]
    readonly_fields = ["visitor_token", "created_at"]
    raw_id_fields = ["photo"]
