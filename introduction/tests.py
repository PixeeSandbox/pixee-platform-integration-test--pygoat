import subprocess
from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from introduction.other_views import cmd_lab3


def authenticated_user():
    return SimpleNamespace(is_authenticated=True)


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.request_factory = RequestFactory()

    @patch('introduction.other_views.subprocess.Popen')
    def test_rejects_shell_metacharacters(self, mock_popen):
        request = self.request_factory.post('/cmd_lab3', {
            'domain': 'example.com; whoami',
            'os': 'linux',
        })
        request.user = authenticated_user()

        response = cmd_lab3(request)

        mock_popen.assert_not_called()
        self.assertContains(response, 'Invalid domain')

    @patch('introduction.other_views.subprocess.Popen')
    def test_invokes_lookup_with_safe_argument_list(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b'lookup result', b'')
        request = self.request_factory.post('/cmd_lab3', {
            'domain': 'example.com',
            'os': 'linux',
        })
        request.user = authenticated_user()

        cmd_lab3(request)

        mock_popen.assert_called_once_with(
            ['dig', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
