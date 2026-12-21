import subprocess
from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from .other_views import cmd_lab3


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def post_lookup(self, domain, os_name='linux'):
        request = self.factory.post('/cmd_lab3/', {'domain': domain, 'os': os_name})
        request.user = SimpleNamespace(is_authenticated=True)
        return cmd_lab3(request)

    @patch('introduction.other_views.subprocess.Popen')
    def test_valid_hostname_uses_safe_argument_list(self, popen):
        process = popen.return_value
        process.communicate.return_value = (b'lookup output', b'')

        response = self.post_lookup('example.com')

        self.assertEqual(response.status_code, 200)
        popen.assert_called_once_with(
            ['dig', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE)

    @patch('introduction.other_views.subprocess.Popen')
    def test_windows_uses_nslookup(self, popen):
        process = popen.return_value
        process.communicate.return_value = (b'lookup output', b'')

        self.post_lookup('example.com', 'win')

        self.assertEqual(popen.call_args.args[0], ['nslookup', 'example.com'])
        self.assertFalse(popen.call_args.kwargs['shell'])

    @patch('introduction.other_views.subprocess.Popen')
    def test_shell_injection_payload_is_rejected(self, popen):
        response = self.post_lookup('example.com; touch /tmp/injected')

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()
