import subprocess
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase


class CommandInjectionTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="cmd-test", password="password")
        self.client.force_login(self.user)

    @patch("introduction.views.subprocess.Popen")
    def test_cmd_lab_rejects_shell_injection_payload(self, popen):
        response = self.client.post("/cmd_lab", {
            "domain": "example.com; touch /tmp/injected",
            "os": "linux",
        })

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()

    @patch("introduction.views.subprocess.Popen")
    def test_cmd_lab_runs_valid_hostname_without_shell(self, popen):
        process = popen.return_value
        process.communicate.return_value = (b"lookup output", b"")

        response = self.client.post("/cmd_lab", {
            "domain": "https://www.example.com",
            "os": "win",
        })

        self.assertEqual(response.status_code, 200)
        popen.assert_called_once_with(
            ["nslookup", "example.com"],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        self.assertContains(response, "lookup output")
