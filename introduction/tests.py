from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class CommandInjectionTests(TestCase):
    def test_rejects_invalid_domain_without_running_command(self):
        user = get_user_model().objects.create_user(username='testuser', password='password')
        self.client.force_login(user)

        with patch('introduction.views.subprocess.Popen') as mock_popen:
            response = self.client.post(
                reverse('Command Injection Lab'),
                {'domain': 'example.com; touch /tmp/injected', 'os': 'linux'},
            )

        self.assertEqual(response.status_code, 400)
        mock_popen.assert_not_called()
