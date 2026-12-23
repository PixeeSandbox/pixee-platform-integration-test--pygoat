from types import SimpleNamespace
from unittest.mock import patch

from django.test import TestCase
from django.test.client import RequestFactory

from . import other_views


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.request_factory = RequestFactory()

    def test_cmd_lab3_rejects_shell_metacharacters(self):
        request = self.request_factory.post('/cmd/', {'domain': 'example.com;id', 'os': 'win'})
        request.user = SimpleNamespace(is_authenticated=True)

        with patch('introduction.other_views.subprocess.Popen') as popen, patch('introduction.other_views.render') as render:
            response = other_views.cmd_lab3(request)

        popen.assert_not_called()
        render.assert_called_once_with(request, 'Lab/CMD/cmd_lab.html', {"output": "Something went wrong"})
        self.assertEqual(response, render.return_value)

    def test_cmd_lab3_passes_valid_hostname_as_arguments(self):
        request = self.request_factory.post('/cmd/', {'domain': 'example.com', 'os': 'win'})
        request.user = SimpleNamespace(is_authenticated=True)
        with patch('introduction.other_views.subprocess.Popen') as popen, patch('introduction.other_views.render') as render:
            popen.return_value.communicate.return_value = (b'answer', b'')
            response = other_views.cmd_lab3(request)

        popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=other_views.subprocess.PIPE,
            stderr=other_views.subprocess.PIPE,
        )
        render.assert_called_once_with(request, 'Lab/CMD/cmd_lab.html', {"output": "answer"})
        self.assertEqual(response, render.return_value)
