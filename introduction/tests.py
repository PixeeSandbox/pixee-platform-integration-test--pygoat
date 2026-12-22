from django.contrib.auth import get_user_model
from django.test import TestCase


class CommandInjectionTests(TestCase):
    def test_cmd_lab3_rejects_shell_syntax_in_domain(self):
        user = get_user_model().objects.create_user(username='testuser', password='password')
        self.client.force_login(user)

        response = self.client.post('/cmd_lab3', {
            'domain': 'example.com; printf INJECTION_MARKER',
            'os': 'win',
        })

        self.assertEqual(response.status_code, 400)
