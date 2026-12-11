from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from . import other_views


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def test_rejects_domain_with_shell_metacharacters(self):
        request = self.factory.post('/cmd_lab3/', {
            'domain': 'example.com; whoami',
            'os': 'linux',
        })
        request.user = SimpleNamespace(is_authenticated=True)

        with patch('introduction.other_views.subprocess.Popen') as process, \
                patch('introduction.other_views.render'):
            other_views.cmd_lab3(request)

        process.assert_not_called()

    def test_invokes_dns_lookup_with_separate_arguments_for_valid_hostname(self):
        request = self.factory.post('/cmd_lab3/', {
            'domain': 'example.com',
            'os': 'win',
        })
        request.user = SimpleNamespace(is_authenticated=True)

        with patch('introduction.other_views.subprocess.Popen') as process, \
                patch('introduction.other_views.render'):
            process.return_value.communicate.return_value = (b'lookup output', b'')
            other_views.cmd_lab3(request)

        process.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=other_views.subprocess.PIPE,
            stderr=other_views.subprocess.PIPE,
        )
