from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from introduction import views


class CmdLabTests(TestCase):
    def setUp(self):
        self.request_factory = RequestFactory()

    def post_cmd_lab(self, data):
        request = self.request_factory.post('/cmd_lab', data)
        request.user = SimpleNamespace(is_authenticated=True)
        return views.cmd_lab(request)

    @patch('introduction.views.render')
    @patch('introduction.views.subprocess.Popen')
    def test_shell_syntax_domain_is_rejected(self, mock_popen, mock_render):
        self.post_cmd_lab({'domain': 'example.com; whoami', 'os': 'win'})

        mock_popen.assert_not_called()
        self.assertEqual(mock_render.call_args.args[2], {'output': 'Invalid domain'})

    @patch('introduction.views.render')
    @patch('introduction.views.subprocess.Popen')
    def test_valid_hostname_uses_fixed_executable_without_shell(self, mock_popen, mock_render):
        mock_popen.return_value.communicate.return_value = (b'lookup output', b'')

        self.post_cmd_lab({'domain': 'https://www.example.com', 'os': 'win'})

        mock_popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=views.subprocess.PIPE,
            stderr=views.subprocess.PIPE)
