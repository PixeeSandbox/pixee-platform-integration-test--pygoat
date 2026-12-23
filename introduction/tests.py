import subprocess
from unittest.mock import patch

from django.test import RequestFactory, TestCase
from django.contrib.auth import get_user_model

from .views import cmd_lab


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.user = get_user_model()(is_active=True)

    @patch('introduction.views.subprocess.Popen')
    def test_valid_hostname_runs_selected_executable_without_shell(self, mock_popen):
        process = mock_popen.return_value
        process.communicate.return_value = (b'lookup output', b'')
        request = self.factory.post('/cmd-lab/', {'domain': 'example.com', 'os': 'win'})
        request.user = self.user

        cmd_lab(request)

        mock_popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        process.communicate.assert_called_once_with()

    @patch('introduction.views.subprocess.Popen')
    def test_hostname_with_shell_metacharacters_is_rejected(self, mock_popen):
        request = self.factory.post('/cmd-lab/', {'domain': 'example.com;id', 'os': 'win'})
        request.user = self.user

        cmd_lab(request)

        mock_popen.assert_not_called()
