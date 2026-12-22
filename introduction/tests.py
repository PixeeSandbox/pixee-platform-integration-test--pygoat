import subprocess
from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from .views import cmd_lab


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def post_as_authenticated_user(self, data):
        request = self.factory.post('/cmd_lab/', data)
        request.user = SimpleNamespace(is_authenticated=True)
        return cmd_lab(request)

    @patch('introduction.views.subprocess.Popen')
    def test_valid_hostname_is_passed_as_separate_argument(self, popen):
        popen.return_value.communicate.return_value = (b'lookup output', b'')

        self.post_as_authenticated_user({'domain': 'www.example.com', 'os': 'win'})

        popen.assert_called_once_with(
            ['nslookup', 'www.example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

    @patch('introduction.views.subprocess.Popen')
    def test_shell_injection_payload_is_rejected(self, popen):
        self.post_as_authenticated_user({'domain': 'example.com; whoami', 'os': 'win'})

        popen.assert_not_called()
