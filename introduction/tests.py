from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from . import other_views


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    @patch('introduction.other_views.subprocess.Popen')
    @patch('introduction.other_views.render')
    def test_rejects_shell_metacharacters_without_starting_subprocess(self, render, popen):
        request = self.factory.post('/cmd_lab3/', {'domain': 'example.com;whoami', 'os': 'win'})
        request.user = SimpleNamespace(is_authenticated=True)

        response = other_views.cmd_lab3(request)

        popen.assert_not_called()
        render.assert_called_once_with(request, 'Lab/CMD/cmd_lab.html', {'output': 'Invalid domain'})
        self.assertEqual(response, render.return_value)

    @patch('introduction.other_views.subprocess.Popen')
    @patch('introduction.other_views.render')
    def test_passes_valid_hostname_as_argument_without_shell(self, render, popen):
        popen.return_value.communicate.return_value = (b'address', b'')
        request = self.factory.post('/cmd_lab3/', {'domain': 'www.example-site.com', 'os': 'win'})
        request.user = SimpleNamespace(is_authenticated=True)

        other_views.cmd_lab3(request)

        popen.assert_called_once_with(
            ['nslookup', 'www.example-site.com'],
            shell=False,
            stdout=other_views.subprocess.PIPE,
            stderr=other_views.subprocess.PIPE,
        )
        render.assert_called_once_with(request, 'Lab/CMD/cmd_lab.html', {'output': 'address'})
