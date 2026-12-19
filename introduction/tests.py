from types import SimpleNamespace
from unittest.mock import Mock, patch
import subprocess

from django.test import RequestFactory, TestCase

from . import views


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def test_rejects_shell_syntax_without_running_process(self):
        request = self.factory.post('/cmd_lab', {'domain': 'example.com; id', 'os': 'win'})
        request.user = SimpleNamespace(is_authenticated=True)

        with patch('introduction.views.subprocess.Popen') as popen, \
                patch('introduction.views.render') as render:
            views.cmd_lab(request)

        popen.assert_not_called()
        self.assertEqual(render.call_args[0][2]['output'], 'Invalid domain')

    def test_valid_hostname_uses_selected_executable_without_a_shell(self):
        for os_choice, executable in (('win', 'nslookup'), ('linux', 'dig')):
            with self.subTest(os=os_choice):
                request = self.factory.post('/cmd_lab', {'domain': 'example.com', 'os': os_choice})
                request.user = SimpleNamespace(is_authenticated=True)
                process = Mock()
                process.communicate.return_value = (b'lookup output', b'')

                with patch('introduction.views.subprocess.Popen', return_value=process) as popen, \
                        patch('introduction.views.render'):
                    views.cmd_lab(request)

                popen.assert_called_once_with(
                    [executable, 'example.com'],
                    shell=False,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE)
