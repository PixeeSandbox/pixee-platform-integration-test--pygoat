import subprocess
from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from .other_views import cmd_lab3


class CmdLab3SecurityTests(TestCase):
    def setUp(self):
        self.request_factory = RequestFactory()

    def test_rejects_shell_syntax_domain(self):
        request = self.request_factory.post(
            '/cmd_lab3/', {'domain': 'example.com;id', 'os': 'win'})
        request.user = SimpleNamespace(is_authenticated=True)

        with patch('introduction.other_views.subprocess.Popen') as popen:
            response = cmd_lab3(request)

        self.assertEqual(response.status_code, 200)
        popen.assert_not_called()

    def test_uses_fixed_executable_for_valid_domain(self):
        request = self.request_factory.post(
            '/cmd_lab3/', {'domain': 'example.com', 'os': 'win'})
        request.user = SimpleNamespace(is_authenticated=True)
        with patch('introduction.other_views.subprocess.Popen') as popen:
            popen.return_value.communicate.return_value = (b'lookup output', b'')
            response = cmd_lab3(request)

        self.assertEqual(response.status_code, 200)
        popen.assert_called_once_with(
            ['nslookup', 'example.com'], shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE)
