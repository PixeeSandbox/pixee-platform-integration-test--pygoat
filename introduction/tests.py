from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class CmdLabTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="cmdlab", password="test-password")
        self.client.force_login(self.user)

    @patch("introduction.views.subprocess.Popen")
    def test_valid_domain_uses_argument_list(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b"lookup result", b"lookup warning")

        response = self.client.post(reverse("Command Injection Lab"), {
            "domain": "https://www.example.com",
            "os": "win",
        })

        self.assertEqual(response.status_code, 200)
        mock_popen.assert_called_once()
        args, kwargs = mock_popen.call_args
        self.assertEqual(args[0], ["nslookup", "example.com"])
        self.assertFalse(kwargs["shell"])
        self.assertIn(b"lookup result", response.content)
        self.assertIn(b"lookup warning", response.content)

    @patch("introduction.views.subprocess.Popen")
    def test_malicious_domain_is_rejected_without_running_command(self, mock_popen):
        response = self.client.post(reverse("Command Injection Lab"), {
            "domain": "example.com; touch /tmp/owned",
            "os": "linux",
        })

        self.assertEqual(response.status_code, 400)
        mock_popen.assert_not_called()
