import subprocess
from unittest.mock import Mock, patch

from django.contrib.auth.models import User
from django.test import RequestFactory, TestCase

from introduction.views import cmd_lab


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.user = User(username='test-user')

    @patch('introduction.views.subprocess.Popen')
    def test_rejects_shell_metacharacters_in_domain(self, mock_popen):
        request = self.factory.post('/cmd_lab/', {
            'domain': 'example.com; touch /tmp/injected',
            'os': 'linux',
        })
        request.user = self.user

        response = cmd_lab(request)

        self.assertContains(response, 'Invalid domain')
        mock_popen.assert_not_called()

    @patch('introduction.views.subprocess.Popen')
    def test_invokes_lookup_with_domain_as_argument(self, mock_popen):
        process = Mock()
        process.communicate.return_value = (b'lookup output', b'')
        mock_popen.return_value = process
        request = self.factory.post('/cmd_lab/', {
            'domain': 'www.example.com',
            'os': 'linux',
        })
        request.user = self.user

        cmd_lab(request)

        mock_popen.assert_called_once_with(
            ['dig', 'www.example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
