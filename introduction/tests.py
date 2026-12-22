import subprocess
from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from .other_views import cmd_lab3


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    @patch('introduction.other_views.subprocess.Popen')
    def test_valid_domain_uses_argument_list_without_shell(self, popen):
        popen.return_value.communicate.return_value = (b'lookup result', b'')
        request = self.factory.post('/cmd_lab3', {'domain': 'www.example.com', 'os': 'win'})
        request.user = SimpleNamespace(is_authenticated=True)

        response = cmd_lab3(request)

        self.assertEqual(response.status_code, 200)
        popen.assert_called_once_with(
            ['nslookup', 'www.example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

    @patch('introduction.other_views.subprocess.Popen')
    def test_invalid_domain_is_rejected_without_launching_subprocess(self, popen):
        for domain in ('example.com; whoami', '-example.com'):
            request = self.factory.post('/cmd_lab3', {'domain': domain, 'os': 'linux'})
            request.user = SimpleNamespace(is_authenticated=True)

            response = cmd_lab3(request)

            self.assertEqual(response.status_code, 400)
        popen.assert_not_called()
