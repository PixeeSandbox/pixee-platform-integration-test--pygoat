import subprocess
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase


class CmdLabTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='cmd-lab-user', password='password')
        self.client.force_login(self.user)

    @patch('introduction.views.subprocess.Popen')
    def test_cmd_lab_rejects_shell_injection_domain(self, popen):
        response = self.client.post('/cmd_lab', {
            'domain': 'example.com; touch /tmp/injected',
            'os': 'linux',
        })

        popen.assert_not_called()
        self.assertContains(response, 'Invalid domain or OS', status_code=400)

    @patch('introduction.views.subprocess.Popen')
    def test_cmd_lab_uses_fixed_executable_and_valid_domain(self, popen):
        process = popen.return_value
        process.communicate.return_value = (b'lookup output', b'')

        for os_selector, executable in (('win', 'nslookup'), ('linux', 'dig')):
            with self.subTest(os=os_selector):
                response = self.client.post('/cmd_lab', {
                    'domain': 'https://www.example.com',
                    'os': os_selector,
                })

                self.assertContains(response, 'lookup output')
                popen.assert_called_with(
                    [executable, 'example.com'],
                    shell=False,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                )
