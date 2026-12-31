from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.request_factory = RequestFactory()

    def test_cmd_lab3_rejects_shell_injection(self):
        from introduction.other_views import cmd_lab3

        request = self.request_factory.post('/cmd_lab3', {
            'domain': 'example.com; whoami',
            'os': 'linux',
        })
        request.user = SimpleNamespace(is_authenticated=True)

        with patch('introduction.other_views.subprocess.Popen') as process, patch('introduction.other_views.render') as render:
            cmd_lab3(request)

        process.assert_not_called()
        self.assertEqual(render.call_args[0][2]['output'], 'Invalid domain')

    def test_cmd_lab3_passes_valid_hostname_as_arguments(self):
        from introduction.other_views import cmd_lab3

        request = self.request_factory.post('/cmd_lab3', {
            'domain': 'example.com',
            'os': 'linux',
        })
        request.user = SimpleNamespace(is_authenticated=True)
        with patch('introduction.other_views.subprocess.Popen') as process, patch('introduction.other_views.render'):
            process.return_value.communicate.return_value = (b'lookup output', b'')
            cmd_lab3(request)

        process.assert_called_once()
        self.assertEqual(process.call_args[0][0], ['dig', 'example.com'])
        self.assertFalse(process.call_args[1]['shell'])
