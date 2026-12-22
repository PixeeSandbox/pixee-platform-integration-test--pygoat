from unittest.mock import patch
import subprocess

from django.contrib.auth import get_user_model
from django.test import TestCase


class CmdLabCommandExecutionTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username='cmd-lab-user', password='password')
        self.client.force_login(user)

    @patch('introduction.views.subprocess.Popen')
    def test_cmd_lab_valid_hostname_uses_fixed_executable(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b'lookup output', b'')

        self.client.post('/cmd_lab', {'domain': 'example.com', 'os': 'linux'})

        mock_popen.assert_called_once_with(
            ['dig', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

    @patch('introduction.views.subprocess.Popen')
    def test_cmd_lab_hostile_hostname_is_rejected(self, mock_popen):
        response = self.client.post('/cmd_lab', {'domain': 'example.com; whoami', 'os': 'linux'})

        self.assertContains(response, 'Invalid input')
        mock_popen.assert_not_called()

    @patch('introduction.views.subprocess.Popen')
    def test_cmd_lab_unsupported_os_is_rejected(self, mock_popen):
        response = self.client.post('/cmd_lab', {'domain': 'example.com', 'os': 'mac'})

        self.assertContains(response, 'Invalid input')
        mock_popen.assert_not_called()
