import subprocess
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase


class CmdLab3Tests(TestCase):
    def setUp(self):
        user = User.objects.create_user(username='tester', password='test-password')
        self.client.force_login(user)

    @patch('introduction.other_views.subprocess.Popen')
    def test_valid_post_uses_argument_list_without_shell(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b'lookup result', b'')

        response = self.client.post('/cmd_lab3', {'domain': 'example.com', 'os': 'linux'})

        self.assertEqual(response.status_code, 200)
        mock_popen.assert_called_once_with(
            ['dig', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

    @patch('introduction.other_views.subprocess.Popen')
    def test_invalid_domain_or_os_is_rejected_without_running_command(self, mock_popen):
        invalid_requests = (
            {'domain': 'example.com; whoami', 'os': 'linux'},
            {'domain': 'example.com', 'os': 'unsupported'},
        )
        for data in invalid_requests:
            with self.subTest(data=data):
                response = self.client.post('/cmd_lab3', data)
                self.assertEqual(response.status_code, 400)
        mock_popen.assert_not_called()
