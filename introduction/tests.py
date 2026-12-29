from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from introduction import views


class CmdLabSecurityTests(TestCase):
    def test_rejects_shell_metacharacters_without_running_command(self):
        request = RequestFactory().post('/cmd_lab/', {
            'domain': 'example.com; touch /tmp/injected',
            'os': 'linux',
        })
        request.user = SimpleNamespace(is_authenticated=True)

        with patch('introduction.views.subprocess.Popen') as popen, patch('introduction.views.render') as mocked_render:
            views.cmd_lab(request)

        popen.assert_not_called()
        mocked_render.assert_called_once_with(
            request,
            'Lab/CMD/cmd_lab.html',
            {'output': 'Something went wrong'},
        )
