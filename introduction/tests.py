from django.test import TestCase
from django.contrib.auth.models import User
from unittest.mock import patch
import subprocess


class CommandInjectionLabTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="command-test", password="test-password")
        self.client.force_login(self.user)

    @patch('introduction.other_views.subprocess.Popen')
    def test_valid_domain_is_passed_as_argument_without_shell(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b"lookup output", b"")

        response = self.client.post('/cmd_lab3', {
            'domain': 'https://www.example.com',
            'os': 'linux',
        })

        self.assertEqual(response.status_code, 200)
        mock_popen.assert_called_once_with(
            ['dig', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

    @patch('introduction.other_views.subprocess.Popen')
    def test_domain_with_shell_metacharacters_is_rejected(self, mock_popen):
        response = self.client.post('/cmd_lab3', {
            'domain': 'example.com; whoami',
            'os': 'linux',
        })

        self.assertEqual(response.status_code, 400)
        mock_popen.assert_not_called()

    @patch('introduction.other_views.subprocess.Popen')
    def test_missing_domain_is_rejected(self, mock_popen):
        response = self.client.post('/cmd_lab3', {'os': 'linux'})

        self.assertEqual(response.status_code, 400)
        mock_popen.assert_not_called()
