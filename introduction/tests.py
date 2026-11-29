from unittest.mock import Mock, patch

from django.test import RequestFactory, TestCase

from introduction.other_views import cmd_lab3


class CmdLab3SecurityTests(TestCase):
    def test_cmd_lab3_rejects_invalid_domain_without_running_command(self):
        request = RequestFactory().post('/', {
            'domain': 'example.com; touch /tmp/pwned',
            'os': 'win',
        })
        request.user = Mock(is_authenticated=True)

        with patch('introduction.other_views.subprocess.Popen') as popen:
            cmd_lab3(request)

        popen.assert_not_called()
