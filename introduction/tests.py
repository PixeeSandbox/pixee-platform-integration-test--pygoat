import subprocess
from unittest.mock import patch
from types import SimpleNamespace

from django.http import HttpResponse
from django.test import RequestFactory, TestCase

from introduction import views


class CommandInjectionTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    @patch('introduction.views.render', return_value=HttpResponse())
    @patch('introduction.views.subprocess.Popen')
    def test_valid_domain_uses_argument_list_without_shell(self, popen, render):
        popen.return_value.communicate.return_value = (b'lookup output', b'')
        request = self.factory.post('/cmd_lab', {'domain': 'example.com', 'os': 'win'})
        request.user = SimpleNamespace(is_authenticated=True)

        views.cmd_lab(request)

        popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

    @patch('introduction.views.render', return_value=HttpResponse())
    @patch('introduction.views.subprocess.Popen')
    def test_malicious_domain_is_rejected(self, popen, render):
        request = self.factory.post('/cmd_lab', {'domain': 'example.com; whoami', 'os': 'win'})
        request.user = SimpleNamespace(is_authenticated=True)

        views.cmd_lab(request)

        popen.assert_not_called()
        self.assertEqual(render.call_args.args[2], {'output': 'Invalid domain'})
