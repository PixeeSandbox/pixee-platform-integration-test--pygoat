from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from . import other_views


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def post_lookup(self, domain, os='linux'):
        self.request = self.factory.post('/cmd/', {'domain': domain, 'os': os})
        self.request.user = SimpleNamespace(is_authenticated=True)
        return other_views.cmd_lab3(self.request)

    def test_rejects_hostname_with_shell_syntax(self):
        with patch.object(other_views, 'render') as render, patch.object(other_views.subprocess, 'Popen') as popen:
            self.post_lookup('example.com; whoami')

        render.assert_called_once_with(
            self.request,
            'Lab/CMD/cmd_lab.html',
            {'output': 'Invalid hostname'},
        )
        popen.assert_not_called()

    def test_valid_hostname_uses_fixed_executable_without_shell(self):
        with patch.object(other_views, 'render'), patch.object(other_views.subprocess, 'Popen') as popen:
            popen.return_value.communicate.return_value = (b'lookup output', b'')
            self.post_lookup('https://www.example.com', os='win')

        popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=other_views.subprocess.PIPE,
            stderr=other_views.subprocess.PIPE,
        )
