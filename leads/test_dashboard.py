from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from .models import Event, Lead

PW = "correct-horse-battery-9"


class DashboardTests(TestCase):
    def setup_owner(self):
        return self.client.post("/setup/", {"email": "Owner@Example.test", "password1": PW, "password2": PW})

    def add_event(self, name="Tampa Show"):
        return self.client.post("/", {"name": name, "booth": "Demo Booth"})

    def test_first_visit_goes_to_setup_then_signs_in(self):
        self.assertRedirects(self.client.get("/"), "/setup/")
        self.assertRedirects(self.setup_owner(), "/")
        owner = get_user_model().objects.get()
        self.assertTrue(owner.is_superuser)
        self.assertEqual(owner.username, "owner@example.test")

    def test_setup_closes_after_the_first_account(self):
        self.setup_owner(); self.client.logout()
        self.assertRedirects(self.client.get("/setup/"), "/login/")
        self.client.post("/setup/", {"email": "other@example.test", "password1": PW, "password2": PW})
        self.assertEqual(get_user_model().objects.count(), 1)
        self.assertRedirects(self.client.get("/"), "/login/")

    def test_weak_password_is_refused(self):
        self.assertContains(self.client.post("/setup/", {"email": "a@example.test", "password1": "short", "password2": "short"}), "too short")
        self.assertFalse(get_user_model().objects.exists())

    def test_sign_in(self):
        self.setup_owner(); self.client.logout()
        self.assertRedirects(self.client.post("/login/", {"username": "owner@example.test", "password": PW}), "/")

    @override_settings(PUBLIC_HOST="booth.example.test")
    def test_event_to_lead_to_csv(self):
        self.setup_owner(); self.assertRedirects(self.add_event(), "/events/tampa-show/")
        self.add_event()
        self.assertTrue(Event.objects.filter(slug="tampa-show-2").exists())
        self.assertContains(self.client.get("/events/tampa-show/"), "https://booth.example.test/e/tampa-show/")
        self.assertEqual(self.client.get("/e/tampa-show/qr.svg").status_code, 200)
        self.assertContains(self.client.post("/e/tampa-show/", {"name": "=1+1", "email": "v@example.test", "message": "<b>hi</b>"}), "we have your details")
        page = self.client.get("/events/tampa-show/")
        self.assertContains(page, "&lt;b&gt;hi&lt;/b&gt;")
        self.assertIn("'=1+1", self.client.get("/events/tampa-show/leads.csv").content.decode())
        lead = Lead.objects.get()
        self.client.post(f"/leads/{lead.pk}/reviewed/"); lead.refresh_from_db(); self.assertTrue(lead.reviewed)
        self.client.post("/events/tampa-show/")
        self.assertEqual(self.client.get("/e/tampa-show/").status_code, 404)

    def test_leads_need_sign_in(self):
        self.setup_owner(); self.add_event(); self.client.post("/e/tampa-show/", {"name": "V", "email": "v@example.test"}); self.client.logout()
        for path in ("/events/tampa-show/", "/events/tampa-show/leads.csv"):
            self.assertEqual(self.client.get(path).status_code, 302)
        self.client.post(f"/leads/{Lead.objects.get().pk}/reviewed/")
        self.assertFalse(Lead.objects.get().reviewed)

    def test_bots_that_fill_the_hidden_field_are_dropped(self):
        self.setup_owner(); self.add_event()
        self.client.post("/e/tampa-show/", {"name": "Bot", "email": "b@example.test", "website": "x"})
        self.assertFalse(Lead.objects.exists())

    @override_settings(DATABASE_MISSING=True)
    def test_without_a_database_it_says_so(self):
        self.assertContains(self.client.get("/"), "Connect a database", status_code=503)
