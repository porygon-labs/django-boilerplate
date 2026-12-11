from django.test import TestCase, override_settings
from django.urls import reverse


class DesignSystemPageTests(TestCase):
    @override_settings(DEBUG=True)
    def test_reference_page_renders_in_debug(self):
        response = self.client.get(reverse("design_system"), secure=True)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "core/css/tokens.css")
        self.assertContains(response, "Configuration in effect")

    @override_settings(DEBUG=False)
    def test_reference_page_is_hidden_in_production(self):
        response = self.client.get(reverse("design_system"), secure=True)

        self.assertEqual(response.status_code, 404)

    @override_settings(DEBUG=True)
    def test_server_errors_are_announced_with_the_field(self):
        response = self.client.post(
            reverse("design_system"),
            {"email": "someone@example.com", "project": "shop"},
            secure=True,
        )

        self.assertContains(response, "Use a real address")
        self.assertContains(response, 'aria-invalid="true"')
        self.assertContains(response, 'aria-describedby="id_email-hint id_email-errors"')


class AccountPagesTests(TestCase):
    def test_expired_password_link_explains_next_step(self):
        response = self.client.get(
            reverse("password_reset_confirm", args=["bad", "token"]), secure=True
        )

        self.assertContains(response, "This link no longer works")
        self.assertContains(response, reverse("admin:login"))

    def test_password_saved_page_uses_design_system(self):
        response = self.client.get(reverse("password_reset_complete"), secure=True)

        self.assertContains(response, "core/css/app.css")
        self.assertContains(response, "Your password is saved.")
