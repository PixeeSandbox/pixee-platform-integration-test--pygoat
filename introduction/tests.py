from django.contrib.auth.models import User
from django.test import TestCase
from unittest.mock import patch


class CommandInjectionTests(TestCase):
    def test_rejects_shell_injection_domain(self):
        user = User.objects.create_user(username='cmd_test_user', password='test-password')
        self.client.force_login(user)

        with patch('introduction.views.subprocess.Popen') as popen:
            response = self.client.post('/cmd_lab', {
                'domain': 'example.com; touch /tmp/injected',
                'os': 'win',
            })

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['output'], 'Invalid domain')
        popen.assert_not_called()
