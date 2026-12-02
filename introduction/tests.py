from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import subprocess
from django.test import RequestFactory, TestCase

from introduction import views


class CmdLabCommandInjectionTest(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    @patch('introduction.views.render')
    @patch('introduction.views.subprocess.Popen')
    def test_valid_domain_uses_argument_list_without_shell(self, mock_popen, mock_render):
        process = MagicMock()
        process.communicate.return_value = (b'lookup output', b'')
        mock_popen.return_value = process
        mock_render.return_value = 'response'
        request = self.factory.post('/cmd_lab/', {'domain': 'example.com', 'os': 'win'})
        request.user = SimpleNamespace(is_authenticated=True)

        response = views.cmd_lab(request)

        self.assertEqual(response, 'response')
        mock_popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE)

    @patch('introduction.views.render')
    @patch('introduction.views.subprocess.Popen')
    def test_shell_metacharacters_are_rejected(self, mock_popen, mock_render):
        mock_render.return_value = 'response'
        request = self.factory.post(
            '/cmd_lab/', {'domain': 'example.com;whoami', 'os': 'win'})
        request.user = SimpleNamespace(is_authenticated=True)

        response = views.cmd_lab(request)

        self.assertEqual(response, 'response')
        mock_popen.assert_not_called()
        mock_render.assert_called_once_with(
            request, 'Lab/CMD/cmd_lab.html', {'output': 'Invalid domain'})
