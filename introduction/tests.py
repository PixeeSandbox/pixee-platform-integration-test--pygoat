from django.contrib.auth import get_user_model
from django.test import TestCase


class CommandInjectionValidationTests(TestCase):
    def test_cmd_lab3_rejects_shell_metacharacters_in_domain(self):
        user = get_user_model().objects.create_user(username='cmd-test-user', password='test-password')
        self.client.force_login(user)

        response = self.client.post('/cmd_lab3', {
            'domain': 'example.com; echo injected',
            'os': 'linux',
        })

        self.assertContains(response, 'Invalid domain. Please enter a valid DNS hostname.')
