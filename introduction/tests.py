import subprocess
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase


class CmdLabTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="cmd-user", password="password")
        self.client.force_login(self.user)

    @patch("introduction.views.subprocess.Popen")
    def test_rejects_shell_syntax_without_starting_process(self, mock_popen):
        response = self.client.post("/cmd_lab", {"domain": "example.com; whoami", "os": "linux"})

        self.assertEqual(response.status_code, 400)
        mock_popen.assert_not_called()

    @patch("introduction.views.subprocess.Popen")
    def test_valid_host_uses_argument_list_without_shell(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b"lookup output", b"lookup error")

        for os_choice, executable in (("linux", "dig"), ("win", "nslookup")):
            with self.subTest(os_choice=os_choice):
                mock_popen.reset_mock()
                response = self.client.post(
                    "/cmd_lab",
                    {"domain": "https://www.example.com", "os": os_choice},
                )

                self.assertEqual(response.status_code, 200)
                self.assertContains(response, "lookup output")
                self.assertContains(response, "lookup error")
                mock_popen.assert_called_once_with(
                    [executable, "example.com"],
                    shell=False,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                )
