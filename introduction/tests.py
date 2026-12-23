from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CmdLabSecurityTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username="cmd-test", password="test-password")
        self.client.force_login(user)

    @patch("introduction.views.subprocess.Popen")
    def test_domain_with_shell_metacharacters_is_rejected(self, popen):
        response = self.client.post(
            "/cmd_lab",
            {"domain": "example.com; touch /tmp/pwned", "os": "win"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Invalid domain")
        popen.assert_not_called()
