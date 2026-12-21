import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class CommandInjectionLabTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username="testuser", password="testpassword")
        self.client.force_login(user)
        self.url = reverse("Command Injection Lab")

    @patch("introduction.views.subprocess.Popen")
    def test_valid_domain_uses_argument_list_and_returns_output(self, mock_popen):
        process = mock_popen.return_value
        process.communicate.return_value = (b"lookup result", b"lookup warning")

        response = self.client.post(self.url, {"domain": "https://www.example.com", "os": "win"})

        mock_popen.assert_called_once_with(
            ["nslookup", "example.com"],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        self.assertContains(response, "lookup resultlookup warning")

    @patch("introduction.views.subprocess.Popen")
    def test_shell_metacharacters_are_rejected(self, mock_popen):
        response = self.client.post(self.url, {"domain": "example.com; whoami", "os": "linux"})

        mock_popen.assert_not_called()
        self.assertContains(response, "Invalid domain")
