from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from photos.forms import MAX_FILE_SIZE_MB, MAX_FILES_PER_UPLOAD, PhotoUploadForm

from .forms import GalleryForm
from .models import Gallery


@login_required
def gallery_list(request):
    galleries = Gallery.objects.filter(owner=request.user).select_related("cover")
    return render(request, "galleries/gallery_list.html", {"galleries": galleries})


@login_required
def gallery_detail(request, pk):
    gallery = get_object_or_404(Gallery, pk=pk, owner=request.user)
    photos = gallery.photos.all()
    public_path = reverse(
        "sharing:public_detail",
        kwargs={"public_token": gallery.public_token},
    )
    public_url = request.build_absolute_uri(public_path)
    upload_form = PhotoUploadForm()
    context = {
        "gallery": gallery,
        "upload_form": upload_form,
        "photos": photos,
        "settings_form": GalleryForm(instance=gallery),
        "max_files_per_upload": MAX_FILES_PER_UPLOAD,
        "max_file_size_mb": MAX_FILE_SIZE_MB,
        "public_url": public_url,
    }

    return render(request, "galleries/gallery_detail.html", context)


@login_required
def gallery_create(request):
    if request.method == "POST":
        form = GalleryForm(request.POST)
        if form.is_valid():
            gallery = form.save(commit=False)
            gallery.owner = request.user
            gallery.save()
            messages.success(request, "Галерею успішно створено!")
            return redirect(gallery)
    else:
        form = GalleryForm()

    return render(
        request, "galleries/gallery_form.html", {"form": form, "is_edit": False}
    )


@login_required
def gallery_update(request, pk):
    gallery = get_object_or_404(Gallery, pk=pk, owner=request.user)
    if request.method == "POST":
        form = GalleryForm(request.POST, instance=gallery)
        if form.is_valid():
            gallery = form.save()
            messages.success(request, "Галерею успішно оновлено!")
            return redirect(f"{gallery.get_absolute_url()}#settings")
    else:
        form = GalleryForm(instance=gallery)

    return render(
        request,
        "galleries/gallery_form.html",
        {"form": form, "gallery": gallery, "is_edit": True},
    )


@login_required
def gallery_delete(request, pk):
    gallery = get_object_or_404(Gallery, pk=pk, owner=request.user)
    if request.method == "POST":
        gallery.delete()
        messages.success(request, "Галерею успішно видалено!")
        return redirect("galleries:list")
    return render(
        request, "galleries/gallery_confirm_delete.html", {"gallery": gallery}
    )
