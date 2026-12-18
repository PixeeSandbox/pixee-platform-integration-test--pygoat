from django.test import TestCase
from introduction.views import _is_valid_dns_hostname


class CmdLabHostnameValidationTests(TestCase):
    def test_valid_dns_hostname_is_accepted(self):
        self.assertTrue(_is_valid_dns_hostname('www.example.com'))

    def test_shell_syntax_is_rejected(self):
        self.assertFalse(_is_valid_dns_hostname('example.com; whoami'))
