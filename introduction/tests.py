import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="testuser", password="testpassword")
        self.client.force_login(self.user)

    @patch("introduction.other_views.subprocess.Popen")
    def test_rejects_domain_with_shell_metacharacters(self, popen):
        response = self.client.post("/cmd_lab3", {"domain": "example.com; whoami"})

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()

    @patch("introduction.other_views.subprocess.Popen")
    def test_looks_up_valid_domain_without_a_shell(self, popen):
        popen.return_value.communicate.return_value = (b"DNS output", b"")

        response = self.client.post("/cmd_lab3", {"domain": "https://www.example.com", "os": "linux"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["output"], "DNS output")
        self.assertTemplateUsed(response, "Lab/CMD/cmd_lab.html")
        popen.assert_called_once_with(
            ["dig", "example.com"],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
