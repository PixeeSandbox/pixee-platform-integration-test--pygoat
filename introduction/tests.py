from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from unittest.mock import patch


class CommandInjectionLabTests(TestCase):
    def test_cmd_lab3_rejects_command_injection_domain(self):
        user = User.objects.create_user(username="testuser", password="testpassword")
        self.client.force_login(user)

        with patch("introduction.other_views.subprocess.Popen") as popen:
            response = self.client.post(
                reverse("Command Injection Lab 3"),
                {"domain": "example.com;whoami", "os": "linux"},
            )

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()
