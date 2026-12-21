from unittest.mock import patch

from django.test import RequestFactory, TestCase
from types import SimpleNamespace

from introduction.views import cmd_lab


class CmdLabSecurityTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    @patch('introduction.views.subprocess.Popen')
    def test_rejects_domain_with_command_injection(self, popen):
        request = self.factory.post('/cmd_lab/', {
            'domain': 'example.com; whoami',
            'os': 'linux',
        })
        request.user = SimpleNamespace(is_authenticated=True)

        response = cmd_lab(request)

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()
