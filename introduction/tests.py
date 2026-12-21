import subprocess
from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from .other_views import cmd_lab3


class CmdLab3SecurityTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def _post(self, domain, os_value='win'):
        request = self.factory.post('/cmd_lab3', {'domain': domain, 'os': os_value})
        request.user = SimpleNamespace(is_authenticated=True)
        return request

    @patch('introduction.other_views.subprocess.Popen')
    def test_rejects_domain_with_shell_metacharacters(self, popen):
        response = cmd_lab3(self._post('example.com; touch /tmp/injected'))

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()

    @patch('introduction.other_views.subprocess.Popen')
    def test_rejects_unsupported_os(self, popen):
        response = cmd_lab3(self._post('example.com', 'other'))

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()

    @patch('introduction.other_views.subprocess.Popen')
    def test_valid_domain_uses_allowlisted_executable_without_shell(self, popen):
        process = popen.return_value
        process.communicate.return_value = (b'lookup output', b'lookup error')

        response = cmd_lab3(self._post('example.com', 'win'))

        popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'lookup outputlookup error')
