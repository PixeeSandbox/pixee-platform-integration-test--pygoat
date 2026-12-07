import subprocess
from types import SimpleNamespace
from unittest.mock import patch

from django.http import HttpResponse
from django.test import RequestFactory, TestCase

from .other_views import cmd_lab3


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def post_request(self, domain, os="win"):
        request = self.factory.post("/cmd_lab", {"domain": domain, "os": os})
        request.user = SimpleNamespace(is_authenticated=True)
        return request

    @patch("introduction.other_views.subprocess.Popen")
    def test_rejects_domain_with_shell_metacharacters(self, popen):
        response = cmd_lab3(self.post_request("example.com; whoami"))

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()

    @patch("introduction.other_views.render", return_value=HttpResponse())
    @patch("introduction.other_views.subprocess.Popen")
    def test_valid_domain_uses_argument_list_without_shell(self, popen, render):
        popen.return_value.communicate.return_value = (b"lookup result", b"")

        cmd_lab3(self.post_request("example.com"))

        popen.assert_called_once_with(
            ["nslookup", "example.com"],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
