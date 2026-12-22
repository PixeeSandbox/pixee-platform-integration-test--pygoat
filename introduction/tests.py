import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CmdLabTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='cmd-test', password='password')
        self.client.force_login(self.user)

    @patch('introduction.views.subprocess.Popen')
    def test_rejects_invalid_domain_and_os_without_running_command(self, popen):
        for data in (
            {'domain': 'example.com; touch /tmp/pwned', 'os': 'linux'},
            {'domain': 'example.com', 'os': 'unsupported'},
        ):
            with self.subTest(data=data):
                response = self.client.post('/cmd_lab', data)
                self.assertEqual(response.status_code, 400)

        popen.assert_not_called()

    @patch('introduction.views.subprocess.Popen')
    def test_valid_post_runs_fixed_executable_without_shell(self, popen):
        popen.return_value.communicate.return_value = (b'lookup output', b'')

        response = self.client.post('/cmd_lab', {'domain': 'example.com', 'os': 'win'})

        self.assertEqual(response.status_code, 200)
        popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
