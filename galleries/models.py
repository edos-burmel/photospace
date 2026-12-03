import uuid

from django.conf import settings
from django.db import models
from django.urls import reverse


class Gallery(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="galleries",
        verbose_name="Власник",
    )
    title = models.CharField(
        max_length=200,
        verbose_name="Назва галереї",
    )
    description = models.TextField(
        blank=True,
        verbose_name="Опис",
    )
    event_date = models.DateField(
        null=True,
        blank=True,
        verbose_name="Дата події",
    )
    public_token = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
        verbose_name="Публічний токен",
    )
    is_public = models.BooleanField(
        default=False,
        verbose_name="Публічний доступ",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата створення",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Дата оновлення",
    )
    cover = models.ForeignKey(
        "photos.Photo",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="+",
        verbose_name="Обкладинка",
    )

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["owner", "-created_at"])]
        verbose_name_plural = "Галереї"
        verbose_name = "Галерея"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("galleries:detail", kwargs={"pk": self.pk})
