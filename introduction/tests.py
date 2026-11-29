import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CmdLabTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="cmd-test", password="test-password")
        self.client.login(username="cmd-test", password="test-password")

    @patch("introduction.views.subprocess.Popen")
    def test_cmd_lab_rejects_shell_syntax(self, popen):
        response = self.client.post("/cmd_lab", {"domain": "example.com;whoami", "os": "win"})

        self.assertContains(response, "Invalid domain")
        popen.assert_not_called()

    @patch("introduction.views.subprocess.Popen")
    def test_cmd_lab_uses_shell_free_argument_list(self, popen):
        popen.return_value.communicate.return_value = (b"lookup result", b"")

        response = self.client.post("/cmd_lab", {"domain": "www.example.com", "os": "win"})

        self.assertContains(response, "lookup result")
        popen.assert_called_once_with(
            ["nslookup", "www.example.com"],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
