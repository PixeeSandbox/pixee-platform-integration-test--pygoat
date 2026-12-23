import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import RequestFactory, TestCase

from .views import cmd_lab


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def authenticated_post(self, data):
        request = self.factory.post('/cmd_lab/', data)
        request.user = get_user_model()()
        return request

    @patch('introduction.views.subprocess.Popen')
    def test_rejects_command_injection(self, popen):
        request = self.authenticated_post({'domain': 'example.com; whoami'})

        response = cmd_lab(request)

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()

    @patch('introduction.views.render')
    @patch('introduction.views.subprocess.Popen')
    def test_valid_hostname_uses_fixed_argv_without_shell(self, popen, render):
        popen.return_value.communicate.return_value = (b'lookup result', b'')
        request = self.authenticated_post({'domain': 'https://www.example.com', 'os': 'linux'})

        cmd_lab(request)

        popen.assert_called_once_with(
            ['dig', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
