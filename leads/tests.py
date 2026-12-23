from django.test import TestCase
from django.urls import reverse

from .models import Event, Lead, Workspace


class LeadCaptureTests(TestCase):
    def setUp(self):
        event = Event.objects.create(name="Fictional Expo", slug="fictional-expo")
        self.workspace = Workspace.objects.create(event=event, name="Demo Booth")

    def test_inquiry_requires_name_and_email(self):
        response = self.client.post(reverse("inquiry", kwargs={"slug": "fictional-expo"}), {"name": "", "email": ""})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Lead.objects.count(), 0)

    def test_valid_inquiry_is_reviewable(self):
        response = self.client.post(reverse("inquiry", kwargs={"slug": "fictional-expo"}), {"name": "Ada Example", "email": "ada@example.test"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Lead.objects.get().workspace, self.workspace)

    def test_inquiry_rejects_malformed_email(self):
        response = self.client.post(reverse("inquiry", kwargs={"slug": "fictional-expo"}), {"name": "Ada Example", "email": "not-an-email"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Lead.objects.count(), 0)
        self.assertContains(response, "Enter a valid email address.")
        self.assertContains(response, "not-an-email")

    def test_security_configuration_is_hardened_by_default(self):
        from django.conf import settings
        self.assertFalse(settings.DEBUG)
        self.assertTrue(settings.SESSION_COOKIE_SECURE)
        self.assertTrue(settings.CSRF_COOKIE_SECURE)
        self.assertIn("django.middleware.clickjacking.XFrameOptionsMiddleware", settings.MIDDLEWARE)
        self.assertNotIn("*", settings.ALLOWED_HOSTS)

    def test_qr_endpoints_return_images(self):
        self.workspace.stable_url = "https://booth.example.test/inquiry"
        self.workspace.save()
        png = self.client.get("/e/fictional-expo/qr.png")
        svg = self.client.get("/e/fictional-expo/qr.svg")
        self.assertEqual(png["Content-Type"], "image/png")
        self.assertEqual(svg["Content-Type"], "image/svg+xml")
        # PNG IHDR stores width and height as big-endian 32-bit integers.
        import struct
        self.assertEqual(png.content[:8], b"\x89PNG\r\n\x1a\n")
        width, height = struct.unpack(">II", png.content[16:24])
        self.assertGreaterEqual(width, 1000)
        self.assertGreaterEqual(height, 1000)

    def test_qr_requires_stable_url(self):
        response = self.client.get("/e/fictional-expo/qr.png")
        self.assertEqual(response.status_code, 400)
        self.assertIn("stable URL", response.content.decode())
