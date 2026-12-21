from types import SimpleNamespace
from unittest.mock import patch

from django.http import HttpResponse
from django.test import RequestFactory, TestCase

from . import views


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def post_cmd(self, domain, os_name='linux'):
        request = self.factory.post('/cmd-lab/', {'domain': domain, 'os': os_name})
        request.user = SimpleNamespace(is_authenticated=True)
        return request

    @patch('introduction.views.render', return_value=HttpResponse())
    @patch('introduction.views.subprocess.Popen')
    def test_rejects_shell_syntax_without_running_command(self, popen, render):
        request = self.post_cmd('example.com;whoami')
        response = views.cmd_lab(request)

        popen.assert_not_called()
        render.assert_called_once_with(
            request,
            'Lab/CMD/cmd_lab.html',
            {'output': 'Invalid domain'},
        )
        self.assertEqual(response.status_code, 200)

    @patch('introduction.views.render', return_value=HttpResponse())
    @patch('introduction.views.subprocess.Popen')
    def test_valid_domain_is_passed_as_argument_to_lookup(self, popen, render):
        process = popen.return_value
        process.communicate.return_value = (b'lookup output', b'')
        request = self.post_cmd('example.com', 'win')

        views.cmd_lab(request)

        popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=views.subprocess.PIPE,
            stderr=views.subprocess.PIPE,
        )
