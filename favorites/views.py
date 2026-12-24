import uuid

from django.conf import settings
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views.decorators.http import require_POST

from photos.models import Photo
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
