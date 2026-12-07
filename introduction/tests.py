from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from introduction.views import cmd_lab


class CmdLabTests(TestCase):
    def test_rejects_domain_with_shell_metacharacter(self):
        request = RequestFactory().post('/cmd_lab/', {'domain': 'example.com; whoami'})
        request.user = SimpleNamespace(is_authenticated=True)

        with patch('introduction.views.subprocess.Popen') as popen:
            response = cmd_lab(request)

        self.assertEqual(response.status_code, 200)
        popen.assert_not_called()
