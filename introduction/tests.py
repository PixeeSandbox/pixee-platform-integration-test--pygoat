from subprocess import PIPE
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="cmd-user", password="test-password")
        self.client.force_login(self.user)

    @patch("introduction.other_views.subprocess.Popen")
    def test_invalid_domain_rejected_without_subprocess(self, popen):
        for data in ({"domain": "example.com; whoami"}, {}):
            with self.subTest(data=data):
                response = self.client.post("/cmd_lab3", data)
                self.assertEqual(response.status_code, 400)

        popen.assert_not_called()

    @patch("introduction.other_views.subprocess.Popen")
    def test_valid_domain_uses_argument_vector_and_returns_output(self, popen):
        process = popen.return_value
        process.communicate.return_value = (b"lookup output", b"lookup error")

        response = self.client.post("/cmd_lab3", {"domain": "example.com", "os": "win"})

        popen.assert_called_once_with(
            ["nslookup", "example.com"],
            shell=False,
            stdout=PIPE,
            stderr=PIPE,
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "lookup outputlookup error")
