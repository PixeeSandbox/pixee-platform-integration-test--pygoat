import subprocess
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase


class CommandInjectionLabTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='cmd-test', password='password')
        self.client.force_login(self.user)

    @patch('introduction.other_views.subprocess.Popen')
    def test_rejects_domain_with_shell_metacharacters(self, mock_popen):
        response = self.client.post('/cmd_lab3', {'domain': 'example.com; whoami', 'os': 'win'})

        self.assertEqual(response.status_code, 200)
        mock_popen.assert_not_called()

    @patch('introduction.other_views.subprocess.Popen')
    def test_valid_domain_uses_argument_list_and_platform_executable(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b'lookup output', b'')

        for platform, executable in [('win', 'nslookup'), ('linux', 'dig')]:
            with self.subTest(platform=platform):
                response = self.client.post('/cmd_lab3', {'domain': 'example.com', 'os': platform})

                self.assertEqual(response.status_code, 200)
                mock_popen.assert_called_with(
                    [executable, 'example.com'],
                    shell=False,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                )
