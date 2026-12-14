from django.test import TestCase, RequestFactory
import subprocess
from types import SimpleNamespace
from unittest.mock import patch

from .other_views import cmd_lab3


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def authenticated_post(self, domain):
        request = self.factory.post('/cmd_lab3/', {'domain': domain, 'os': 'win'})
        request.user = SimpleNamespace(is_authenticated=True)
        return request

    @patch('introduction.other_views.render')
    @patch('introduction.other_views.subprocess.Popen')
    def test_valid_domain_uses_argument_list_without_shell(self, mock_popen, mock_render):
        mock_popen.return_value.communicate.return_value = (b'lookup result', b'')

        cmd_lab3(self.authenticated_post('www.example.com'))

        mock_popen.assert_called_once_with(
            ['nslookup', 'www.example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

    @patch('introduction.other_views.render')
    @patch('introduction.other_views.subprocess.Popen')
    def test_shell_metacharacter_domain_is_rejected(self, mock_popen, mock_render):
        cmd_lab3(self.authenticated_post('example.com; whoami'))

        mock_popen.assert_not_called()
        mock_render.assert_called_once()
