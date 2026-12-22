import subprocess
from unittest.mock import patch

from django.test import TestCase
from django.contrib.auth.models import User


class CmdLabTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='cmd-lab-user', password='test-password')
        self.client.force_login(self.user)

    @patch('introduction.views.subprocess.Popen')
    def test_valid_domain_is_passed_as_argument_without_shell(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b'lookup result', b'')

        self.client.post('/cmd_lab', {'domain': 'https://www.example.com', 'os': 'unix'})

        mock_popen.assert_called_once_with(
            ['dig', 'example.com'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

    @patch('introduction.views.subprocess.Popen')
    def test_windows_uses_nslookup(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b'lookup result', b'')

        self.client.post('/cmd_lab', {'domain': 'example.com', 'os': 'win'})

        mock_popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

    @patch('introduction.views.subprocess.Popen')
    def test_malformed_domains_are_rejected(self, mock_popen):
        for domain in ('', 'bad..example.com', '-bad.example', 'example.com; whoami', None):
            with self.subTest(domain=domain):
                response = self.client.post('/cmd_lab', {'domain': domain, 'os': 'unix'})
                self.assertEqual(response.status_code, 200)
                mock_popen.assert_not_called()
