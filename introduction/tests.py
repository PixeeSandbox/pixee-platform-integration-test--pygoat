from types import SimpleNamespace
from unittest.mock import patch

import subprocess
from django.test import RequestFactory, TestCase

from introduction.other_views import cmd_lab3


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.user = SimpleNamespace(is_authenticated=True)

    @patch('introduction.other_views.subprocess.Popen')
    def test_rejects_hostname_with_shell_metacharacters(self, popen):
        request = self.factory.post('/cmd_lab3', {
            'domain': 'example.com; whoami',
            'os': 'linux',
        })
        request.user = self.user

        response = cmd_lab3(request)

        self.assertContains(response, 'Invalid hostname')
        popen.assert_not_called()

    @patch('introduction.other_views.subprocess.Popen')
    def test_runs_lookup_with_hostname_as_single_argument(self, popen):
        popen.return_value.communicate.return_value = (b'lookup output', b'')
        request = self.factory.post('/cmd_lab3', {
            'domain': 'example.com',
            'os': 'linux',
        })
        request.user = self.user

        response = cmd_lab3(request)

        self.assertContains(response, 'lookup output')
        popen.assert_called_once_with(
            ['dig', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
