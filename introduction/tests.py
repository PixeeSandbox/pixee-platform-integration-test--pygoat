import subprocess
from unittest.mock import Mock, patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CmdLab3SecurityTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='cmd-test-user', password='test-password')
        self.client.force_login(self.user)

    def test_rejects_shell_metacharacters_in_domain(self):
        with patch('introduction.other_views.subprocess.Popen') as process:
            response = self.client.post('/cmd_lab3', {'domain': 'example.com;id', 'os': 'win'})

        self.assertEqual(response.status_code, 200)
        process.assert_not_called()

    def test_launches_valid_hostname_without_shell(self):
        process = Mock()
        process.communicate.return_value = (b'lookup result', b'')

        with patch('introduction.other_views.subprocess.Popen', return_value=process) as popen:
            response = self.client.post('/cmd_lab3', {'domain': 'example.com', 'os': 'win'})

        self.assertEqual(response.status_code, 200)
        popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            shell=False,
        )
