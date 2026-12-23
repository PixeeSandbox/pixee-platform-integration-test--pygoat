import subprocess
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='cmd-test', password='password')
        self.client.force_login(self.user)

    @patch('introduction.other_views.subprocess.Popen')
    def test_rejects_domain_with_command_metacharacters(self, popen):
        response = self.client.post('/cmd_lab3', {
            'domain': 'example.com; whoami',
            'os': 'win',
        })

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()

    @patch('introduction.other_views.subprocess.Popen')
    def test_valid_domain_is_passed_as_argument_without_shell(self, popen):
        process = popen.return_value
        process.communicate.return_value = (b'lookup result', b'')

        for os_name, utility in [('win', 'nslookup'), ('linux', 'dig')]:
            with self.subTest(os=os_name):
                response = self.client.post('/cmd_lab3', {
                    'domain': 'www.example.com',
                    'os': os_name,
                })

                self.assertEqual(response.status_code, 200)
                popen.assert_called_with(
                    [utility, 'www.example.com'],
                    shell=False,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                )
