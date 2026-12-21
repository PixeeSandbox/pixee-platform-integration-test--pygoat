import subprocess
from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from introduction.views import cmd_lab


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def post_cmd_lab(self, domain, os_name='win'):
        request = self.factory.post('/cmd_lab', {'domain': domain, 'os': os_name})
        request.user = SimpleNamespace(is_authenticated=True)
        return cmd_lab(request)

    @patch('introduction.views.subprocess.Popen')
    def test_rejects_domain_with_shell_metacharacters(self, popen):
        response = self.post_cmd_lab('example.com; whoami')

        self.assertEqual(response.status_code, 200)
        popen.assert_not_called()

    @patch('introduction.views.subprocess.Popen')
    def test_valid_hostname_uses_argument_list_without_shell(self, popen):
        popen.return_value.communicate.return_value = (b'lookup result', b'')

        for os_name, executable in (('win', 'nslookup'), ('linux', 'dig')):
            with self.subTest(os=os_name):
                popen.reset_mock()
                popen.return_value.communicate.return_value = (b'lookup result', b'')
                response = self.post_cmd_lab('www.example.com', os_name)

                self.assertEqual(response.status_code, 200)
                popen.assert_called_once_with(
                    [executable, 'www.example.com'],
                    shell=False,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                )
