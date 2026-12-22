import subprocess
from types import SimpleNamespace
from unittest.mock import Mock, patch

from django.http import HttpResponseBadRequest
from django.test import TestCase

from .other_views import cmd_lab3


class CmdLab3Tests(TestCase):
    def make_request(self, domain, os="win"):
        return SimpleNamespace(
            user=SimpleNamespace(is_authenticated=True),
            method="POST",
            POST={"domain": domain, "os": os},
        )

    @patch("introduction.other_views.render")
    @patch("introduction.other_views.subprocess.Popen")
    def test_valid_domain_uses_argument_list_without_shell(self, popen, render):
        process = Mock()
        process.communicate.return_value = (b"DNS output", b"")
        popen.return_value = process

        request = self.make_request("https://www.example.com")
        response = cmd_lab3(request)

        popen.assert_called_once_with(
            ["nslookup", "example.com"],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        render.assert_called_once()
        self.assertEqual(response, render.return_value)

    @patch("introduction.other_views.subprocess.Popen")
    def test_invalid_domain_is_rejected_without_starting_subprocess(self, popen):
        for domain in (None, "", "example.com; whoami", "-malicious.example", "bad..example", "a" * 64 + ".com"):
            with self.subTest(domain=domain):
                response = cmd_lab3(self.make_request(domain))
                self.assertIsInstance(response, HttpResponseBadRequest)

        popen.assert_not_called()
