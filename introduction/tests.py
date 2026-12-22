from unittest.mock import patch

from django.test import RequestFactory, TestCase
from types import SimpleNamespace

from . import views


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def _authenticated_post(self, domain, os):
        request = self.factory.post('/cmd_lab/', {'domain': domain, 'os': os})
        request.user = SimpleNamespace(is_authenticated=True)
        return request

    @patch('introduction.views.subprocess.Popen')
    def test_rejects_hostname_with_shell_metacharacters(self, popen):
        request = self._authenticated_post('example.com; whoami', 'linux')

        response = views.cmd_lab(request)

        self.assertEqual(response.status_code, 200)
        popen.assert_not_called()

    @patch('introduction.views.subprocess.Popen')
    def test_valid_hostname_uses_argument_list_without_shell(self, popen):
        popen.return_value.communicate.return_value = (b'address output', b'')

        for os, executable in (('win', 'nslookup'), ('linux', 'dig')):
            with self.subTest(os=os):
                popen.reset_mock()
                request = self._authenticated_post('https://www.example.com', os)

                views.cmd_lab(request)

                popen.assert_called_once_with(
                    [executable, 'example.com'],
                    shell=False,
                    stdout=views.subprocess.PIPE,
                    stderr=views.subprocess.PIPE,
                )
