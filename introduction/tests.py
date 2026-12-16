from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse


class CommandInjectionLab3Tests(TestCase):
    def test_rejects_shell_syntax_in_domain(self):
        user = get_user_model().objects.create_user(username='cmd-lab-user', password='test-password')
        self.client.force_login(user)
        marker = 'CMD_INJECTION_MARKER_7f3a9b'

        response = self.client.post(
            reverse('Command Injection Lab 3'),
            {'domain': 'example.com; printf ' + marker, 'os': 'linux'},
        )

        self.assertContains(response, 'Invalid domain')
        self.assertNotContains(response, marker)
