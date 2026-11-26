from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    pass


class Profile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile"
    )

    avatar = models.ImageField(upload_to="avatars/%Y/%m/%d/", blank=True)

    bio = models.TextField(blank=True)

    instagram = models.URLField(blank=True)

    website = models.URLField(blank=True)

    def __str__(self):
        return f"Profile of {self.user.username}"
