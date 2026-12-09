from django.test import TestCase
from django.contrib.auth import get_user_model
from unittest.mock import patch


class CmdLab3CommandInjectionTest(TestCase):
    def test_rejects_domain_with_shell_syntax(self):
        user = get_user_model().objects.create_user(username="testuser", password="testpass")
        self.client.force_login(user)

        with patch("introduction.other_views.subprocess.Popen") as popen:
            response = self.client.post("/cmd_lab3", {
                "domain": "example.com; touch /tmp/injected",
                "os": "linux",
            })

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()
