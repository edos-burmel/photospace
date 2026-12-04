import uuid
from pathlib import Path

from django.db import models

from .services import generate_thumbnail


def _build_upload_path(
    gallery_id: int, subdir: str, filename: str, ext: str | None = None
) -> str:
    original_ext = Path(filename).suffix.lower()
    final_ext = ext if ext is not None else original_ext
    return f"photos/{gallery_id}/{subdir}/{uuid.uuid4().hex}{final_ext}"


def photo_upload_path(instance, filename):
    return _build_upload_path(instance.gallery_id, "originals", filename)


def thumbnail_upload_path(instance, filename):
    return _build_upload_path(instance.gallery_id, "thumbnails", filename, ext=".jpg")


class Photo(models.Model):
    gallery = models.ForeignKey(
        "galleries.Gallery",
        on_delete=models.CASCADE,
        related_name="photos",
        verbose_name="Галерея",
    )
    image = models.ImageField(upload_to=photo_upload_path, verbose_name="Зображення")
    uploaded_at = models.DateTimeField(
        auto_now_add=True, verbose_name="Дата завантаження"
    )
    thumbnail = models.ImageField(
        upload_to=thumbnail_upload_path, blank=True, verbose_name="Мініатюра"
    )
    order = models.PositiveIntegerField(default=0, verbose_name="Порядок відображення")
    caption = models.CharField(max_length=255, blank=True, verbose_name="Підпис")

    def save(self, *args, **kwargs):
        if self.image and not self.thumbnail:
            thumb_file = generate_thumbnail(self.image)
            self.thumbnail.save(thumb_file.name, thumb_file, save=False)
        super().save(*args, **kwargs)

    class Meta:
        ordering = ["order", "-uploaded_at"]
        indexes = [
            models.Index(fields=["gallery", "order"]),
        ]
        verbose_name = "Фото"
        verbose_name_plural = "Фотографії"

    def __str__(self):
        return f"Photo {self.id} in Gallery {self.gallery_id}"
