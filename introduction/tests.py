from django.test import TestCase
from django.contrib.auth.models import User
from unittest.mock import patch
import subprocess


class CommandLookupTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='cmd-test', password='password')
        self.client.force_login(self.user)

    @patch('introduction.other_views.subprocess.Popen')
    def test_command_lookup_rejects_shell_metacharacters(self, mock_popen):
        self.client.post('/cmd_lab3', {'domain': 'example.com; id', 'os': 'linux'})

        mock_popen.assert_not_called()

    @patch('introduction.other_views.subprocess.Popen')
    def test_command_lookup_uses_selected_executable_and_domain_arguments(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b'lookup output', b'')

        self.client.post('/cmd_lab3', {'domain': 'example.com', 'os': 'win'})

        mock_popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
