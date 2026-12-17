import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class CmdLabTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username='testuser', password='password')
        self.client.force_login(user)

    @patch('introduction.views.subprocess.Popen')
    def test_cmd_lab_valid_domain_uses_safe_arguments(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b'lookup output', b'')

        self.client.post(reverse('Command Injection Lab'), {
            'domain': 'https://www.example.com',
            'os': 'win',
        })

        mock_popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

    @patch('introduction.views.subprocess.Popen')
    def test_cmd_lab_malformed_domain_is_rejected(self, mock_popen):
        response = self.client.post(reverse('Command Injection Lab'), {
            'domain': 'example.com; whoami',
            'os': 'win',
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid domain')
        mock_popen.assert_not_called()
