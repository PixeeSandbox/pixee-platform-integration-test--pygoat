from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CmdLab3SecurityTest(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username="cmd-test", password="test-password")
        self.client.force_login(user)

    @patch("introduction.other_views.subprocess.Popen")
    def test_rejects_shell_metacharacters_in_domain(self, mock_popen):
        response = self.client.post("/cmd_lab3", {"domain": "example.com; whoami", "os": "linux"})

        self.assertEqual(response.status_code, 400)
        mock_popen.assert_not_called()
