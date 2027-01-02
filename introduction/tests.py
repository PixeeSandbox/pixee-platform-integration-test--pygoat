from types import SimpleNamespace
from unittest.mock import patch

from django.http import HttpResponse
from django.test import RequestFactory, TestCase

from . import views


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    @patch('introduction.views.render', return_value=HttpResponse())
    @patch('introduction.views.subprocess.Popen')
    def test_valid_hostname_is_passed_as_separate_argument(self, mock_popen, mock_render):
        mock_popen.return_value.communicate.return_value = (b'output', b'')
        request = self.factory.post('/cmd_lab', {'domain': 'example.com', 'os': 'unix'})
        request.user = SimpleNamespace(is_authenticated=True)

        views.cmd_lab(request)

        mock_popen.assert_called_once_with(
            ['dig', 'example.com'],
            shell=False,
            stdout=views.subprocess.PIPE,
            stderr=views.subprocess.PIPE,
        )

    @patch('introduction.views.render', return_value=HttpResponse())
    @patch('introduction.views.subprocess.Popen')
    def test_shell_metacharacters_are_rejected(self, mock_popen, mock_render):
        request = self.factory.post('/cmd_lab', {'domain': 'example.com;whoami', 'os': 'unix'})
        request.user = SimpleNamespace(is_authenticated=True)

        views.cmd_lab(request)

        mock_popen.assert_not_called()
        mock_render.assert_called_once_with(
            request, 'Lab/CMD/cmd_lab.html', {'output': 'Invalid domain'}
        )
