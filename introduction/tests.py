from django.contrib.auth import get_user_model
from django.test import TestCase
from unittest.mock import patch


class CommandInjectionTests(TestCase):
    def test_shell_syntax_domain_does_not_launch_process(self):
        user = get_user_model().objects.create_user(username='testuser', password='password')
        self.client.force_login(user)

        with patch('introduction.other_views.subprocess.Popen') as process:
            response = self.client.post('/cmd_lab3', {'domain': 'example.com; whoami', 'os': 'linux'})

        self.assertEqual(response.status_code, 200)
        process.assert_not_called()
