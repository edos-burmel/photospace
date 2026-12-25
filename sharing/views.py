import uuid

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from favorites.models import Favorite
from favorites.services import get_visitor_token
from galleries.models import Gallery

from .services import get_accessible_gallery


def public_gallery_detail(request, public_token):
    gallery = get_accessible_gallery(request, public_token)
    visitor_token = get_visitor_token(request)

    if visitor_token:
        favorite_photo_ids = set(
            Favorite.objects.filter(
                visitor_token=visitor_token, photo__gallery=gallery
            ).values_list("photo_id", flat=True)
        )
    else:
        favorite_photo_ids = set()

    photos = gallery.photos.all()

    if request.GET.get("filter") == "favorites":
        photos = photos.filter(id__in=favorite_photo_ids)
        active_filter = "favorites"
    else:
        active_filter = "all"

    is_owner_preview = not gallery.is_public
    context = {
        "gallery": gallery,
        "is_owner_preview": is_owner_preview,
        "photos": photos,
        "favorite_photo_ids": favorite_photo_ids,
        "active_filter": active_filter,
        "favorite_count": len(favorite_photo_ids),
    }

    return render(request, "sharing/public_gallery.html", context)


@login_required
@require_POST
def toggle_public(request, gallery_id):
    gallery = get_object_or_404(Gallery, pk=gallery_id, owner=request.user)

    gallery.is_public = not gallery.is_public

    gallery.save(update_fields=["is_public", "updated_at"])

    if gallery.is_public:
        messages.success(request, "Галерею тепер відкрито для всіх (публічний доступ).")
    else:
        messages.success(request, "Галерею переведено у приватний режим.")

    return redirect(f"{gallery.get_absolute_url()}#sharing")


@login_required
@require_POST
def regenerate_token(request, gallery_id):
    gallery = get_object_or_404(Gallery, pk=gallery_id, owner=request.user)

    gallery.public_token = uuid.uuid4()

    gallery.save(update_fields=["public_token", "updated_at"])

    messages.success(request, "Нове посилання створено. Старе більше не діє.")

    return redirect(f"{gallery.get_absolute_url()}#sharing")
