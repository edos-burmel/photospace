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
