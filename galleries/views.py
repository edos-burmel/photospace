from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render

from .models import Gallery


@login_required
def gallery_list(request):
    galleries = Gallery.objects.filter(owner=request.user)
    return render(request, "galleries/gallery_list.html", {"galleries": galleries})


@login_required
def gallery_detail(request, pk):
    gallery = get_object_or_404(Gallery, pk=pk, owner=request.user)

    return render(request, "galleries/gallery_detail.html", {"gallery": gallery})
