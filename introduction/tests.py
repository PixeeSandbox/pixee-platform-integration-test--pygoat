import subprocess
from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from introduction.other_views import cmd_lab3


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.request_factory = RequestFactory()

    @patch('introduction.other_views.render')
    @patch('introduction.other_views.subprocess.run')
    def test_valid_domain_uses_argument_vector_without_shell(self, mock_run, mock_render):
        mock_run.return_value = SimpleNamespace(stdout=b'lookup output', stderr=b'')
        request = self.request_factory.post('/cmd_lab3', {'domain': 'example.com', 'os': 'win'})
        request.user = SimpleNamespace(is_authenticated=True)

        cmd_lab3(request)

        mock_run.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE)
        mock_render.assert_called_once_with(
            request, 'Lab/CMD/cmd_lab.html', {'output': 'lookup output'})

    @patch('introduction.other_views.render')
    @patch('introduction.other_views.subprocess.run')
    def test_domain_with_shell_metacharacters_is_rejected(self, mock_run, mock_render):
        request = self.request_factory.post(
            '/cmd_lab3', {'domain': 'example.com; whoami', 'os': 'win'})
        request.user = SimpleNamespace(is_authenticated=True)

        cmd_lab3(request)

        mock_run.assert_not_called()
        mock_render.assert_called_once_with(
            request, 'Lab/CMD/cmd_lab.html', {'output': 'Invalid domain'})
