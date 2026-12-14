from django.test import RequestFactory, TestCase
from unittest.mock import Mock, patch

from .other_views import cmd_lab3


class CmdLab3SecurityTests(TestCase):
    def test_rejects_shell_syntax_without_launching_process(self):
        request = RequestFactory().post(
            '/cmd_lab3/',
            {'domain': 'example.com; touch /tmp/pwned', 'os': 'win'},
        )
        request.user = Mock(is_authenticated=True)

        with patch('introduction.other_views.subprocess.Popen') as popen:
            response = cmd_lab3(request)

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()
