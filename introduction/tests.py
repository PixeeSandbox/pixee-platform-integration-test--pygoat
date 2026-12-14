from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from .views import cmd_lab


class CmdLabTests(TestCase):
    def test_shell_syntax_domain_is_rejected(self):
        request = RequestFactory().post('/cmd_lab', {'domain': 'example.com; id'})
        request.user = SimpleNamespace(is_authenticated=True)

        with patch('introduction.views.subprocess.Popen') as mock_popen:
            response = cmd_lab(request)

        self.assertContains(response, 'Invalid domain')
        mock_popen.assert_not_called()
