import subprocess
from types import SimpleNamespace
from unittest.mock import patch

from django.http import HttpResponse
from django.test import RequestFactory, TestCase
from introduction.other_views import cmd_lab3


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def post(self, data):
        request = self.factory.post('/cmd/', data)
        request.user = SimpleNamespace(is_authenticated=True)
        return request

    @patch('introduction.other_views.subprocess.Popen')
    def test_rejects_shell_injection_payload(self, popen):
        response = cmd_lab3(self.post({'domain': 'example.com; whoami', 'os': 'linux'}))

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()

    @patch('introduction.other_views.render', return_value=HttpResponse(''))
    @patch('introduction.other_views.subprocess.Popen')
    def test_looks_up_valid_hostname_without_a_shell(self, popen, render):
        popen.return_value.communicate.return_value = (b'lookup output', b'')

        cmd_lab3(self.post({'domain': 'example.com', 'os': 'linux'}))

        popen.assert_called_once_with(
            ['dig', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
