from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CommandLookupValidationTests(TestCase):
    def test_domain_validation_rejects_shell_syntax(self):
        user = get_user_model().objects.create_user(username='command-test', password='test-password')
        self.client.force_login(user)

        with patch('introduction.other_views.subprocess.Popen') as popen:
            response = self.client.post('/cmd_lab3', {'domain': 'example.com; whoami', 'os': 'linux'})

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()
