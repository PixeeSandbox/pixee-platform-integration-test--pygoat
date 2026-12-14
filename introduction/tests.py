from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from introduction.views import cmd_lab


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def post_cmd_lab(self, domain):
        request = self.factory.post('/cmd_lab/', {'domain': domain})
        request.user = SimpleNamespace(is_authenticated=True)
        return cmd_lab(request)

    @patch('introduction.views.subprocess.Popen')
    def test_rejects_malformed_domain_without_starting_subprocess(self, popen):
        self.post_cmd_lab('example.com; whoami')

        popen.assert_not_called()

    @patch('introduction.views.subprocess.Popen')
    def test_valid_domain_is_passed_as_argument_without_shell(self, popen):
        popen.return_value.communicate.return_value = (b'lookup result', b'')

        self.post_cmd_lab('example.com')

        command = popen.call_args.args[0]
        self.assertEqual(command, ['dig', 'example.com'])
        self.assertFalse(popen.call_args.kwargs['shell'])
