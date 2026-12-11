from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from . import other_views


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def test_rejects_hostname_with_shell_injection(self):
        request = self.factory.post('/cmd_lab3/', {
            'domain': 'example.com; whoami',
            'os': 'win',
        })
        request.user = SimpleNamespace(is_authenticated=True)

        with patch.object(other_views.subprocess, 'Popen') as popen:
            response = other_views.cmd_lab3(request)

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()

    def test_uses_argument_list_for_valid_hostname(self):
        request = self.factory.post('/cmd_lab3/', {
            'domain': 'example.com',
            'os': 'win',
        })
        request.user = SimpleNamespace(is_authenticated=True)

        with patch.object(other_views.subprocess, 'Popen') as popen, patch.object(other_views, 'render'):
            popen.return_value.communicate.return_value = (b'lookup', b'')
            other_views.cmd_lab3(request)

        popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=other_views.subprocess.PIPE,
            stderr=other_views.subprocess.PIPE,
        )
