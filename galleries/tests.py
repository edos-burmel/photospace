from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Gallery

User = get_user_model()


class GalleryPermissionTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = User.objects.create_user(
            username="photographer", password="adminpass"
        )
        cls.other_user = User.objects.create_user(username="Jack", password="jackpass")
        cls.gallery = Gallery.objects.create(
            owner=cls.owner,
            title="Test Gallery",
        )

    def setUp(self):
        self.client.force_login(self.other_user)

    def test_other_user_cannot_see_gallery_list(self):
        url = reverse("galleries:list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, self.gallery.title)
        self.assertNotIn(self.gallery, response.context["galleries"])

    def test_anonymous_user_redirected_to_login(self):
        self.client.logout()
        url = reverse("galleries:list")
        response = self.client.get(url)
        self.assertRedirects(response, expected_url=f"{reverse('login')}?next={url}")

    def test_other_user_cannot_view_gallery(self):
        response = self.client.get(self.gallery.get_absolute_url())
        self.assertEqual(response.status_code, 404)

    def test_other_user_cannot_update_gallery(self):
        url = reverse("galleries:update", kwargs={"pk": self.gallery.pk})
        response = self.client.post(url, {"title": "Updated Title"})
        self.assertEqual(response.status_code, 404)
        self.gallery.refresh_from_db()
        self.assertEqual(self.gallery.title, "Test Gallery")

    def test_other_user_cannot_delete_gallery(self):
        url = reverse("galleries:delete", kwargs={"pk": self.gallery.pk})
        response = self.client.post(url)
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Gallery.objects.filter(pk=self.gallery.pk).exists())


class GalleryCRUDTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = User.objects.create_user(
            username="photographer", password="adminpass"
        )
        cls.gallery = Gallery.objects.create(
            owner=cls.owner,
            title="Test Gallery",
        )

    def setUp(self):
        self.client.force_login(self.owner)

    def test_owner_can_create_gallery(self):
        url = reverse("galleries:create")
        response = self.client.post(url, {"title": "New Gallery"})
        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            Gallery.objects.filter(owner=self.owner, title="New Gallery").exists()
        )

    def test_owner_can_update_gallery(self):
        url = reverse("galleries:update", kwargs={"pk": self.gallery.pk})
        response = self.client.post(url, {"title": "Updated Title"})
        self.assertEqual(response.status_code, 302)
        self.gallery.refresh_from_db()
        self.assertEqual(self.gallery.title, "Updated Title")

    def test_get_request_does_not_delete_gallery(self):
        url = reverse("galleries:delete", kwargs={"pk": self.gallery.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Gallery.objects.filter(pk=self.gallery.pk).exists())

    def test_owner_can_delete_gallery(self):
        url = reverse("galleries:delete", kwargs={"pk": self.gallery.pk})
        response = self.client.post(url)
        self.assertRedirects(response, reverse("galleries:list"))
        self.assertFalse(Gallery.objects.filter(pk=self.gallery.pk).exists())
