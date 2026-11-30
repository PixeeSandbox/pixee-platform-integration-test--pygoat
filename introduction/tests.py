from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase
import subprocess


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="password")
        self.client.force_login(self.user)

    @patch("introduction.other_views.subprocess.Popen")
    def test_valid_domain_is_passed_as_command_argument(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b"answer", b"")

        self.client.post("/cmd_lab3", {"domain": "example.com", "os": "linux"})

        mock_popen.assert_called_once_with(
            ["dig", "example.com"],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

    @patch("introduction.other_views.subprocess.Popen")
    def test_domain_with_shell_metacharacter_is_rejected(self, mock_popen):
        response = self.client.post(
            "/cmd_lab3", {"domain": "example.com;id", "os": "linux"}
        )

        self.assertEqual(response.status_code, 400)
        mock_popen.assert_not_called()
