import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CmdLab3Tests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username="cmd-test", password="test-password")
        self.client.force_login(user)

    @patch("introduction.other_views.subprocess.Popen")
    def test_valid_hostname_uses_fixed_executable_and_argument(self, popen):
        process = popen.return_value
        process.communicate.return_value = (b"", b"")

        response = self.client.post("/cmd_lab3", {"domain": "example.com", "os": "win"})

        self.assertEqual(response.status_code, 200)
        popen.assert_called_once_with(
            ["nslookup", "example.com"],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

    @patch("introduction.other_views.subprocess.Popen")
    def test_invalid_hostname_is_rejected_without_running_command(self, popen):
        for domain in ("example.com; whoami", "-example.com", "a" * 254, ""):
            with self.subTest(domain=domain):
                response = self.client.post("/cmd_lab3", {"domain": domain, "os": "win"})
                self.assertEqual(response.status_code, 400)

        response = self.client.post("/cmd_lab3", {"os": "win"})
        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()
