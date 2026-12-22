from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CmdLabSecurityTests(TestCase):
    def test_rejects_shell_metacharacters_before_executing_command(self):
        user = get_user_model().objects.create_user(username="cmd-test-user", password="test-password")
        self.client.force_login(user)

        with patch("introduction.views.subprocess.Popen") as mock_popen:
            response = self.client.post("/cmd_lab", {"domain": "example.com;whoami", "os": "win"})

        self.assertEqual(response.status_code, 400)
        mock_popen.assert_not_called()
