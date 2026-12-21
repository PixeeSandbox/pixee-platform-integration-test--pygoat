from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="cmd-test", password="test-password")
        self.client.force_login(self.user)

    @patch("introduction.other_views.subprocess.Popen")
    def test_rejects_domain_with_shell_metacharacters(self, mock_popen):
        response = self.client.post(
            reverse("Command Injection Lab 3"),
            {"domain": "example.com; whoami", "os": "win"},
        )

        mock_popen.assert_not_called()
        self.assertContains(response, "Invalid domain")

    @patch("introduction.other_views.subprocess.Popen")
    def test_passes_valid_hostname_as_argument(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b"", b"")

        self.client.post(
            reverse("Command Injection Lab 3"),
            {"domain": "example.com", "os": "win"},
        )

        self.assertEqual(mock_popen.call_args.args[0], ["nslookup", "example.com"])
        self.assertFalse(mock_popen.call_args.kwargs["shell"])
