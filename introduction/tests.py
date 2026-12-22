from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="cmd-test", password="test-password")
        self.client.force_login(self.user)

    @patch("introduction.other_views.subprocess.Popen")
    def test_rejects_injection_shaped_domain_without_starting_process(self, popen):
        response = self.client.post("/cmd_lab3", {"domain": "example.com; whoami", "os": "win"})

        self.assertEqual(response.status_code, 200)
        popen.assert_not_called()

    @patch("introduction.other_views.subprocess.Popen")
    def test_valid_windows_domain_uses_argument_list_without_shell(self, popen):
        popen.return_value.communicate.return_value = (b"lookup result", b"")

        self.client.post("/cmd_lab3", {"domain": "example.com", "os": "win"})

        args, kwargs = popen.call_args
        self.assertEqual(args[0], ["nslookup", "example.com"])
        self.assertFalse(kwargs["shell"])

    @patch("introduction.other_views.subprocess.Popen")
    def test_valid_domain_uses_dig_by_default(self, popen):
        popen.return_value.communicate.return_value = (b"lookup result", b"")

        self.client.post("/cmd_lab3", {"domain": "example.com", "os": "linux"})

        args, kwargs = popen.call_args
        self.assertEqual(args[0], ["dig", "example.com"])
        self.assertFalse(kwargs["shell"])
