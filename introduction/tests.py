import subprocess
from types import SimpleNamespace
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CommandInjectionTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username='cmd-test', password='test-password')
        self.client.force_login(user)

    @patch('introduction.views.subprocess.run')
    def test_valid_domains_use_fixed_executables_without_a_shell(self, mock_run):
        mock_run.return_value = SimpleNamespace(stdout='lookup output', stderr='lookup error')

        for os_selector, executable in (('win', 'nslookup'), ('linux', 'dig')):
            with self.subTest(os=os_selector):
                response = self.client.post('/cmd_lab', {
                    'domain': 'https://www.example.com',
                    'os': os_selector,
                })

                self.assertEqual(response.status_code, 200)
                self.assertIn(b'lookup outputlookup error', response.content)
                mock_run.assert_called_with(
                    [executable, 'example.com'],
                    shell=False,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                )

    @patch('introduction.views.subprocess.run')
    def test_malicious_domain_is_rejected_without_running_a_command(self, mock_run):
        response = self.client.post('/cmd_lab', {
            'domain': 'example.com; whoami',
            'os': 'linux',
        })

        self.assertEqual(response.status_code, 400)
        mock_run.assert_not_called()
