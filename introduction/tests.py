from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from . import other_views


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def post_request(self, domain, os):
        request = self.factory.post('/cmd_lab3', {'domain': domain, 'os': os})
        request.user = SimpleNamespace(is_authenticated=True)
        return request

    @patch('introduction.other_views.subprocess.Popen')
    @patch('introduction.other_views.render')
    def test_rejects_shell_injection(self, mock_render, mock_popen):
        request = self.post_request('example.com; touch /tmp/injected', 'linux')

        other_views.cmd_lab3(request)

        mock_popen.assert_not_called()
        self.assertEqual(mock_render.call_args[0][2]['output'], 'Invalid domain or operating system')

    @patch('introduction.other_views.subprocess.Popen')
    @patch('introduction.other_views.render')
    def test_runs_lookup_without_a_shell(self, mock_render, mock_popen):
        mock_popen.return_value.communicate.return_value = (b'lookup output', b'')
        request = self.post_request('example.com', 'linux')

        other_views.cmd_lab3(request)

        mock_popen.assert_called_once_with(
            ['dig', 'example.com'],
            stdout=other_views.subprocess.PIPE,
            stderr=other_views.subprocess.PIPE,
        )
