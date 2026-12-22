from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from introduction import views


class CmdLabSecurityTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def post_cmd_lab(self, domain, os='linux'):
        request = self.factory.post('/cmd_lab', {'domain': domain, 'os': os})
        request.user = SimpleNamespace(is_authenticated=True)
        return views.cmd_lab(request)

    @patch('introduction.views.subprocess.Popen')
    @patch('introduction.views.render')
    def test_rejects_shell_metacharacters_without_starting_process(self, render, popen):
        self.post_cmd_lab('example.com; touch /tmp/injected')

        popen.assert_not_called()
        render.assert_called_once()
        self.assertEqual(render.call_args[0][2], {'output': 'Something went wrong'})

    @patch('introduction.views.subprocess.Popen')
    @patch('introduction.views.render')
    def test_valid_hostname_uses_safe_selected_executable(self, render, popen):
        popen.return_value.communicate.return_value = (b'lookup output', b'')

        self.post_cmd_lab('www.example.com', os='win')

        popen.assert_called_once()
        args, kwargs = popen.call_args
        self.assertEqual(args[0], ['nslookup', 'www.example.com'])
        self.assertIsNot(kwargs.get('shell', False), True)
        self.assertEqual(render.call_args[0][2], {'output': 'lookup output'})
