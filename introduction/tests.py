from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from .views import cmd_lab


class CmdLabTests(TestCase):
    def test_cmd_lab_rejects_shell_metacharacters(self):
        request = RequestFactory().post('/cmd_lab/', {'domain': 'example.com; touch /tmp/injected', 'os': 'linux'})
        request.user = SimpleNamespace(is_authenticated=True)

        with patch('introduction.views.subprocess.Popen') as popen:
            cmd_lab(request)

        popen.assert_not_called()
