import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CommandInjectionLabTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="cmd-test", password="password")
        self.client.force_login(self.user)

    @patch("introduction.other_views.subprocess.Popen")
    def test_rejects_shell_injection_payload(self, popen):
        response = self.client.post("/cmd_lab3", {"domain": "example.com; id", "os": "linux"})

        self.assertContains(response, "Invalid domain")
        popen.assert_not_called()

    @patch("introduction.other_views.subprocess.Popen")
    def test_valid_domain_uses_argument_list_without_shell(self, popen):
        popen.return_value.communicate.return_value = (b"DNS answer", b"")

        response = self.client.post("/cmd_lab3", {"domain": "https://www.example.com", "os": "linux"})

        self.assertContains(response, "DNS answer")
        popen.assert_called_once_with(
            ["dig", "example.com"],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
