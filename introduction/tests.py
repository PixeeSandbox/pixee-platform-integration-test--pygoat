from types import SimpleNamespace
from unittest.mock import Mock, patch

from django.test import RequestFactory, TestCase

from . import other_views


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.request_factory = RequestFactory()

    @patch('introduction.other_views.render')
    @patch('introduction.other_views.subprocess.Popen')
    def test_rejects_shell_metacharacters_without_running_command(self, popen, render):
        request = self.request_factory.post('/cmd/', {
            'domain': 'example.com; whoami',
            'os': 'win',
        })
        request.user = SimpleNamespace(is_authenticated=True)

        other_views.cmd_lab3(request)

        popen.assert_not_called()
        render.assert_called_once_with(
            request, 'Lab/CMD/cmd_lab.html', {"output": "Invalid domain"})

    @patch('introduction.other_views.render')
    @patch('introduction.other_views.subprocess.Popen')
    def test_runs_valid_hostname_as_separate_argument(self, popen, render):
        request = self.request_factory.post('/cmd/', {
            'domain': 'www.example.com',
            'os': 'win',
        })
        request.user = SimpleNamespace(is_authenticated=True)
        process = Mock()
        process.communicate.return_value = (b'lookup output', b'')
        popen.return_value = process

        other_views.cmd_lab3(request)

        popen.assert_called_once_with(
            ['nslookup', 'www.example.com'],
            shell=False,
            stdout=other_views.subprocess.PIPE,
            stderr=other_views.subprocess.PIPE)
        process.communicate.assert_called_once_with()
