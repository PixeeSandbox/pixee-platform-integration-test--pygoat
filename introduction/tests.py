from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from . import views


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def post_cmd_lab(self, domain, operating_system='linux'):
        request = self.factory.post('/cmd_lab/', {'domain': domain, 'os': operating_system})
        request.user = SimpleNamespace(is_authenticated=True)
        return views.cmd_lab(request)

    @patch('introduction.views.subprocess.Popen')
    def test_rejects_domain_with_shell_metacharacters(self, popen):
        self.post_cmd_lab('example.com; touch /tmp/injected')

        popen.assert_not_called()

    @patch('introduction.views.subprocess.Popen')
    def test_passes_valid_hostname_as_argv_without_shell(self, popen):
        popen.return_value.communicate.return_value = (b'lookup output', b'')

        self.post_cmd_lab('example.com')

        popen.assert_called_once_with(
            ['dig', 'example.com'],
            shell=False,
            stdout=views.subprocess.PIPE,
            stderr=views.subprocess.PIPE,
        )
