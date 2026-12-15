from django.db.models import Q
from django.shortcuts import get_object_or_404, render

from galleries.models import Gallery


def public_gallery_detail(request, public_token):
    queryset = Gallery.objects.select_related("owner", "owner__profile", "cover")
    access_filter = Q(is_public=True)

    if request.user.is_authenticated:
        access_filter |= Q(owner=request.user)

    gallery = get_object_or_404(
        queryset,
        access_filter,
        public_token=public_token,
    )
    photos = gallery.photos.all()
    is_owner_preview = not gallery.is_public
    context = {
        "gallery": gallery,
        "is_owner_preview": is_owner_preview,
        "photos": photos,
    }

    return render(request, "sharing/public_gallery.html", context)
