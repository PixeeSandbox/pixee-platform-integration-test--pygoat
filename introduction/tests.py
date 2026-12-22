from unittest.mock import patch
from types import SimpleNamespace

from django.test import RequestFactory, TestCase

from introduction import views


class CmdLabSecurityTests(TestCase):
    def test_rejects_malicious_domain_without_launching_process(self):
        request = RequestFactory().post('/cmd_lab/', {
            'domain': 'example.com && whoami',
            'os': 'win',
        })
        request.user = SimpleNamespace(is_authenticated=True)

        with patch('introduction.views.subprocess.Popen') as popen:
            response = views.cmd_lab(request)

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()
