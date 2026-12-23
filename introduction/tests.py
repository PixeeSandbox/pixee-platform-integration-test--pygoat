from unittest.mock import Mock, patch

from django.http import HttpResponseBadRequest
from django.test import RequestFactory, TestCase

from .other_views import cmd_lab3


class CmdLab3SecurityTest(TestCase):
    def test_rejects_shell_command_in_domain(self):
        request = RequestFactory().post('/cmd_lab3', {
            'domain': 'example.com; touch /tmp/pwned',
            'os': 'win',
        })
        request.user = Mock(is_authenticated=True)

        with patch('introduction.other_views.subprocess.Popen') as popen:
            response = cmd_lab3(request)

        self.assertIsInstance(response, HttpResponseBadRequest)
        popen.assert_not_called()
