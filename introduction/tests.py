from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from . import views


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def _post(self, domain, os='win'):
        request = self.factory.post('/cmd_lab', {'domain': domain, 'os': os})
        request.user = SimpleNamespace(is_authenticated=True)
        return request

    @patch('introduction.views.subprocess.Popen')
    @patch('introduction.views.render')
    def test_rejects_hostname_with_shell_metacharacters(self, render, popen):
        request = self._post('example.com; touch /tmp/injected')
        views.cmd_lab(request)

        popen.assert_not_called()
        render.assert_called_once_with(
            request,
            'Lab/CMD/cmd_lab.html',
            {'output': 'Invalid domain'},
        )

    @patch('introduction.views.subprocess.Popen')
    @patch('introduction.views.render')
    def test_invokes_dns_command_with_safe_arguments(self, render, popen):
        popen.return_value.communicate.return_value = (b'answer', b'')
        request = self._post('https://www.example.com')

        views.cmd_lab(request)

        popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=views.subprocess.PIPE,
            stderr=views.subprocess.PIPE,
        )
        render.assert_called_once_with(
            request,
            'Lab/CMD/cmd_lab.html',
            {'output': 'answer'},
        )
