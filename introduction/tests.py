import subprocess
from types import SimpleNamespace
from unittest.mock import patch

from django.http import HttpResponse
from django.test import RequestFactory, TestCase

from .other_views import cmd_lab3


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def make_request(self, domain):
        request = self.factory.post('/cmd_lab3', {'domain': domain, 'os': 'linux'})
        request.user = SimpleNamespace(is_authenticated=True)
        return request

    @patch('introduction.other_views.render', return_value=HttpResponse())
    @patch('introduction.other_views.subprocess.Popen')
    def test_rejects_malicious_domain(self, popen, render):
        request = self.make_request('example.com; whoami')

        response = cmd_lab3(request)

        self.assertEqual(response.status_code, 200)
        popen.assert_not_called()
        render.assert_called_once_with(request, 'Lab/CMD/cmd_lab.html', {'output': 'Invalid domain'})

    @patch('introduction.other_views.render', return_value=HttpResponse())
    @patch('introduction.other_views.subprocess.Popen')
    def test_passes_valid_domain_as_separate_argument(self, popen, render):
        popen.return_value.communicate.return_value = (b'lookup output', b'')
        request = self.make_request('example.com')

        response = cmd_lab3(request)

        self.assertEqual(response.status_code, 200)
        popen.assert_called_once_with(
            ['dig', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        render.assert_called_once_with(request, 'Lab/CMD/cmd_lab.html', {'output': 'lookup output'})
