from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from . import other_views


class CmdLab3SecurityTest(TestCase):
    def test_rejects_command_injection_domain(self):
        request = RequestFactory().post('/cmd_lab3/', {
            'domain': 'example.com; touch /tmp/injected',
            'os': 'win',
        })
        request.user = SimpleNamespace(is_authenticated=True)

        with patch('introduction.other_views.subprocess.Popen') as popen:
            response = other_views.cmd_lab3(request)

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()
