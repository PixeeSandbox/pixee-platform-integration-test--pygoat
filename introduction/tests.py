import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class CommandInjectionLabTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='testuser', password='testpassword')
        self.client.force_login(self.user)
        self.url = reverse('Command Injection Lab 3')

    @patch('introduction.other_views.subprocess.Popen')
    def test_valid_hostname_uses_argument_list_and_renders_output(self, process_mock):
        process_mock.return_value.communicate.return_value = (b'lookup result', b'lookup warning')

        response = self.client.post(self.url, {
            'domain': 'https://www.example.com',
            'os': 'win',
        })

        process_mock.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        self.assertEqual(response.context['output'], 'lookup resultlookup warning')
        self.assertContains(response, 'lookup resultlookup warning')

    @patch('introduction.other_views.subprocess.Popen')
    def test_hostname_with_shell_metacharacters_is_rejected(self, process_mock):
        response = self.client.post(self.url, {
            'domain': 'example.com; whoami',
            'os': 'linux',
        })

        process_mock.assert_not_called()
        self.assertEqual(response.context['output'], 'Invalid domain. Please enter a valid hostname.')
        self.assertContains(response, 'Invalid domain. Please enter a valid hostname.')
