import subprocess
from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from .other_views import cmd_lab3


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def post_lookup(self, domain, os_option='win'):
        request = self.factory.post('/cmd/', {'domain': domain, 'os': os_option})
        request.user = SimpleNamespace(is_authenticated=True)
        return request

    @patch('introduction.other_views.render')
    @patch('introduction.other_views.subprocess.Popen')
    def test_rejects_command_injection(self, popen, render):
        cmd_lab3(self.post_lookup('example.com; whoami'))

        popen.assert_not_called()
        self.assertEqual(render.call_args.args[2], {'output': 'Invalid domain'})

    @patch('introduction.other_views.render')
    @patch('introduction.other_views.subprocess.Popen')
    def test_valid_hostname_uses_nslookup_without_shell(self, popen, render):
        process = popen.return_value
        process.communicate.return_value = (b'lookup output', b'')

        cmd_lab3(self.post_lookup('example.com', 'win'))

        popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        self.assertEqual(render.call_args.args[2], {'output': 'lookup output'})

    @patch('introduction.other_views.render')
    @patch('introduction.other_views.subprocess.Popen')
    def test_valid_hostname_uses_dig_without_shell(self, popen, render):
        popen.return_value.communicate.return_value = (b'lookup output', b'')

        cmd_lab3(self.post_lookup('example.com', 'linux'))

        self.assertEqual(popen.call_args.args[0], ['dig', 'example.com'])
        self.assertFalse(popen.call_args.kwargs['shell'])
