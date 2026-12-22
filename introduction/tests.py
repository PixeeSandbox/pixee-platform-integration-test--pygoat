import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class CmdLabTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.user = user_model.objects.create_user(username='cmd-test-user', password='test-password')
        self.client.force_login(self.user)
        self.url = reverse('Command Injection Lab')

    @patch('introduction.views.subprocess.Popen')
    def test_valid_domains_use_fixed_executable_and_shell_free_arguments(self, popen):
        process = popen.return_value
        process.communicate.return_value = (b'lookup result', b'')

        for os_value, executable in (('win', 'nslookup'), ('linux', 'dig')):
            with self.subTest(os=os_value):
                response = self.client.post(self.url, {
                    'domain': 'https://www.example.com',
                    'os': os_value,
                })

                self.assertEqual(response.status_code, 200)
                popen.assert_called_with(
                    [executable, 'example.com'],
                    shell=False,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                )

    @patch('introduction.views.subprocess.Popen')
    def test_invalid_domains_are_rejected_before_process_execution(self, popen):
        for domain in ('example.com; whoami', '-example.com', 'a..example.com', 'a' * 64 + '.com'):
            with self.subTest(domain=domain):
                response = self.client.post(self.url, {'domain': domain, 'os': 'win'})
                self.assertEqual(response.status_code, 400)
        popen.assert_not_called()

    @patch('introduction.views.subprocess.Popen')
    def test_missing_domain_is_rejected_before_process_execution(self, popen):
        response = self.client.post(self.url, {'os': 'win'})

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()
