import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CommandLabTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username='testuser', password='testpass')
        self.client.force_login(user)

    @patch('introduction.views.subprocess.Popen')
    def test_supported_platforms_use_fixed_executables(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b'lookup output', b'')

        for platform, executable, submitted_domain, hostname in [
            ('win', 'nslookup', 'example.com', 'example.com'),
            ('linux', 'dig', 'example.com', 'example.com'),
            ('linux', 'dig', 'https://www.example.com', 'example.com'),
        ]:
            with self.subTest(platform=platform, submitted_domain=submitted_domain):
                response = self.client.post('/cmd_lab', {'domain': submitted_domain, 'os': platform})

                self.assertEqual(response.status_code, 200)
                mock_popen.assert_called_with(
                    [executable, hostname],
                    shell=False,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                )
                mock_popen.reset_mock()

    @patch('introduction.views.subprocess.Popen')
    def test_invalid_hostnames_are_rejected(self, mock_popen):
        invalid_domains = [
            '', 'example.com; whoami', 'example.com && whoami', 'https://example.com',
            'example.com/path', 'example.com name',
            '-example.com', 'example..com', 'a' * 64 + '.com', 'a' * 254,
        ]

        for domain in invalid_domains:
            with self.subTest(domain=domain):
                response = self.client.post('/cmd_lab', {'domain': domain, 'os': 'linux'})
                self.assertEqual(response.status_code, 400)
                mock_popen.assert_not_called()

    @patch('introduction.views.subprocess.Popen')
    def test_unsupported_platform_is_rejected(self, mock_popen):
        response = self.client.post('/cmd_lab', {'domain': 'example.com', 'os': 'other'})

        self.assertEqual(response.status_code, 400)
        mock_popen.assert_not_called()
