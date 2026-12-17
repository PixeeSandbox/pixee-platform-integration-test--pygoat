from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from unittest.mock import patch
import subprocess


class CmdLabTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username='testuser', password='password')
        self.client.force_login(user)

    @patch('introduction.views.subprocess.Popen')
    def test_cmd_lab_rejects_shell_metacharacters(self, mock_popen):
        response = self.client.post(reverse('Command Injection Lab'), {
            'domain': 'example.com; whoami',
            'os': 'win',
        })

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['output'], 'Invalid domain')
        mock_popen.assert_not_called()

    @patch('introduction.views.subprocess.Popen')
    def test_cmd_lab_executes_valid_hostname_safely(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b'lookup result', b'lookup warning')

        response = self.client.post(reverse('Command Injection Lab'), {
            'domain': 'https://www.example.com',
            'os': 'win',
        })

        mock_popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        self.assertEqual(response.context['output'], 'lookup resultlookup warning')
