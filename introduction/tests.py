from unittest.mock import Mock, patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CommandInjectionLabTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="cmd-test", password="password")
        self.client.force_login(self.user)

    @patch("introduction.other_views.subprocess.Popen")
    def test_domain_with_shell_metacharacters_is_rejected(self, popen):
        response = self.client.post("/cmd_lab3", {"domain": "example.com; id", "os": "linux"})

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()

    @patch("introduction.other_views.subprocess.Popen")
    def test_valid_domain_is_passed_as_an_argument(self, popen):
        process = Mock()
        process.communicate.return_value = (b"lookup output", b"")
        popen.return_value = process

        response = self.client.post("/cmd_lab3", {"domain": "example.com", "os": "linux"})

        self.assertEqual(response.status_code, 200)
        popen.assert_called_once()
        args, kwargs = popen.call_args
        self.assertEqual(args[0], ["dig", "example.com"])
        self.assertIs(kwargs["shell"], False)
