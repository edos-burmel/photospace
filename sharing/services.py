from django.db.models import Q
from django.shortcuts import get_object_or_404

from galleries.models import Gallery


def get_accessible_gallery(request, public_token):
    queryset = Gallery.objects.select_related("owner", "owner__profile", "cover")
    access_filter = Q(is_public=True)

    if request.user.is_authenticated:
        access_filter |= Q(owner=request.user)

    gallery = get_object_or_404(
        queryset,
        access_filter,
        public_token=public_token,
    )
    return gallery
