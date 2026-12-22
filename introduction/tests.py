import subprocess
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase


class CmdLabTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="cmd-lab-user", password="password")
        self.client.force_login(self.user)

    @patch("introduction.views.subprocess.Popen")
    def test_cmd_lab_uses_separate_arguments_for_valid_domain(self, mock_popen):
        process = mock_popen.return_value
        process.communicate.return_value = (b"lookup output", b"")

        response = self.client.post("/cmd_lab", {"domain": "https://www.example.com", "os": "win"})

        self.assertEqual(response.status_code, 200)
        mock_popen.assert_called_once_with(
            ["nslookup", "example.com"],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

    def test_cmd_lab_rejects_malformed_domains_without_running_subprocess(self):
        for domain in (None, "", "example.com; id", "bad..example", "-bad.example", "a" * 64 + ".com", ".".join(["a" * 63] * 4)):
            with self.subTest(domain=domain):
                with patch("introduction.views.subprocess.Popen") as mock_popen:
                    response = self.client.post("/cmd_lab", {"domain": domain, "os": "linux"})

                self.assertEqual(response.status_code, 400)
                mock_popen.assert_not_called()
