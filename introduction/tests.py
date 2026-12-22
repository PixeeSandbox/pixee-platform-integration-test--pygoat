from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="cmd-test", password="password")
        self.client.force_login(self.user)

    @patch("introduction.other_views.subprocess.Popen")
    def test_rejects_domain_with_shell_metacharacters(self, popen):
        response = self.client.post("/cmd_lab3", {"domain": "example.com; whoami", "os": "win"})

        self.assertContains(response, "Invalid domain")
        popen.assert_not_called()

    @patch("introduction.other_views.subprocess.Popen")
    def test_runs_lookup_with_validated_hostname_as_argument(self, popen):
        popen.return_value.communicate.return_value = (b"lookup output", b"")

        response = self.client.post("/cmd_lab3", {"domain": "example.com", "os": "win"})

        popen.assert_called_once()
        args, kwargs = popen.call_args
        self.assertEqual(args[0], ["nslookup", "example.com"])
        self.assertIs(kwargs["shell"], False)
        self.assertContains(response, "lookup output")
