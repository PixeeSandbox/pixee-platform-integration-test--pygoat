import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CommandLab3Tests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='testuser', password='testpass')
        self.client.force_login(self.user)

    @patch('introduction.other_views.subprocess.Popen')
    def test_command_lab3_win_uses_nslookup_without_shell(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b'output', b'')

        self.client.post('/cmd_lab3', {'domain': 'https://www.example.com', 'os': 'win'})

        mock_popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

    @patch('introduction.other_views.subprocess.Popen')
    def test_command_lab3_linux_uses_dig_without_shell(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b'output', b'')

        self.client.post('/cmd_lab3', {'domain': 'example.com', 'os': 'linux'})

        mock_popen.assert_called_once_with(
            ['dig', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

    @patch('introduction.other_views.subprocess.Popen')
    def test_command_lab3_rejects_shell_metacharacters(self, mock_popen):
        response = self.client.post('/cmd_lab3', {'domain': 'example.com; id', 'os': 'linux'})

        self.assertEqual(response.context['output'], 'Something went wrong')
        mock_popen.assert_not_called()

    @patch('introduction.other_views.subprocess.Popen')
    def test_command_lab3_rejects_unsupported_os(self, mock_popen):
        response = self.client.post('/cmd_lab3', {'domain': 'example.com', 'os': 'mac'})

        self.assertEqual(response.context['output'], 'Something went wrong')
        mock_popen.assert_not_called()
