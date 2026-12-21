import subprocess
from types import SimpleNamespace
from unittest.mock import patch

from django.http import HttpResponse
from django.test import RequestFactory, TestCase

from .views import cmd_lab


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.user = SimpleNamespace(is_authenticated=True)

    def test_cmd_lab_rejects_injection_domain(self):
        request = self.factory.post('/cmd-lab/', {'domain': 'example.com; whoami', 'os': 'win'})
        request.user = self.user

        with patch('introduction.views.render', return_value=HttpResponse()) as render, \
                patch('introduction.views.subprocess.Popen') as popen:
            response = cmd_lab(request)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(render.call_args.args[2]['output'], 'Invalid domain')
        popen.assert_not_called()

    def test_cmd_lab_invokes_lookup_with_valid_domain(self):
        request = self.factory.post('/cmd-lab/', {'domain': 'https://www.example.com', 'os': 'win'})
        request.user = self.user
        process = SimpleNamespace(communicate=lambda: (b'lookup output', b''))

        with patch('introduction.views.render', return_value=HttpResponse()) as render, \
                patch('introduction.views.subprocess.Popen', return_value=process) as popen:
            response = cmd_lab(request)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(render.call_args.args[2]['output'], 'lookup output')
        popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
