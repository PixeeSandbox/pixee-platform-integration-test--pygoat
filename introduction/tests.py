from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase

from introduction import views


class CommandLabTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="cmd-test", password="password")
        self.client.force_login(self.user)

    def test_cmd_lab_rejects_invalid_hostnames_without_subprocess(self):
        invalid_domains = ["example.com; whoami", "-option.example", "a" * 64 + ".com"]

        for domain in invalid_domains:
            with self.subTest(domain=domain):
                with patch("introduction.views.subprocess.Popen") as popen:
                    response = self.client.post("/cmd_lab", {"domain": domain, "os": "linux"})

                self.assertEqual(response.status_code, 400)
                popen.assert_not_called()

    def test_cmd_lab_uses_separate_arguments_for_valid_hostname(self):
        for os_selection, executable in (("linux", "dig"), ("win", "nslookup")):
            with self.subTest(os=os_selection):
                with patch("introduction.views.subprocess.Popen") as popen:
                    popen.return_value.communicate.return_value = (b"lookup output", b"lookup warning")
                    response = self.client.post(
                        "/cmd_lab", {"domain": "example.com", "os": os_selection}
                    )

                popen.assert_called_once_with(
                    [executable, "example.com"],
                    shell=False,
                    stdout=views.subprocess.PIPE,
                    stderr=views.subprocess.PIPE,
                )
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, "lookup output")
                self.assertContains(response, "lookup warning")
