from django.test import RequestFactory, TestCase
from unittest.mock import patch

from .views import cmd_lab


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def post_cmd_lab(self, domain, os='win'):
        request = self.factory.post('/cmd_lab/', {'domain': domain, 'os': os})
        request.user = type('User', (), {'is_authenticated': True})()
        return cmd_lab(request)

    @patch('introduction.views.subprocess.Popen')
    def test_valid_domain_uses_argument_list_without_shell(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b'lookup output', b'')

        self.post_cmd_lab('example.com')

        mock_popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=-1,
            stderr=-1,
        )

    @patch('introduction.views.subprocess.Popen')
    def test_shell_metacharacters_are_rejected(self, mock_popen):
        self.post_cmd_lab('example.com; whoami')

        mock_popen.assert_not_called()
