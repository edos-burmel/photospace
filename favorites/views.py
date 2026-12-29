import uuid
from pathlib import Path

from django.conf import settings
from django.contrib import messages
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.utils.text import slugify
from django.views.decorators.http import require_GET, require_POST

from photos.models import Photo
from photos.services import build_photos_zip
from sharing.services import get_accessible_gallery

from .models import Favorite
from .services import VISITOR_COOKIE_MAX_AGE, VISITOR_COOKIE_NAME, get_visitor_token


@require_POST
def toggle_favorite(request, public_token, photo_id):
    gallery = get_accessible_gallery(request, public_token)
    photo = get_object_or_404(Photo, pk=photo_id, gallery=gallery)

    visitor_token = get_visitor_token(request)

    should_set_cookie = False

    if not visitor_token:
        visitor_token = uuid.uuid4()
        should_set_cookie = True

    favorite, created = Favorite.objects.get_or_create(
        visitor_token=visitor_token,
        photo=photo,
    )
    if not created:
        favorite.delete()

    public_url = reverse(
        "sharing:public_detail", kwargs={"public_token": gallery.public_token}
    )

    if request.POST.get("filter") == "favorites":
        public_url += "?filter=favorites"

    public_url += f"#photo-{photo.pk}"

    response = redirect(public_url)

    if should_set_cookie:
        response.set_cookie(
            VISITOR_COOKIE_NAME,
            str(visitor_token),
            max_age=VISITOR_COOKIE_MAX_AGE,
            path="/",
            httponly=True,
            samesite="Lax",
            secure=settings.USE_HTTPS_COOKIES,
        )
    return response


@require_GET
def download_photo(request, public_token, photo_id):
    gallery = get_accessible_gallery(request, public_token)
    photo = get_object_or_404(Photo, pk=photo_id, gallery=gallery)

    original_ext = Path(photo.image.name).suffix.lower()

    try:
        response = FileResponse(
            photo.image.open("rb"),
            as_attachment=True,
            filename=f"photo-{photo.pk}{original_ext}",
        )

    except FileNotFoundError:
        raise Http404

    response["Cache-Control"] = "private, no-store"
    response["X-Robots-Tag"] = "noindex, nofollow"

    return response


@require_GET
def download_gallery_zip(request, public_token):
    gallery = get_accessible_gallery(request, public_token)
    photos = gallery.photos.order_by("order", "-uploaded_at", "pk")
    visitor_token = get_visitor_token(request)
    scope = request.GET.get("scope")

    if scope == "favorites":
        if visitor_token:
            favorite_photo_ids = set(
                Favorite.objects.filter(
                    visitor_token=visitor_token, photo__gallery=gallery
                ).values_list("photo_id", flat=True)
            )

        else:
            favorite_photo_ids = set()

        photos = photos.filter(id__in=favorite_photo_ids)

    if not photos.exists():
        messages.warning(request, "Немає фотографій для завантаження.")

        return redirect("sharing:public_detail", public_token=gallery.public_token)

    tmp_file, added, _ = build_photos_zip(photos)

    if added == 0:
        tmp_file.close()
        messages.warning(
            request, "Не вдалося підготувати архів: файли фотографій недоступні"
        )
        return redirect("sharing:public_detail", public_token=gallery.public_token)

    zip_slug = (
        slugify(gallery.title or "", allow_unicode=True)[:60].strip("-")
        or f"gallery-{gallery.pk}"
    )

    if scope == "favorites":
        zip_slug += "-favorites"

    zip_filename = f"{zip_slug}.zip"

    response = FileResponse(
        tmp_file,
        as_attachment=True,
        filename=zip_filename,
        content_type="application/zip",
    )

    response["Cache-Control"] = "private, no-store"
    response["X-Robots-Tag"] = "noindex, nofollow"

    return response
