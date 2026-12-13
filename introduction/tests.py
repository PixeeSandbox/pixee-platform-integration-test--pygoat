from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from . import other_views


class CommandLookupTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def test_rejects_shell_metacharacters_in_domain(self):
        request = self.factory.post('/cmd_lab3', {'domain': 'example.com; whoami', 'os': 'linux'})
        request.user = SimpleNamespace(is_authenticated=True)

        with patch('introduction.other_views.subprocess.Popen') as popen, patch('introduction.other_views.render') as render:
            response = other_views.cmd_lab3(request)

        popen.assert_not_called()
        render.assert_called_once_with(
            request, 'Lab/CMD/cmd_lab.html', {'output': 'Invalid domain or operating system'})
        self.assertEqual(response, render.return_value)

    def test_passes_valid_hostname_as_shell_free_arguments(self):
        request = self.factory.post('/cmd_lab3', {'domain': 'www.example.com', 'os': 'linux'})
        request.user = SimpleNamespace(is_authenticated=True)
        process = patch('introduction.other_views.subprocess.Popen').start()
        process.return_value.communicate.return_value = (b'lookup output', b'')
        self.addCleanup(patch.stopall)

        with patch('introduction.other_views.render') as render:
            response = other_views.cmd_lab3(request)

        process.assert_called_once_with(
            ['dig', 'www.example.com'], shell=False,
            stdout=other_views.subprocess.PIPE, stderr=other_views.subprocess.PIPE)
        self.assertEqual(response, render.return_value)
