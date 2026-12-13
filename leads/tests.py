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

    def test_qr_endpoints_return_images(self):
        png = self.client.get("/e/fictional-expo/qr.png")
        svg = self.client.get("/e/fictional-expo/qr.svg")
        self.assertEqual(png["Content-Type"], "image/png")
        self.assertEqual(svg["Content-Type"], "image/svg+xml")
