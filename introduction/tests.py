from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from introduction import other_views


class CommandLookupTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def post_lookup(self, domain, os='win'):
        request = self.factory.post('/cmd_lab3', {'domain': domain, 'os': os})
        request.user = SimpleNamespace(is_authenticated=True)
        return request

    @patch('introduction.other_views.render')
    @patch('introduction.other_views.subprocess.Popen')
    def test_invalid_domain_is_rejected_without_starting_process(self, popen, render):
        for domain in ('example.com; whoami', 'bad..example'):
            with self.subTest(domain=domain):
                other_views.cmd_lab3(self.post_lookup(domain))

        popen.assert_not_called()

    @patch('introduction.other_views.render')
    @patch('introduction.other_views.subprocess.Popen')
    def test_valid_domain_uses_lookup_arguments_without_shell(self, popen, render):
        process = popen.return_value
        process.communicate.return_value = (b'lookup output', b'')

        other_views.cmd_lab3(self.post_lookup('www.example.com', os='win'))

        popen.assert_called_once_with(
            ['nslookup', 'www.example.com'],
            shell=False,
            stdout=other_views.subprocess.PIPE,
            stderr=other_views.subprocess.PIPE,
        )
