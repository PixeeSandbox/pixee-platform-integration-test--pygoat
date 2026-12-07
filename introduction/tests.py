from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class CommandInjectionLabTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username="testuser", password="password")
        self.client.force_login(user)
        self.url = reverse("Command Injection Lab")

    @patch("introduction.views.subprocess.Popen")
    def test_rejects_domain_with_shell_metacharacters(self, popen):
        self.client.post(self.url, {"domain": "example.com; whoami", "os": "win"})

        popen.assert_not_called()

    @patch("introduction.views.subprocess.Popen")
    def test_runs_valid_hostname_without_a_shell(self, popen):
        popen.return_value.communicate.return_value = (b"lookup output", b"")

        self.client.post(self.url, {"domain": "example.com", "os": "win"})

        popen.assert_called_once()
        args, kwargs = popen.call_args
        self.assertEqual(args[0], ["nslookup", "example.com"])
        self.assertFalse(kwargs["shell"])
