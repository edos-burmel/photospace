from django.db import models


class Favorite(models.Model):
    visitor_token = models.UUIDField(
        db_index=True,
        editable=False,
    )
    photo = models.ForeignKey(
        "photos.Photo",
        on_delete=models.CASCADE,
        related_name="favorites",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["visitor_token", "photo"], name="unique_visitor_photo_favorite"
            )
        ]
        verbose_name = "Обране Фото"
        verbose_name_plural = "Обрані Фото"

    def __str__(self):
        return f"Favorite # {self.photo_id}({str(self.visitor_token)[:8]})"
