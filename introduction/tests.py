from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase


class CmdLabTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="cmdtest", password="testpassword")
        self.client.force_login(self.user)

    @patch("introduction.views.subprocess.Popen")
    def test_malicious_domain_does_not_start_dns_process(self, popen):
        response = self.client.post(
            "/cmd_lab",
            {"domain": "example.com;whoami", "os": "win"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Invalid domain")
        popen.assert_not_called()

    @patch("introduction.views.subprocess.Popen")
    def test_valid_domain_uses_argument_list_without_shell(self, popen):
        popen.return_value.communicate.return_value = (b"DNS output", b"")

        response = self.client.post(
            "/cmd_lab",
            {"domain": "https://www.example.com", "os": "win"},
        )

        self.assertEqual(response.status_code, 200)
        popen.assert_called_once()
        self.assertEqual(popen.call_args.args[0], ["nslookup", "example.com"])
        self.assertFalse(popen.call_args.kwargs["shell"])
