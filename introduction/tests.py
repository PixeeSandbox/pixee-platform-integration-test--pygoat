import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CommandInjectionTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='cmd-test', password='test-password')
        self.client.force_login(self.user)

    @patch('introduction.other_views.subprocess.Popen')
    def test_shell_metacharacters_are_rejected(self, popen):
        response = self.client.post('/cmd_lab3', {
            'domain': 'example.com; touch /tmp/pwned',
            'os': 'linux',
        })

        self.assertEqual(response.status_code, 200)
        popen.assert_not_called()

    @patch('introduction.other_views.subprocess.Popen')
    def test_valid_hostname_is_passed_as_separate_argument(self, popen):
        popen.return_value.communicate.return_value = (b'', b'')
        response = self.client.post('/cmd_lab3', {
            'domain': 'www.example.com',
            'os': 'linux',
        })

        self.assertEqual(response.status_code, 200)
        popen.assert_called_once_with(
            ['dig', 'www.example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
