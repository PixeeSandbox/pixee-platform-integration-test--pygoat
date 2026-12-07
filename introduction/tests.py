from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="cmd-test", password="test-password")
        self.client.force_login(self.user)

    @patch("introduction.other_views.subprocess.Popen")
    def test_rejects_domain_with_shell_syntax(self, popen):
        response = self.client.post(
            "/cmd_lab3",
            {"domain": "example.com; touch /tmp/injected", "os": "linux"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "Lab/CMD/cmd_lab.html")
        self.assertContains(response, "Invalid domain")
        popen.assert_not_called()

    @patch("introduction.other_views.subprocess.Popen")
    def test_invokes_lookup_with_domain_as_separate_argument(self, popen):
        popen.return_value.communicate.return_value = (b"lookup output", b"")

        response = self.client.post(
            "/cmd_lab3", {"domain": "example.com", "os": "win"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "Lab/CMD/cmd_lab.html")
        self.assertContains(response, "lookup output")
        args, kwargs = popen.call_args
        self.assertEqual(args, (["nslookup", "example.com"],))
        self.assertIs(kwargs["shell"], False)
