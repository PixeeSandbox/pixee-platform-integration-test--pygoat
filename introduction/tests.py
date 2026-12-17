from django.contrib.auth.models import User
from django.test import RequestFactory, TestCase
from unittest.mock import patch

from .views import cmd_lab


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.user = User(username='test-user')

    @patch('introduction.views.subprocess.Popen')
    def test_valid_hostname_is_passed_as_separate_argument(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b'lookup output', b'')
        request = self.factory.post('/cmd_lab', {'domain': 'https://www.example.com', 'os': 'linux'})
        request.user = self.user

        cmd_lab(request)

        self.assertEqual(mock_popen.call_args.args[0], ['dig', 'example.com'])
        self.assertFalse(mock_popen.call_args.kwargs['shell'])

    @patch('introduction.views.subprocess.Popen')
    def test_shell_metacharacters_are_rejected(self, mock_popen):
        request = self.factory.post('/cmd_lab', {'domain': 'example.com; whoami', 'os': 'linux'})
        request.user = self.user

        cmd_lab(request)

        mock_popen.assert_not_called()
