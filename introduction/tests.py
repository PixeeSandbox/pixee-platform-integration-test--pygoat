import subprocess
from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from .views import cmd_lab


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.user = SimpleNamespace(is_authenticated=True)

    @patch('introduction.views.subprocess.Popen')
    def test_valid_domain_uses_safe_process_arguments(self, mock_popen):
        process = mock_popen.return_value
        process.communicate.return_value = (b'lookup result', b'')
        request = self.factory.post('/cmd_lab', {'domain': 'https://www.example.com', 'os': 'linux'})
        request.user = self.user

        response = cmd_lab(request)

        mock_popen.assert_called_once_with(
            ['dig', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        self.assertContains(response, 'lookup result')

    @patch('introduction.views.subprocess.Popen')
    def test_invalid_domain_is_rejected_without_running_process(self, mock_popen):
        request = self.factory.post('/cmd_lab', {'domain': 'example.com; touch /tmp/pwned', 'os': 'linux'})
        request.user = self.user

        response = cmd_lab(request)

        self.assertContains(response, 'Invalid domain name')
        mock_popen.assert_not_called()
