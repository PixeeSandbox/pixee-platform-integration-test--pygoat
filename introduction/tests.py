from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase

from introduction import other_views


class CommandInjectionLabTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username='testuser', password='testpass')
        self.client.force_login(user)

    @patch.object(other_views.subprocess, 'Popen')
    def test_cmd_lab3_rejects_malicious_hostname(self, popen):
        response = self.client.post('/cmd_lab3', {
            'domain': 'example.com; touch /tmp/pwned',
            'os': 'win',
        })

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()

    @patch.object(other_views.subprocess, 'Popen')
    def test_cmd_lab3_passes_valid_hostname_as_argument(self, popen):
        popen.return_value.communicate.return_value = (b'lookup output', b'')

        response = self.client.post('/cmd_lab3', {
            'domain': 'https://www.example.com',
            'os': 'win',
        })

        self.assertEqual(response.status_code, 200)
        popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=other_views.subprocess.PIPE,
            stderr=other_views.subprocess.PIPE,
        )
