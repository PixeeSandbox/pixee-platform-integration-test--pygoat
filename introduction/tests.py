import subprocess
from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from .views import cmd_lab


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def test_cmd_lab_rejects_shell_injection(self):
        request = self.factory.post('/cmd_lab/', {'domain': 'example.com; touch /tmp/injected', 'os': 'linux'})
        request.user = SimpleNamespace(is_authenticated=True)

        with patch('introduction.views.subprocess.Popen') as popen:
            response = cmd_lab(request)

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()

    def test_cmd_lab_invokes_lookup_with_argument_list_for_valid_hostname(self):
        request = self.factory.post('/cmd_lab/', {'domain': 'www.example.com', 'os': 'win'})
        request.user = SimpleNamespace(is_authenticated=True)
        process = SimpleNamespace(communicate=lambda: (b'lookup output', b''))

        with patch('introduction.views.subprocess.Popen', return_value=process) as popen:
            response = cmd_lab(request)

        self.assertEqual(response.status_code, 200)
        popen.assert_called_once_with(
            ['nslookup', 'www.example.com'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        self.assertNotIn('shell', popen.call_args.kwargs)
