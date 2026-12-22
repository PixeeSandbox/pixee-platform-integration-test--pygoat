import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CommandInjectionLabTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="testuser", password="testpassword")
        self.client.force_login(self.user)

    @patch("introduction.other_views.subprocess.Popen")
    def test_valid_hostname_is_passed_as_argument(self, mock_popen):
        process = mock_popen.return_value
        process.communicate.return_value = (b"DNS output", b"")

        response = self.client.post("/cmd_lab3", {"domain": "example.com", "os": "win"})

        mock_popen.assert_called_once_with(
            ["nslookup", "example.com"],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        self.assertEqual(response.context["output"], "DNS output")

    @patch("introduction.other_views.subprocess.Popen")
    def test_injection_shaped_hostname_is_rejected(self, mock_popen):
        response = self.client.post(
            "/cmd_lab3", {"domain": "example.com && whoami", "os": "win"}
        )

        mock_popen.assert_not_called()
        self.assertEqual(response.context["output"], "Invalid domain")
