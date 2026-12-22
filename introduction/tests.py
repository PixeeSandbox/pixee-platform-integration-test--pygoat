from unittest.mock import patch
from types import SimpleNamespace

from django.test import RequestFactory, TestCase

from introduction import other_views


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def post_cmd(self, domain, os_name='win'):
        request = self.factory.post('/cmd_lab3', {'domain': domain, 'os': os_name})
        request.user = SimpleNamespace(is_authenticated=True)
        return other_views.cmd_lab3(request)

    @patch('introduction.other_views.subprocess.Popen')
    def test_valid_hostname_uses_argument_list_without_shell(self, popen):
        popen.return_value.communicate.return_value = (b'lookup output', b'')

        self.post_cmd('https://www.example.com')

        popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=other_views.subprocess.PIPE,
            stderr=other_views.subprocess.PIPE,
        )

    @patch('introduction.other_views.subprocess.Popen')
    def test_invalid_hostname_is_rejected_without_launching_subprocess(self, popen):
        response = self.post_cmd('example.com; whoami')

        popen.assert_not_called()
        self.assertContains(response, 'Invalid domain')
