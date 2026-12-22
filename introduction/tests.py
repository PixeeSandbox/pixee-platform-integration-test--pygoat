from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from introduction import views


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def _post_cmd_lab(self, domain, os_name='win'):
        request = self.factory.post('/cmd-lab/', {'domain': domain, 'os': os_name})
        request.user = SimpleNamespace(is_authenticated=True)
        return request

    @patch('introduction.views.render')
    @patch('introduction.views.subprocess.Popen')
    def test_cmd_lab_rejects_shell_metacharacters(self, popen, render):
        request = self._post_cmd_lab('example.com; touch /tmp/injected')

        views.cmd_lab(request)

        popen.assert_not_called()
        self.assertEqual(render.call_args.args[2]['output'], 'Invalid domain')

    @patch('introduction.views.render')
    @patch('introduction.views.subprocess.Popen')
    def test_cmd_lab_passes_valid_hostname_as_argument(self, popen, render):
        process = popen.return_value
        process.communicate.return_value = (b'answer', b'')
        request = self._post_cmd_lab('www.example.com', 'win')

        views.cmd_lab(request)

        popen.assert_called_once_with(
            ['nslookup', 'www.example.com'],
            stdout=views.subprocess.PIPE,
            stderr=views.subprocess.PIPE,
        )
        process.communicate.assert_called_once_with()
