import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class CommandInjectionLabTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='cmd-test', password='test-password')
        self.client.force_login(self.user)
        self.url = reverse('Command Injection Lab')

    @patch('introduction.views.subprocess.Popen')
    def test_valid_domain_uses_fixed_utility_and_argument_list(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b'lookup result', b'')

        for os_selection, expected_command in (
            ('win', ['nslookup', 'example.com']),
            ('linux', ['dig', 'example.com']),
        ):
            with self.subTest(os=os_selection):
                self.client.post(self.url, {'domain': 'https://www.example.com', 'os': os_selection})
                mock_popen.assert_called_with(
                    expected_command,
                    shell=False,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                )

    @patch('introduction.views.subprocess.Popen')
    def test_command_injection_domain_is_rejected(self, mock_popen):
        response = self.client.post(
            self.url,
            {'domain': 'example.com; whoami', 'os': 'linux'},
        )

        self.assertEqual(response.status_code, 200)
        mock_popen.assert_not_called()
