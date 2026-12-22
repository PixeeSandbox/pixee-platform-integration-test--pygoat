import subprocess
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import RequestFactory, TestCase

from introduction import views


class CmdLabSecurityTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.user = User(username='test-user')

    def test_cmd_lab_rejects_invalid_hostname_without_launching_process(self):
        for domain in ('example.com; whoami', '-option', ''):
            with self.subTest(domain=domain):
                request = self.factory.post('/cmd-lab/', {'domain': domain, 'os': 'win'})
                request.user = self.user

                with patch('introduction.views.subprocess.Popen') as popen:
                    response = views.cmd_lab(request)

                self.assertEqual(response.status_code, 200)
                popen.assert_not_called()

    def test_cmd_lab_uses_fixed_executable_and_argument_without_shell(self):
        for os_value, executable in (('win', 'nslookup'), ('linux', 'dig')):
            with self.subTest(os=os_value):
                request = self.factory.post('/cmd-lab/', {'domain': 'example.com', 'os': os_value})
                request.user = self.user

                with patch('introduction.views.subprocess.Popen') as popen:
                    popen.return_value.communicate.return_value = (b'lookup result', b'')
                    response = views.cmd_lab(request)

                self.assertEqual(response.status_code, 200)
                popen.assert_called_once_with(
                    [executable, 'example.com'],
                    shell=False,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                )
