import subprocess
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase


class CmdLab3SecurityTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="cmd-test", password="password")
        self.client.force_login(self.user)

    def test_rejects_invalid_or_missing_hostname_without_starting_process(self):
        for data in ({"domain": "example.com; whoami", "os": "win"}, {"os": "win"}):
            with self.subTest(data=data), patch("introduction.other_views.subprocess.Popen") as popen:
                response = self.client.post("/cmd_lab3", data)

                self.assertEqual(response.status_code, 200)
                self.assertContains(response, "Invalid hostname")
                popen.assert_not_called()

    def test_valid_hostname_uses_shell_free_process_arguments(self):
        for os_value, executable in (("win", "nslookup"), ("linux", "dig")):
            with self.subTest(os=os_value), patch("introduction.other_views.subprocess.Popen") as popen:
                popen.return_value.communicate.return_value = (b"lookup output", b"")

                response = self.client.post(
                    "/cmd_lab3",
                    {"domain": "https://www.example.com", "os": os_value},
                )

                self.assertEqual(response.status_code, 200)
                popen.assert_called_once_with(
                    [executable, "example.com"],
                    shell=False,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                )
