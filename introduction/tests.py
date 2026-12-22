from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class CmdLabTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="cmd-test", password="test-password")
        self.client.force_login(self.user)
        self.url = reverse("Command Injection Lab")

    @patch("introduction.views.subprocess.Popen")
    def test_rejects_hostname_with_shell_metacharacters(self, popen):
        response = self.client.post(self.url, {"domain": "example.com; id", "os": "win"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Invalid hostname")
        popen.assert_not_called()

    @patch("introduction.views.subprocess.Popen")
    def test_uses_argument_list_for_valid_hostname(self, popen):
        popen.return_value.communicate.return_value = (b"DNS output", b"")

        response = self.client.post(self.url, {"domain": "https://www.example.com", "os": "win"})

        self.assertEqual(response.status_code, 200)
        popen.assert_called_once()
        self.assertEqual(popen.call_args.args[0], ["nslookup", "example.com"])
        self.assertIs(popen.call_args.kwargs["shell"], False)
