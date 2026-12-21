from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CmdLabSecurityTests(TestCase):
    def test_cmd_lab_rejects_command_injection_domain(self):
        user = get_user_model().objects.create_user(username="cmd_lab_test", password="test-password")
        self.client.force_login(user)

        with patch("introduction.views.subprocess.Popen") as popen:
            response = self.client.post("/cmd_lab", {"domain": "example.com; touch /tmp/injected", "os": "linux"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Invalid domain")
        popen.assert_not_called()
