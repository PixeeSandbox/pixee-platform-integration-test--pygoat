import subprocess
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase


class CmdLabTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="cmd_lab_user", password="password")
        self.client.force_login(self.user)

    @patch("introduction.views.subprocess.Popen")
    def test_cmd_lab_rejects_invalid_domain(self, mock_popen):
        response = self.client.post("/cmd_lab", {"domain": "example.com; whoami", "os": "linux"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Invalid domain name")
        mock_popen.assert_not_called()

    @patch("introduction.views.subprocess.Popen")
    def test_cmd_lab_passes_valid_hostname_as_argv(self, mock_popen):
        mock_process = mock_popen.return_value
        mock_process.communicate.return_value = (b"DNS result", b"")

        response = self.client.post("/cmd_lab", {"domain": "www.example.com", "os": "win"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "DNS result")
        mock_popen.assert_called_once_with(
            ["nslookup", "www.example.com"],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
