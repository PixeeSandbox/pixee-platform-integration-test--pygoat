from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from unittest.mock import patch


class CommandInjectionTests(TestCase):
    def test_rejects_domain_with_shell_metacharacters(self):
        user = get_user_model().objects.create_user(username="testuser", password="password")
        self.client.force_login(user)

        with patch("introduction.views.subprocess.Popen") as popen:
            response = self.client.post(
                reverse("Command Injection Lab"),
                {"domain": "example.com;whoami", "os": "win"},
            )

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()
