import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CmdLab3Tests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username="testuser", password="testpass")
        self.client.force_login(user)

    @patch("introduction.other_views.subprocess.run")
    def test_cmd_lab3_valid_domain_runs_lookup_and_renders_output(self, mock_run):
        mock_run.return_value.stdout = b"Name: example.com"
        mock_run.return_value.stderr = b""

        response = self.client.post("/cmd_lab3", {
            "domain": "https://www.example.com",
            "os": "win",
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Name: example.com")
        mock_run.assert_called_once_with(
            ["nslookup", "example.com"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

    @patch("introduction.other_views.subprocess.run")
    def test_cmd_lab3_rejects_shell_syntax_in_domain(self, mock_run):
        response = self.client.post("/cmd_lab3", {
            "domain": "example.com; whoami",
            "os": "linux",
        })

        self.assertEqual(response.status_code, 400)
        mock_run.assert_not_called()
