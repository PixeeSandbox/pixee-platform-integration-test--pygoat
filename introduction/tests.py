from django.contrib.auth import get_user_model
from django.test import TestCase
from unittest.mock import patch


class CommandInjectionTests(TestCase):
    def test_cmd_lab3_rejects_command_injection_domain(self):
        user = get_user_model().objects.create_user(username='cmd_test', password='password')
        self.client.force_login(user)

        with patch('introduction.other_views.subprocess.Popen') as process:
            response = self.client.post('/cmd_lab3', {
                'domain': 'example.com; touch /tmp/injected',
                'os': 'win',
            })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Something went wrong')
        process.assert_not_called()
