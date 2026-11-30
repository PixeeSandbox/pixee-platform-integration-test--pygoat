from unittest.mock import Mock, patch

from django.test import RequestFactory, TestCase

from .views import cmd_lab


class CmdLabTests(TestCase):
    def test_cmd_lab_rejects_shell_command_in_hostname(self):
        request = RequestFactory().post(
            '/cmd_lab',
            {'domain': 'example.com; touch /tmp/pwned', 'os': 'linux'},
        )
        request.user = Mock(is_authenticated=True)

        with patch('introduction.views.subprocess.Popen') as popen:
            response = cmd_lab(request)

        popen.assert_not_called()
        self.assertContains(response, 'Invalid domain')
