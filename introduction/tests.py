from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class CmdLabTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="cmd-test", password="test-password")
        self.client.force_login(self.user)

    @patch("introduction.views.subprocess.Popen")
    def test_valid_hostname_is_passed_as_command_arguments(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b"lookup result", b"")

        self.client.post(reverse("Command Injection Lab"), {"domain": "example.com", "os": "win"})

        mock_popen.assert_called_once()
        args, kwargs = mock_popen.call_args
        self.assertEqual(args[0], ["nslookup", "example.com"])
        self.assertIs(kwargs["shell"], False)

    @patch("introduction.views.subprocess.Popen")
    def test_shell_injection_hostname_is_rejected(self, mock_popen):
        response = self.client.post(
            reverse("Command Injection Lab"),
            {"domain": "example.com; whoami", "os": "win"},
        )

        self.assertEqual(response.status_code, 400)
        mock_popen.assert_not_called()
