import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CmdLabTests(TestCase):
    def setUp(self):
        get_user_model().objects.create_user(username="cmd-test", password="test-password")
        self.client.login(username="cmd-test", password="test-password")

    @patch("introduction.views.subprocess.Popen")
    def test_rejects_domain_with_shell_metacharacters(self, popen):
        self.client.post("/cmd_lab", {"domain": "example.com;whoami", "os": "win"})

        popen.assert_not_called()

    @patch("introduction.views.subprocess.Popen")
    def test_valid_domain_uses_argument_list_without_shell(self, popen):
        popen.return_value.communicate.return_value = (b"lookup output", b"")

        self.client.post("/cmd_lab", {"domain": "example.com", "os": "win"})

        popen.assert_called_once_with(
            ["nslookup", "example.com"],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
