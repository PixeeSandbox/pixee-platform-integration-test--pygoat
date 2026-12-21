import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CmdLabTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='cmd-user', password='test-password')
        self.client.force_login(self.user)

    @patch('introduction.views.subprocess.Popen')
    def test_valid_hostname_uses_fixed_executable_and_argument(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b'lookup result', b'')

        for os_value in ('win', 'linux'):
            with self.subTest(os=os_value):
                response = self.client.post('/cmd_lab', {'domain': 'example.com', 'os': os_value})
                self.assertEqual(response.status_code, 200)

        self.assertEqual(
            mock_popen.call_args_list,
            [
                ((['nslookup', 'example.com'],), {
                    'shell': False,
                    'stdout': subprocess.PIPE,
                    'stderr': subprocess.PIPE,
                }),
                ((['dig', 'example.com'],), {
                    'shell': False,
                    'stdout': subprocess.PIPE,
                    'stderr': subprocess.PIPE,
                }),
            ],
        )

    @patch('introduction.views.subprocess.Popen')
    def test_shell_syntax_hostname_is_rejected(self, mock_popen):
        response = self.client.post(
            '/cmd_lab',
            {'domain': 'example.com; touch /tmp/injected', 'os': 'linux'},
        )

        self.assertEqual(response.status_code, 400)
        mock_popen.assert_not_called()

    @patch('introduction.views.subprocess.Popen')
    def test_unsupported_os_is_rejected(self, mock_popen):
        response = self.client.post('/cmd_lab', {'domain': 'example.com', 'os': 'other'})

        self.assertEqual(response.status_code, 400)
        mock_popen.assert_not_called()
