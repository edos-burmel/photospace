import io
import tempfile
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.contrib.messages import constants as message_levels
from django.contrib.messages import get_messages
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
    mode="RGB",
):

    buffer = io.BytesIO()
    Image.new(mode, size, color=color).save(buffer, format=fmt)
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

        for photo in photos:
            self.assertTrue(bool(photo.thumbnail))
            self.assertTrue(photo.thumbnail.storage.exists(photo.thumbnail.name))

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

        self.assertTrue(Photo.objects.filter(pk=photo.pk).exists())

    def _all_photo_urls(self, photo):
        return [
            reverse("photos:upload", kwargs={"gallery_id": self.gallery.id}),
            reverse("photos:set_cover", kwargs={"photo_id": photo.id}),
            reverse("photos:update", kwargs={"photo_id": photo.id}),
            reverse("photos:delete", kwargs={"photo_id": photo.id}),
        ]

    def test_anonymous_post_redirects_to_login(self):
        image = self.create_photo()
        login_url = reverse("login")

        for url in self._all_photo_urls(image):
            with self.subTest(url=url):
                response = self.client.post(url)
                self.assertEqual(response.status_code, 302)
                self.assertIn(login_url, response.url)

    def test_authenticated_get_returns_405(self):
        image = self.create_photo()
        self.client.force_login(self.owner)

        for url in self._all_photo_urls(image):
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 405)


class PhotoOwnerActionsTest(BasePhotoTestCase):
    def setUp(self):
        self.client.force_login(self.owner)

    def test_owner_can_set_cover(self):
        img1 = self.create_photo()
        img2 = self.create_photo()
        self.gallery.cover = img1
        self.gallery.save(update_fields=["cover"])

        url = reverse("photos:set_cover", kwargs={"photo_id": img2.id})

        response = self.client.post(url)

        self.assertRedirects(response, self.gallery.get_absolute_url())
        self.gallery.refresh_from_db()

        self.assertEqual(self.gallery.cover_id, img2.id)

    def test_owner_can_update_photo(self):
        img = self.create_photo()
        url = reverse("photos:update", kwargs={"photo_id": img.id})

        response = self.client.post(url, {"caption": "Новий", "order": 5})

        self.assertRedirects(response, self.gallery.get_absolute_url())
        img.refresh_from_db()

        self.assertEqual(img.caption, "Новий")
        self.assertEqual(img.order, 5)

    def test_owner_can_delete_photo_and_removes_files(self):
        img = self.create_photo()
        file_name = img.image.name
        thumb_name = img.thumbnail.name
        storage = img.image.storage

        self.assertTrue(storage.exists(file_name))
        self.assertTrue(storage.exists(thumb_name))

        url = reverse("photos:delete", kwargs={"photo_id": img.id})

        with self.captureOnCommitCallbacks(execute=True):
            response = self.client.post(url)

        self.assertRedirects(response, self.gallery.get_absolute_url())

        self.assertFalse(Photo.objects.filter(pk=img.pk).exists())

        self.assertFalse(storage.exists(file_name))
        self.assertFalse(storage.exists(thumb_name))

    def test_deleting_cover_reassigns_and_then_clears(self):
        img1 = self.create_photo(order=1)
        img2 = self.create_photo(order=2)
        self.gallery.cover = img1
        self.gallery.save(update_fields=["cover"])

        response = self.client.post(
            reverse("photos:delete", kwargs={"photo_id": img1.id})
        )

        self.assertRedirects(response, self.gallery.get_absolute_url())
        self.gallery.refresh_from_db()
        self.assertEqual(self.gallery.cover_id, img2.id)

        response = self.client.post(
            reverse("photos:delete", kwargs={"photo_id": img2.id})
        )

        self.assertRedirects(response, self.gallery.get_absolute_url())
        self.gallery.refresh_from_db()

        self.assertIsNone(self.gallery.cover_id)

    def test_owner_cannot_set_negative_order(self):
        img = self.create_photo(caption="Старий", order=2)
        url = reverse("photos:update", kwargs={"photo_id": img.id})

        response = self.client.post(url, {"caption": "Новий", "order": -5})

        self.assertEqual(response.status_code, 302)

        img.refresh_from_db()
        self.assertEqual(img.order, 2)
        self.assertEqual(img.caption, "Старий")

        msgs = list(get_messages(response.wsgi_request))

        self.assertTrue(any(m.level == message_levels.ERROR for m in msgs))

    def test_second_upload_keeps_existing_primary_image(self):
        first_img = self.create_photo()
        self.gallery.cover = first_img
        self.gallery.save(update_fields=["cover"])

        url = reverse("photos:upload", kwargs={"gallery_id": self.gallery.id})

        response = self.client.post(url, {"images": [make_fake_image("new.jpg")]})

        self.assertRedirects(response, self.gallery.get_absolute_url())
        self.assertEqual(Photo.objects.filter(gallery=self.gallery).count(), 2)

        self.gallery.refresh_from_db()

        self.assertEqual(self.gallery.cover_id, first_img.id)


class FileUploadLimitTests(BasePhotoTestCase):
    def setUp(self):
        self.client.force_login(self.owner)

    @patch("photos.forms.MAX_FILE_SIZE_BYTES", 100)
    def test_rejects_file_exceeding_max_bytes(self):
        url = reverse("photos:upload", kwargs={"gallery_id": self.gallery.id})

        response = self.client.post(url, {"images": [make_fake_image()]})

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Photo.objects.count(), 0)

    @patch("photos.forms.MAX_FILES_PER_UPLOAD", 2)
    def test_rejects_more_files_than_allowed_per_upload(self):
        url = reverse("photos:upload", kwargs={"gallery_id": self.gallery.id})

        three_files = [
            make_fake_image("1.jpg"),
            make_fake_image("2.jpg"),
            make_fake_image("3.jpg"),
        ]
        response = self.client.post(url, {"images": three_files})

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Photo.objects.count(), 0)

    def test_upload_invalid_file_saves_nothing(self):
        bad_file = SimpleUploadedFile(
            "bad.txt", b"not an image", content_type="text/plain"
        )

        url = reverse("photos:upload", kwargs={"gallery_id": self.gallery.id})
        response = self.client.post(url, {"images": [bad_file]})

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Photo.objects.count(), 0)

        self.gallery.refresh_from_db()

        self.assertIsNone(self.gallery.cover_id)

        msgs = list(get_messages(response.wsgi_request))

        self.assertTrue(any(m.level == message_levels.ERROR for m in msgs))

    def test_update_ignores_gallery_mass_assignment(self):
        other_gallery = Gallery.objects.create(owner=self.owner, title="Інша галерея")
        img = self.create_photo()
        url = reverse("photos:update", kwargs={"photo_id": img.id})

        response = self.client.post(
            url, {"caption": "Новий", "order": 5, "gallery": other_gallery.id}
        )

        self.assertEqual(response.status_code, 302)

        img.refresh_from_db()

        self.assertEqual(img.order, 5)
        self.assertEqual(img.caption, "Новий")
        self.assertEqual(img.gallery_id, self.gallery.id)

    def test_rgba_png_generates_resized_rgb_thumbnail(self):
        img = make_fake_image(
            "alpha.png",
            size=(800, 800),
            color=(255, 0, 0, 128),
            fmt="PNG",
            content_type="image/png",
            mode="RGBA",
        )

        url = reverse("photos:upload", kwargs={"gallery_id": self.gallery.id})

        response = self.client.post(url, {"images": [img]})

        self.assertRedirects(response, self.gallery.get_absolute_url())

        photo = Photo.objects.get(gallery=self.gallery)

        with photo.thumbnail.open("rb") as f, Image.open(f) as thumb:
            self.assertEqual(thumb.mode, "RGB")
            self.assertEqual(thumb.format, "JPEG")
            self.assertLessEqual(thumb.width, 600)
            self.assertLessEqual(thumb.height, 600)

            r, g, b = thumb.getpixel((0, 0))

            self.assertTrue(110 <= g <= 145)
            self.assertTrue(110 <= b <= 145)
            self.assertGreaterEqual(r, 240)
