from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from . import other_views


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    @patch('introduction.other_views.render')
    @patch('introduction.other_views.subprocess.Popen')
    def test_rejects_hostname_with_shell_metacharacters(self, mock_popen, mock_render):
        request = self.factory.post('/cmd/', {'domain': 'example.test;whoami', 'os': 'win'})
        request.user = SimpleNamespace(is_authenticated=True)

        other_views.cmd_lab3(request)

        mock_popen.assert_not_called()
        mock_render.assert_called_once_with(
            request, 'Lab/CMD/cmd_lab.html', {"output": "Invalid hostname"})

    @patch('introduction.other_views.render')
    @patch('introduction.other_views.subprocess.Popen')
    def test_passes_valid_hostname_as_argument_list(self, mock_popen, mock_render):
        process = mock_popen.return_value
        process.communicate.return_value = (b'lookup result', b'')
        request = self.factory.post('/cmd/', {'domain': 'example.test', 'os': 'win'})
        request.user = SimpleNamespace(is_authenticated=True)

        other_views.cmd_lab3(request)

        mock_popen.assert_called_once_with(
            ['nslookup', 'example.test'],
            shell=False,
            stdout=other_views.subprocess.PIPE,
            stderr=other_views.subprocess.PIPE)
        mock_render.assert_called_once_with(
            request, 'Lab/CMD/cmd_lab.html', {"output": "lookup result"})
