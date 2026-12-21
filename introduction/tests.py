from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from .other_views import cmd_lab3


class CmdLab3SecurityTests(TestCase):
    def test_rejects_domain_with_shell_metacharacters(self):
        request = RequestFactory().post('/cmd_lab3/', {
            'domain': 'example.com;whoami',
            'os': 'linux',
        })
        request.user = SimpleNamespace(is_authenticated=True)

        with patch('introduction.other_views.subprocess.Popen') as process:
            response = cmd_lab3(request)

        self.assertEqual(response.status_code, 400)
        process.assert_not_called()
