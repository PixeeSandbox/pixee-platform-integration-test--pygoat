import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CommandLabTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username='command-lab-user', password='test-password')
        self.client.force_login(user)

    @patch('introduction.other_views.subprocess.Popen')
    def test_invalid_domain_is_rejected_without_running_command(self, mock_popen):
        response = self.client.post('/cmd_lab3', {'domain': 'example.com; touch /tmp/injected', 'os': 'linux'})

        self.assertContains(response, 'Invalid domain: enter a valid DNS hostname.')
        mock_popen.assert_not_called()

    @patch('introduction.other_views.subprocess.Popen')
    def test_valid_domain_runs_lookup_without_a_shell(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b'lookup result', b'')

        response = self.client.post('/cmd_lab3', {'domain': 'www.example.com', 'os': 'win'})

        mock_popen.assert_called_once_with(
            ['nslookup', 'www.example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        self.assertContains(response, 'lookup result')
