from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CmdLabTests(TestCase):
    def test_cmd_lab_rejects_shell_metacharacters(self):
        user = get_user_model().objects.create_user(username="cmd-lab-user", password="test-password")
        self.client.force_login(user)
        marker = "cmd-injection-marker"

        with patch("introduction.views.subprocess.Popen") as popen:
            response = self.client.post(
                "/cmd_lab",
                {"domain": f"example.com; echo {marker}", "os": "linux"},
            )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Invalid domain name")
        self.assertNotContains(response, marker)
        popen.assert_not_called()
