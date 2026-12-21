import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class CommandLabTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username='command-test', password='test-password')
        self.client.force_login(user)
        self.url = reverse('Command Injection Lab 3')

    @patch('introduction.other_views.subprocess.Popen')
    def test_rejects_domain_with_shell_metacharacters(self, mock_popen):
        response = self.client.post(self.url, {'domain': 'example.com; touch /tmp/pwned', 'os': 'linux'})

        self.assertContains(response, 'Invalid domain')
        mock_popen.assert_not_called()

    @patch('introduction.other_views.subprocess.Popen')
    def test_valid_domains_use_safe_lookup_arguments(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b'lookup output', b'')

        for operating_system, executable in (('win', 'nslookup'), ('linux', 'dig')):
            with self.subTest(operating_system=operating_system):
                response = self.client.post(self.url, {
                    'domain': 'https://www.example.com',
                    'os': operating_system,
                })

                self.assertContains(response, 'lookup output')
                mock_popen.assert_called_with(
                    [executable, 'example.com'],
                    shell=False,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                )
