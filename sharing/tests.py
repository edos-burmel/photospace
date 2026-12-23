import uuid

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from galleries.models import Gallery

User = get_user_model()


class PublicGalleryAccessTest(TestCase):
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
            is_public=True,
        )
        cls.gallery_2 = Gallery.objects.create(
            owner=cls.owner,
            title="Море",
            is_public=False,
        )

    def test_anonymous_user_can_view_public_gallery(self):
        url = reverse(
            "sharing:public_detail", kwargs={"public_token": self.gallery.public_token}
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Весільна фотосессія")
        self.assertContains(response, "noindex, nofollow")
        self.assertFalse(response.context["is_owner_preview"])

    def test_other_user_cannot_view_draft_gallery(self):
        self.client.force_login(self.other_user)
        url = reverse(
            "sharing:public_detail",
            kwargs={"public_token": self.gallery_2.public_token},
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, 404)

    def test_anonymous_user_cannot_view_is_draft_gallery(self):
        url = reverse(
            "sharing:public_detail",
            kwargs={"public_token": self.gallery_2.public_token},
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, 404)

    def test_owner_can_preview_draft_gallery(self):
        self.client.force_login(self.owner)
        url = reverse(
            "sharing:public_detail",
            kwargs={"public_token": self.gallery_2.public_token},
        )
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["is_owner_preview"])
        self.assertContains(response, "Море")

    def test_anonymous_user_random_uuid(self):

        url = reverse(
            "sharing:public_detail",
            kwargs={"public_token": uuid.uuid4()},
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, 404)

    def test_other_user_can_view_public_gallery(self):
        self.client.force_login(self.other_user)
        url = reverse(
            "sharing:public_detail",
            kwargs={"public_token": self.gallery.public_token},
        )
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context["is_owner_preview"])


class SharingOwnerActionsTest(TestCase):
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
        cls.gallery_preview = Gallery.objects.create(owner=cls.owner, is_public=False)

    def test_owner_toggle_public(self):
        self.client.force_login(self.owner)
        url = reverse(
            "sharing:toggle_public",
            kwargs={"gallery_id": self.gallery_preview.pk},
        )
        response = self.client.post(url)

        self.assertRedirects(
            response, f"{self.gallery_preview.get_absolute_url()}#sharing"
        )
        self.gallery_preview.refresh_from_db()
        self.assertTrue(self.gallery_preview.is_public)

    def test_regenerate_token(self):
        self.client.force_login(self.owner)
        old_token = self.gallery_preview.public_token
        url = reverse(
            "sharing:regenerate_token", kwargs={"gallery_id": self.gallery_preview.pk}
        )
        response = self.client.post(url)

        self.assertRedirects(
            response, f"{self.gallery_preview.get_absolute_url()}#sharing"
        )

        self.gallery_preview.refresh_from_db()
        self.assertNotEqual(self.gallery_preview.public_token, old_token)

    def _owner_action_urls(self):
        return [
            reverse(
                "sharing:toggle_public",
                kwargs={"gallery_id": self.gallery_preview.pk},
            ),
            reverse(
                "sharing:regenerate_token",
                kwargs={"gallery_id": self.gallery_preview.pk},
            ),
        ]

    def test_other_user_cannot_change_sharing(self):
        self.client.force_login(self.other_user)
        old_token = self.gallery_preview.public_token

        for url in self._owner_action_urls():
            with self.subTest(url=url):
                response = self.client.post(url)
                self.assertEqual(response.status_code, 404)
                self.gallery_preview.refresh_from_db()
                self.assertFalse(self.gallery_preview.is_public)
                self.assertEqual(self.gallery_preview.public_token, old_token)

    def test_anonymous_post_redirects_to_login(self):
        for url in self._owner_action_urls():
            with self.subTest(url=url):
                response = self.client.post(url)
                expected_url = f"{reverse('login')}?next={url}"
                self.assertRedirects(response, expected_url)

    def test_authenticated_get_returns_405(self):
        self.client.force_login(self.owner)
        for url in self._owner_action_urls():
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 405)

    def test_toggle_public_false_hides_gallery_from_guest(self):
        self.client.force_login(self.owner)
        self.gallery_preview.is_public = True
        self.gallery_preview.save(update_fields=["is_public"])
        toggle_url = reverse(
            "sharing:toggle_public",
            kwargs={"gallery_id": self.gallery_preview.pk},
        )
        public_url = reverse(
            "sharing:public_detail",
            kwargs={"public_token": self.gallery_preview.public_token},
        )
        self.client.post(toggle_url)
        self.gallery_preview.refresh_from_db()
        self.assertFalse(self.gallery_preview.is_public)

        self.client.logout()

        guest_responce = self.client.get(public_url)
        self.assertEqual(guest_responce.status_code, 404)

    def test_regenerate_token_invalidates_old_url(self):
        self.client.force_login(self.owner)
        self.gallery_preview.is_public = True
        self.gallery_preview.save(update_fields=["is_public"])
        old_token = self.gallery_preview.public_token

        url = reverse(
            "sharing:regenerate_token", kwargs={"gallery_id": self.gallery_preview.pk}
        )
        self.client.post(url)
        self.gallery_preview.refresh_from_db()
        self.assertNotEqual(self.gallery_preview.public_token, old_token)

        self.client.logout()

        public_url = reverse(
            "sharing:public_detail",
            kwargs={"public_token": old_token},
        )
        new_public_url = reverse(
            "sharing:public_detail",
            kwargs={"public_token": self.gallery_preview.public_token},
        )
        response_old = self.client.get(public_url)
        response_new = self.client.get(new_public_url)

        self.assertEqual(response_old.status_code, 404)

        self.assertEqual(response_new.status_code, 200)
