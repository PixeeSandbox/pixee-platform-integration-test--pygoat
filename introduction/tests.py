from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import RequestFactory, TestCase

from .other_views import cmd_lab3


class CmdLab3SecurityTests(TestCase):
    def test_cmd_lab3_rejects_command_injection_domain(self):
        user = get_user_model().objects.create_user(username='security-test')
        request = RequestFactory().post('/cmd-lab3/', {
            'domain': 'example.com; touch /tmp/injected',
            'os': 'win',
        })
        request.user = user

        with patch('introduction.other_views.subprocess.Popen') as popen:
            response = cmd_lab3(request)

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()
