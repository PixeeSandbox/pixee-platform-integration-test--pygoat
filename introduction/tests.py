import subprocess
from types import SimpleNamespace
from unittest.mock import patch

from django.http import HttpResponse
from django.test import RequestFactory, TestCase

from .views import cmd_lab


class CmdLabSecurityTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def post_cmd_lab(self, domain, os='win'):
        request = self.factory.post('/cmd_lab/', {'domain': domain, 'os': os})
        request.user = SimpleNamespace(is_authenticated=True)
        return cmd_lab(request)

    @patch('introduction.views.render', return_value=HttpResponse())
    @patch('introduction.views.subprocess.Popen')
    def test_invalid_domain_is_rejected_without_starting_subprocess(self, popen, render):
        response = self.post_cmd_lab('example.com; whoami')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(render.call_args.args[1], 'Lab/CMD/cmd_lab.html')
        self.assertEqual(render.call_args.args[2], {'output': 'Invalid domain'})
        popen.assert_not_called()

    @patch('introduction.views.render', return_value=HttpResponse())
    @patch('introduction.views.subprocess.Popen')
    def test_valid_domain_is_passed_as_argument_without_shell(self, popen, render):
        process = popen.return_value
        process.communicate.return_value = (b'lookup output', b'')

        self.post_cmd_lab('www.example.com', os='win')

        popen.assert_called_once_with(
            ['nslookup', 'www.example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
