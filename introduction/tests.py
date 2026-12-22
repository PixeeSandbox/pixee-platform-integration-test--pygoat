from django.test import TestCase
from django.contrib.auth import get_user_model
from django.http import HttpResponseBadRequest
import subprocess
from unittest.mock import patch


class CmdLabTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username='cmd-test', password='test-password')
        self.client.force_login(user)

    @patch('introduction.views.subprocess.Popen')
    def test_rejects_shell_injection_in_hostname(self, popen):
        response = self.client.post('/cmd_lab', {
            'domain': 'example.com; touch /tmp/injected',
            'os': 'linux',
        })

        self.assertEqual(response.status_code, HttpResponseBadRequest.status_code)
        popen.assert_not_called()

    @patch('introduction.views.subprocess.Popen')
    def test_valid_hostname_uses_fixed_command_arguments(self, popen):
        process = popen.return_value
        process.communicate.return_value = (b'lookup output', b'lookup warning')

        response = self.client.post('/cmd_lab', {
            'domain': 'https://www.example.com',
            'os': 'linux',
        })

        popen.assert_called_once_with(
            ['dig', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'lookup outputlookup warning')
