from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from introduction import other_views


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def _post_request(self, domain, os='linux'):
        request = self.factory.post('/cmd_lab3/', {'domain': domain, 'os': os})
        request.user = SimpleNamespace(is_authenticated=True)
        return request

    @patch('introduction.other_views.render')
    @patch('introduction.other_views.subprocess.Popen')
    def test_valid_hostname_uses_argv_without_shell(self, popen, render):
        popen.return_value.communicate.return_value = (b'answer', b'')
        request = self._post_request('example.com', 'win')

        other_views.cmd_lab3(request)

        popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=other_views.subprocess.PIPE,
            stderr=other_views.subprocess.PIPE,
        )

    @patch('introduction.other_views.render')
    @patch('introduction.other_views.subprocess.Popen')
    def test_shell_metacharacters_are_rejected(self, popen, render):
        request = self._post_request('example.com; whoami')

        other_views.cmd_lab3(request)

        popen.assert_not_called()
        render.assert_called_once_with(
            request, 'Lab/CMD/cmd_lab.html', {'output': 'Invalid domain'}
        )
