from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from introduction import views


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def post_cmd_lab(self, domain, os='linux'):
        request = self.factory.post('/cmd-lab/', {'domain': domain, 'os': os})
        request.user = SimpleNamespace(is_authenticated=True)
        return views.cmd_lab(request)

    @patch('introduction.views.subprocess.Popen')
    def test_valid_domain_uses_fixed_executable_and_argument_list(self, popen):
        process = popen.return_value
        process.communicate.return_value = (b'lookup result', b'')

        self.post_cmd_lab('example.com', 'win')

        popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=views.subprocess.PIPE,
            stderr=views.subprocess.PIPE,
        )
        process.communicate.assert_called_once_with()

    @patch('introduction.views.subprocess.Popen')
    def test_injection_shaped_domain_is_rejected(self, popen):
        self.post_cmd_lab('example.com; whoami')

        popen.assert_not_called()
