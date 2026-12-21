from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from . import views


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def post_cmd_lab(self, data):
        request = self.factory.post('/cmd_lab', data)
        request.user = SimpleNamespace(is_authenticated=True)
        return views.cmd_lab(request)

    @patch('introduction.views.subprocess.Popen')
    def test_rejects_shell_injection_domain_without_process(self, popen):
        response = self.post_cmd_lab({'domain': 'example.com; touch /tmp/injected', 'os': 'linux'})

        popen.assert_not_called()
        self.assertEqual(response.status_code, 200)

    @patch('introduction.views.subprocess.Popen')
    def test_invokes_fixed_executable_with_hostname_argv(self, popen):
        popen.return_value.communicate.return_value = (b'lookup result', b'')

        response = self.post_cmd_lab({'domain': 'www.example.com', 'os': 'win'})

        popen.assert_called_once_with(
            ['nslookup', 'www.example.com'],
            shell=False,
            stdout=views.subprocess.PIPE,
            stderr=views.subprocess.PIPE,
        )
        self.assertEqual(response.status_code, 200)
