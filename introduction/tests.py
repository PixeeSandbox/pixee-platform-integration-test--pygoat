from django.test import TestCase
from django.contrib.auth import get_user_model
from unittest.mock import patch
import subprocess


class CommandInjectionTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="cmd-test", password="password")
        self.client.force_login(self.user)

    @patch("introduction.views.subprocess.Popen")
    def test_rejects_malicious_hostname_without_starting_process(self, mock_popen):
        response = self.client.post("/cmd_lab", {"domain": "example.com; touch /tmp/injected", "os": "win"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["output"], "Invalid or missing hostname")
        mock_popen.assert_not_called()

    @patch("introduction.views.subprocess.Popen")
    def test_valid_hostname_uses_fixed_executable_and_separate_argument(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b"lookup output", b"")

        response = self.client.post("/cmd_lab", {"domain": "example.com", "os": "win"})

        self.assertEqual(response.status_code, 200)
        mock_popen.assert_called_once_with(
            ["nslookup", "example.com"],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
