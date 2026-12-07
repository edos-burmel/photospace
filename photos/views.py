from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST

from galleries.models import Gallery

from .forms import PhotoMetaForm, PhotoUploadForm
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


@login_required
@require_POST
def set_cover_gallery_photo(request, photo_id):
    photo = get_object_or_404(
        Photo.objects.select_related("gallery"),
        pk=photo_id,
        gallery__owner=request.user,
    )

    gallery = photo.gallery
    gallery.cover = photo
    gallery.save(update_fields=["cover"])

    messages.success(request, "Обкладинку галереї оновлено.")
    return redirect(gallery)


def _delete_storage_files(files):
    for storage, name in files:
        storage.delete(name)


@login_required
@require_POST
def delete_photo(request, photo_id):
    photo = get_object_or_404(
        Photo.objects.select_related("gallery"),
        pk=photo_id,
        gallery__owner=request.user,
    )

    gallery = photo.gallery
    was_cover = gallery.cover_id == photo.id
    files_to_delete = [
        (f.storage, f.name) for f in (photo.image, photo.thumbnail) if f and f.name
    ]

    with transaction.atomic():
        photo.delete()
        if was_cover:
            gallery.cover = gallery.photos.first()

            gallery.save(update_fields=["cover"])

        if files_to_delete:
            transaction.on_commit(lambda: _delete_storage_files(files_to_delete))

    if was_cover and gallery.cover_id is not None:
        messages.success(request, "Фото видалено. Обкладинку оновлено автоматично.")
    elif was_cover:
        messages.success(request, "Фото видалено. Обкладинку скинуто.")
    else:
        messages.success(request, "Фото успішно видалено.")

    return redirect(gallery)


@login_required
@require_POST
def update_photo_meta(request, photo_id):
    photo = get_object_or_404(
        Photo.objects.select_related("gallery"),
        pk=photo_id,
        gallery__owner=request.user,
    )
    gallery = photo.gallery
    form = PhotoMetaForm(request.POST, instance=photo)

    if not form.is_valid():
        for errors in form.errors.values():
            for error in errors:
                messages.error(request, error)
        return redirect(gallery)

    if form.has_changed():
        updated_photo = form.save(commit=False)
        updated_photo.save(update_fields=["caption", "order"])
        messages.success(request, "Дані фото внесено.")
    else:
        messages.info(request, "Змін не внесено.")

    return redirect(gallery)
