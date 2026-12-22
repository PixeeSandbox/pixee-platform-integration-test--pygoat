import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CommandInjectionTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='cmd-test', password='test-password')
        self.client.force_login(self.user)

    @patch('introduction.views.subprocess.Popen')
    def test_shell_metacharacters_are_rejected(self, popen):
        response = self.client.post('/cmd_lab', {
            'domain': 'example.com; whoami',
            'os': 'linux',
        })

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()

    @patch('introduction.views.subprocess.Popen')
    def test_valid_hostname_uses_fixed_executable_without_shell(self, popen):
        popen.return_value.communicate.return_value = (b'lookup output', b'')

        for os_choice, executable in (('win', 'nslookup'), ('linux', 'dig')):
            with self.subTest(os=os_choice):
                response = self.client.post('/cmd_lab', {
                    'domain': 'www.example.com',
                    'os': os_choice,
                })

                self.assertEqual(response.status_code, 200)
                popen.assert_called_with(
                    [executable, 'www.example.com'],
                    shell=False,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                )
