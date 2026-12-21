import subprocess
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase


class CmdLab3CommandInjectionTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="cmd-lab-user", password="test-password")
        self.client.force_login(self.user)

    @patch("introduction.other_views.subprocess.Popen")
    def test_rejects_shell_metacharacters_without_starting_process(self, popen):
        response = self.client.post("/cmd_lab3", {"domain": "example.com;id", "os": "win"})

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()

    @patch("introduction.other_views.subprocess.Popen")
    def test_valid_hostname_uses_fixed_executable_without_shell(self, popen):
        popen.return_value.communicate.return_value = (b"lookup result", b"")

        for operating_system, executable in (("win", "nslookup"), ("linux", "dig")):
            with self.subTest(operating_system=operating_system):
                popen.reset_mock()
                response = self.client.post(
                    "/cmd_lab3",
                    {"domain": "www.example.com", "os": operating_system},
                )

                self.assertEqual(response.status_code, 200)
                popen.assert_called_once_with(
                    [executable, "www.example.com"],
                    shell=False,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                )
