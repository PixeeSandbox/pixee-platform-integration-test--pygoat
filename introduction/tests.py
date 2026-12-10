import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class CommandInjectionTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="cmd-test", password="test-password")
        self.client.force_login(self.user)

    @patch("introduction.views.subprocess.Popen")
    def test_valid_domain_is_passed_as_argument_without_shell(self, mock_popen):
        process = mock_popen.return_value
        process.communicate.return_value = (b"DNS output", b"")

        self.client.post(reverse("Command Injection Lab"), {"domain": "example.com", "os": "win"})

        mock_popen.assert_called_once_with(
            ["nslookup", "example.com"],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

    @patch("introduction.views.subprocess.Popen")
    def test_shell_metacharacters_are_rejected(self, mock_popen):
        response = self.client.post(
            reverse("Command Injection Lab"),
            {"domain": "example.com; touch /tmp/injected", "os": "win"},
        )

        self.assertEqual(response.status_code, 400)
        mock_popen.assert_not_called()
