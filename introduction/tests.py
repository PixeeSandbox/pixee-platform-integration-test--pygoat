import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="cmd_lab3_user", password="test-password")
        self.client.force_login(self.user)

    def test_cmd_lab3_valid_hostname_uses_fixed_executable_and_arguments(self):
        for os_choice, executable in (("win", "nslookup"), ("linux", "dig")):
            with self.subTest(os=os_choice):
                with patch("introduction.other_views.subprocess.Popen") as popen:
                    popen.return_value.communicate.return_value = (b"lookup output", b"")
                    response = self.client.post(
                        "/cmd_lab3",
                        {"domain": "example.com", "os": os_choice},
                    )

                self.assertEqual(response.status_code, 200)
                popen.assert_called_once_with(
                    [executable, "example.com"],
                    shell=False,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                )

    def test_cmd_lab3_shell_metacharacters_are_rejected(self):
        with patch("introduction.other_views.subprocess.Popen") as popen:
            response = self.client.post(
                "/cmd_lab3",
                {"domain": "example.com; touch /tmp/injected", "os": "win"},
            )

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()
