from unittest.mock import patch
from types import SimpleNamespace
import subprocess

from django.test import RequestFactory, TestCase

from introduction.other_views import cmd_lab3


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def post(self, domain, os='linux'):
        request = self.factory.post('/cmd/', {'domain': domain, 'os': os})
        request.user = SimpleNamespace(is_authenticated=True)
        return request

    @patch('introduction.other_views.subprocess.Popen')
    def test_rejects_shell_metacharacters(self, popen):
        response = cmd_lab3(self.post('example.com; whoami'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid domain')
        popen.assert_not_called()

    @patch('introduction.other_views.subprocess.Popen')
    def test_valid_hostname_uses_shell_free_argument_list(self, popen):
        popen.return_value.communicate.return_value = (b'lookup output', b'')

        cmd_lab3(self.post('www.example.com', os='win'))

        popen.assert_called_once_with(
            ['nslookup', 'www.example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE)
