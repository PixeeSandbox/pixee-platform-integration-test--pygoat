import subprocess
from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from .other_views import cmd_lab3


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def test_rejects_malicious_domain_without_starting_subprocess(self):
        request = self.factory.post('/cmd_lab3', {
            'domain': 'example.com; touch /tmp/injected',
            'os': 'linux',
        })
        request.user = SimpleNamespace(is_authenticated=True)

        with patch('introduction.other_views.subprocess.Popen') as popen:
            response = cmd_lab3(request)

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()

    def test_runs_valid_hostname_without_shell_and_returns_output(self):
        request = self.factory.post('/cmd_lab3', {
            'domain': 'www.example.com',
            'os': 'win',
        })
        request.user = SimpleNamespace(is_authenticated=True)
        process = SimpleNamespace(communicate=lambda: (b'lookup result', b'lookup warning'))

        with patch('introduction.other_views.subprocess.Popen', return_value=process) as popen, \
                patch('introduction.other_views.render', return_value='rendered response') as render:
            response = cmd_lab3(request)

        popen.assert_called_once_with(
            ['nslookup', 'www.example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        render.assert_called_once_with(
            request,
            'Lab/CMD/cmd_lab.html',
            {'output': 'lookup resultlookup warning'},
        )
        self.assertEqual(response, 'rendered response')
