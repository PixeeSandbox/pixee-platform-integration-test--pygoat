from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class CommandInjectionRegressionTests(TestCase):
    def test_cmd_lab_rejects_domain_with_shell_separators(self):
        user = get_user_model().objects.create_user(username='cmd-test', password='test-password')
        self.client.force_login(user)

        with patch('introduction.views.subprocess.Popen') as process:
            response = self.client.post(
                reverse('Command Injection Lab'),
                {'domain': 'example.com;whoami', 'os': 'linux'},
            )

        self.assertEqual(response.status_code, 400)
        self.assertContains(response, 'Invalid domain', status_code=400)
        process.assert_not_called()
