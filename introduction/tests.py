from django.test import TestCase
from django.test import RequestFactory
from django.contrib.auth import get_user_model
from unittest.mock import patch

from introduction.other_views import cmd_lab3


class CommandInjectionTests(TestCase):
    @patch('introduction.other_views.subprocess.Popen')
    def test_cmd_lab3_rejects_command_injection_domain(self, mock_popen):
        request = RequestFactory().post('/cmd_lab3', {
            'domain': 'example.com; touch /tmp/injected',
            'os': 'linux',
        })
        request.user = get_user_model()(username='testuser')

        response = cmd_lab3(request)

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Something went wrong', response.content)
        mock_popen.assert_not_called()
