import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class CommandInjectionLabTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="testuser", password="testpass")
        self.client.force_login(self.user)
        self.url = reverse("Command Injection Lab")

    @patch("introduction.views.subprocess.Popen")
    def test_rejects_command_injection_domain(self, mock_popen):
        response = self.client.post(self.url, {"domain": "example.com;whoami", "os": "win"})

        self.assertContains(response, "Invalid domain")
        mock_popen.assert_not_called()

    @patch("introduction.views.subprocess.Popen")
    def test_executes_valid_domain_without_shell(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b"DNS output", b"")

        self.client.post(self.url, {"domain": "www.example.com", "os": "win"})

        mock_popen.assert_called_once_with(
            ["nslookup", "www.example.com"],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
