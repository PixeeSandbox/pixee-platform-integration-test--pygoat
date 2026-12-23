import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CmdLabTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="cmd-test", password="test-password")
        self.client.force_login(self.user)

    @patch("introduction.views.subprocess.Popen")
    def test_rejects_domain_with_shell_metacharacters(self, mock_popen):
        response = self.client.post("/cmd_lab", {"domain": "example.com; whoami", "os": "linux"})

        mock_popen.assert_not_called()
        self.assertTemplateUsed(response, "Lab/CMD/cmd_lab.html")
        self.assertContains(response, "Invalid domain")

    @patch("introduction.views.subprocess.Popen")
    def test_runs_dns_lookup_with_safe_arguments_and_decodes_output(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b"DNS output", b"DNS error")

        response = self.client.post("/cmd_lab", {"domain": "example.com", "os": "linux"})

        mock_popen.assert_called_once_with(
            ["dig", "example.com"],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        self.assertContains(response, "DNS outputDNS error")
