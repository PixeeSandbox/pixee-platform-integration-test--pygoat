from django.test import TestCase, RequestFactory
from django.contrib.auth.models import User
from unittest.mock import patch

from .views import cmd_lab


class CmdLabSecurityTests(TestCase):
    def test_cmd_lab_rejects_command_injection_payload(self):
        request = RequestFactory().post(
            '/cmd_lab/',
            {'domain': 'example.com; touch /tmp/injected', 'os': 'win'},
        )
        request.user = User(username='tester')

        with patch('introduction.views.subprocess.Popen') as mocked_popen:
            response = cmd_lab(request)

        self.assertEqual(response.status_code, 400)
        mocked_popen.assert_not_called()
