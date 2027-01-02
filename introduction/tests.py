import subprocess
from django.test import TestCase
from django.contrib.auth import get_user_model
from unittest.mock import patch


class CommandLabTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username='command_lab_user', password='test-password')
        self.client.force_login(user)

    @patch('introduction.other_views.subprocess.Popen')
    def test_rejects_command_injection_payload(self, mock_popen):
        response = self.client.post('/cmd_lab3', {
            'domain': 'example.com; touch /tmp/injected',
            'os': 'linux',
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid domain')
        mock_popen.assert_not_called()

    @patch('introduction.other_views.subprocess.Popen')
    def test_valid_hostname_uses_safe_argument_list(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b'lookup result', b'')

        response = self.client.post('/cmd_lab3', {
            'domain': 'www.example.com',
            'os': 'win',
        })

        self.assertEqual(response.status_code, 200)
        mock_popen.assert_called_once_with(
            ['nslookup', 'www.example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
