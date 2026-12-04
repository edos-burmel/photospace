from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST

from galleries.models import Gallery

from .forms import PhotoUploadForm
from .models import Photo


@login_required
@require_POST
def upload_images(request, gallery_id):
    gallery = get_object_or_404(Gallery, pk=gallery_id, owner=request.user)
    form = PhotoUploadForm(request.POST, request.FILES)

    if not form.is_valid():
        for errors in form.errors.values():
            for error in errors:
                messages.error(request, error)
        return redirect(gallery)

    files = form.cleaned_data["images"]
    created_photos = []

    with transaction.atomic():
        for f in files:
            photo = Photo.objects.create(gallery=gallery, image=f)

            created_photos.append(photo)

        if created_photos and gallery.cover_id is None:
            gallery.cover = created_photos[0]
            gallery.save(update_fields=["cover"])

    messages.success(request, f"Додано фото: {len(created_photos)}.")
    return redirect(gallery)
