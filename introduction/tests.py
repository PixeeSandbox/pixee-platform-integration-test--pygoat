import subprocess
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from .views import cmd_lab


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def test_cmd_lab_rejects_shell_metacharacters(self):
        request = self.factory.post('/cmd_lab/', {'domain': 'example.com;whoami', 'os': 'linux'})
        request.user = type('AuthenticatedUser', (), {'is_authenticated': True})()

        with patch('introduction.views.subprocess.Popen') as popen:
            cmd_lab(request)

        popen.assert_not_called()

    def test_cmd_lab_uses_fixed_executable_and_separate_arguments(self):
        request = self.factory.post('/cmd_lab/', {'domain': 'example.com', 'os': 'linux'})
        request.user = type('AuthenticatedUser', (), {'is_authenticated': True})()

        with patch('introduction.views.subprocess.Popen') as popen:
            popen.return_value.communicate.return_value = (b'lookup output', b'')
            cmd_lab(request)

        popen.assert_called_once_with(
            ['dig', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
