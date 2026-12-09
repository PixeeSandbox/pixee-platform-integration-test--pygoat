from types import SimpleNamespace
from unittest.mock import patch

from django.http import HttpResponse
from django.test import RequestFactory, TestCase

from . import views


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def post_cmd_lab(self, data):
        request = self.factory.post('/cmd_lab', data)
        request.user = SimpleNamespace(is_authenticated=True)
        return views.cmd_lab(request)

    @patch('introduction.views.subprocess.Popen')
    @patch('introduction.views.render', return_value=HttpResponse())
    def test_cmd_lab_rejects_shell_metacharacters(self, mock_render, mock_popen):
        self.post_cmd_lab({'domain': 'example.com; touch /tmp/pwned', 'os': 'win'})

        mock_popen.assert_not_called()
        self.assertEqual(mock_render.call_args.args[2]['output'], 'Invalid domain')

    @patch('introduction.views.subprocess.Popen')
    @patch('introduction.views.render', return_value=HttpResponse())
    def test_cmd_lab_passes_hostname_as_separate_argument(self, mock_render, mock_popen):
        mock_popen.return_value.communicate.return_value = (b'lookup result', b'')

        self.post_cmd_lab({'domain': 'example.com', 'os': 'linux'})

        mock_popen.assert_called_once_with(
            ['dig', 'example.com'],
            shell=False,
            stdout=views.subprocess.PIPE,
            stderr=views.subprocess.PIPE,
        )
