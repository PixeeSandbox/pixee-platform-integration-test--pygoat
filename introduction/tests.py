from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase
from django.http import HttpResponseBadRequest

from introduction import other_views


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def post_request(self, domain, os='win'):
        request = self.factory.post('/cmd_lab3', {'domain': domain, 'os': os})
        request.user = SimpleNamespace(is_authenticated=True)
        return request

    @patch('introduction.other_views.subprocess.Popen')
    def test_rejects_shell_syntax_without_starting_subprocess(self, popen):
        request = self.post_request('example.com; touch /tmp/pwned')

        response = other_views.cmd_lab3(request)

        self.assertIsInstance(response, HttpResponseBadRequest)
        popen.assert_not_called()

    @patch('introduction.other_views.render', return_value='rendered')
    @patch('introduction.other_views.subprocess.Popen')
    def test_valid_hostname_uses_fixed_executable_without_shell(self, popen, render):
        popen.return_value.communicate.return_value = (b'answer', b'')
        request = self.post_request('www.example.com', os='win')

        response = other_views.cmd_lab3(request)

        self.assertEqual(response, 'rendered')
        popen.assert_called_once_with(
            ['nslookup', 'www.example.com'],
            shell=False,
            stdout=other_views.subprocess.PIPE,
            stderr=other_views.subprocess.PIPE,
        )
        render.assert_called_once()
