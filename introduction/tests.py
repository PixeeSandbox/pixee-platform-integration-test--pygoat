import subprocess
from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from .views import cmd_lab


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    @patch('introduction.views.render')
    @patch('introduction.views.subprocess.Popen')
    def test_cmd_lab_passes_hostname_as_argument(self, mock_popen, mock_render):
        mock_popen.return_value.communicate.return_value = (b'output', b'')
        request = self.factory.post('/cmd-lab/', {'domain': 'example.com'})
        request.user = SimpleNamespace(is_authenticated=True)

        cmd_lab(request)

        mock_popen.assert_called_once_with(
            ['dig', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE)

    @patch('introduction.views.render')
    @patch('introduction.views.subprocess.Popen')
    def test_cmd_lab_rejects_hostname_with_shell_metacharacters(self, mock_popen, mock_render):
        request = self.factory.post('/cmd-lab/', {'domain': 'example.com;whoami'})
        request.user = SimpleNamespace(is_authenticated=True)

        cmd_lab(request)

        mock_popen.assert_not_called()
        mock_render.assert_called_once_with(
            request, 'Lab/CMD/cmd_lab.html', {'output': 'Invalid input'})
