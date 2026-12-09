from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class CommandInjectionLabTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username='cmd-test', password='test-password')
        self.client.force_login(user)
        self.url = reverse('Command Injection Lab')

    @patch('introduction.views.subprocess.Popen')
    def test_rejects_shell_metacharacters_without_starting_process(self, popen):
        response = self.client.post(self.url, {'domain': 'example.com; whoami', 'os': 'linux'})

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()

    @patch('introduction.views.subprocess.Popen')
    def test_rejects_unsupported_os_without_starting_process(self, popen):
        response = self.client.post(self.url, {'domain': 'example.com', 'os': 'mac'})

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()

    @patch('introduction.views.subprocess.Popen')
    def test_rejects_missing_or_malformed_domain_without_starting_process(self, popen):
        for domain in ('', 'bad..example.com'):
            with self.subTest(domain=domain):
                response = self.client.post(self.url, {'domain': domain, 'os': 'win'})
                self.assertEqual(response.status_code, 400)

        popen.assert_not_called()
