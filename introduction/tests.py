from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from . import other_views


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def post_request(self, domain):
        request = self.factory.post('/cmd_lab3', {'domain': domain, 'os': 'linux'})
        request.user = SimpleNamespace(is_authenticated=True)
        return request

    @patch('introduction.other_views.render')
    @patch('introduction.other_views.subprocess.Popen')
    def test_rejects_shell_injection(self, popen, render):
        other_views.cmd_lab3(self.post_request('example.com; touch /tmp/injected'))

        popen.assert_not_called()
        render.assert_called_once()

    @patch('introduction.other_views.render')
    @patch('introduction.other_views.subprocess.Popen')
    def test_runs_lookup_with_safe_argument_list(self, popen, render):
        popen.return_value.communicate.return_value = (b'lookup output', b'')

        other_views.cmd_lab3(self.post_request('example.com'))

        popen.assert_called_once_with(
            ['dig', 'example.com'],
            shell=False,
            stdout=other_views.subprocess.PIPE,
            stderr=other_views.subprocess.PIPE,
        )
        render.assert_called_once()
