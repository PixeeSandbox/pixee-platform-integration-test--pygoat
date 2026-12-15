import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class CmdLab3Tests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username='cmd-user', password='test-password')
        self.client.force_login(user)
        self.url = reverse('Command Injection Lab 3')

    @patch('introduction.other_views.subprocess.Popen')
    def test_cmd_lab3_valid_domain_invokes_lookup(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b'lookup output', b'lookup error')

        response = self.client.post(self.url, {'domain': 'https://www.example.com', 'os': 'win'})

        mock_popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['output'], 'lookup outputlookup error')
        self.assertContains(response, 'lookup outputlookup error')

    @patch('introduction.other_views.subprocess.Popen')
    def test_cmd_lab3_invalid_domain_rejects_shell_metacharacters(self, mock_popen):
        response = self.client.post(self.url, {'domain': 'example.com; whoami', 'os': 'win'})

        mock_popen.assert_not_called()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['output'], 'Invalid domain')
        self.assertContains(response, 'Invalid domain')
