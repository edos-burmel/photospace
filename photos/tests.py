import io
import tempfile

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from galleries.models import Gallery

from .models import Photo

User = get_user_model()


def make_fake_image(
    name="image.jpg",
    size=(20, 20),
    color="blue",
    fmt="JPEG",
    content_type="image/jpeg",
):

    buffer = io.BytesIO()
    Image.new("RGB", size, color=color).save(buffer, format=fmt)
    return SimpleUploadedFile(name, buffer.getvalue(), content_type=content_type)


class BasePhotoTestCase(TestCase):
    @classmethod
    def setUpClass(cls):
        cls._temp_dir = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls._temp_dir.cleanup)
        cls.enterClassContext(override_settings(MEDIA_ROOT=cls._temp_dir.name))
        super().setUpClass()

    @classmethod
    def setUpTestData(cls):
        cls.owner = User.objects.create_user(
            username="John",
            password="john-pass-123",
        )
        cls.other_user = User.objects.create_user(
            username="Jack",
            password="jack-pass-123",
        )
        cls.gallery = Gallery.objects.create(
            owner=cls.owner,
            title="Весільна фотосессія",
        )

    def create_photo(self, gallery=None, caption="", order=0):
        return Photo.objects.create(
            gallery=gallery or self.gallery,
            image=make_fake_image(),
            caption=caption,
            order=order,
            thumbnail=make_fake_image(name="thumb.jpg"),
        )


class PhotoUploadAndPermissionTest(BasePhotoTestCase):
    def test_owner_can_upload_multiple_photos(self):
        self.client.force_login(self.owner)
        url = reverse("photos:upload", kwargs={"gallery_id": self.gallery.id})

        response = self.client.post(
            url,
            {"images": [make_fake_image("1.jpg"), make_fake_image("2.jpg")]},
        )

        self.assertRedirects(response, self.gallery.get_absolute_url())

        photos = Photo.objects.filter(gallery=self.gallery)
        self.assertEqual(photos.count(), 2)

        first_photo = photos.first()

        self.assertTrue(bool(first_photo.thumbnail))

        self.gallery.refresh_from_db()
        self.assertIsNotNone(self.gallery.cover_id)

    def test_other_user_cannot_upload_photos(self):
        self.client.force_login(self.other_user)
        url = reverse("photos:upload", kwargs={"gallery_id": self.gallery.id})

        response = self.client.post(url, {"images": [make_fake_image()]})

        self.assertEqual(response.status_code, 404)
        self.assertEqual(Photo.objects.count(), 0)

    def test_other_user_cannot_set_main_photo(self):
        photo = self.create_photo()
        self.client.force_login(self.other_user)
        url = reverse("photos:set_cover", kwargs={"photo_id": photo.id})

        response = self.client.post(url)

        self.assertEqual(response.status_code, 404)

        self.gallery.refresh_from_db()

        self.assertIsNone(self.gallery.cover_id)

    def test_other_user_cannot_update_photo_meta(self):
        photo = self.create_photo(caption="Old", order=1)
        self.client.force_login(self.other_user)
        url = reverse("photos:update", kwargs={"photo_id": photo.id})

        response = self.client.post(url, {"caption": "Hacked", "order": 99})

        self.assertEqual(response.status_code, 404)

        photo.refresh_from_db()
        self.assertEqual(photo.caption, "Old")
        self.assertEqual(photo.order, 1)

    def test_other_user_cannot_delete_photo(self):
        photo = self.create_photo()
        self.client.force_login(self.other_user)
        url = reverse("photos:delete", kwargs={"photo_id": photo.id})

        response = self.client.post(url)

        self.assertEqual(response.status_code, 404)

        photo.refresh_from_db()
        self.assertTrue(Photo.objects.filter(pk=photo.pk).exists())
