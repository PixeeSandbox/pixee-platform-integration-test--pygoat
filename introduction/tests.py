import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CommandLabTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username="command-lab-user", password="test-password")
        self.client.force_login(user)

    @patch("introduction.other_views.subprocess.Popen")
    def test_rejects_shell_metacharacters(self, mock_popen):
        response = self.client.post("/cmd_lab3", {"domain": "example.com; touch /tmp/pwned", "os": "linux"})

        self.assertContains(response, "Invalid domain")
        mock_popen.assert_not_called()

    @patch("introduction.other_views.subprocess.Popen")
    def test_valid_domain_runs_command_without_shell(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b"Name: example.com\n", b"")

        response = self.client.post("/cmd_lab3", {"domain": "example.com", "os": "win"})

        self.assertContains(response, "Name: example.com")
        args, kwargs = mock_popen.call_args
        self.assertEqual(args, (["nslookup", "example.com"],))
        self.assertFalse(kwargs["shell"])
        self.assertEqual(kwargs["stdout"], subprocess.PIPE)
        self.assertEqual(kwargs["stderr"], subprocess.PIPE)
