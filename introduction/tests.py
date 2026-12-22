from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from unittest.mock import patch


class CommandInjectionLab3Tests(TestCase):
    def test_rejects_invalid_domain_before_running_lookup(self):
        user = get_user_model().objects.create_user(username='testuser', password='testpassword')
        self.client.force_login(user)

        with patch('introduction.other_views.subprocess.Popen') as mock_popen:
            response = self.client.post(
                reverse("Command Injection Lab 3"),
                {'domain': 'example.com; echo INJECTION', 'os': 'linux'},
            )

        self.assertEqual(response.status_code, 400)
        self.assertContains(response, 'Invalid domain', status_code=400)
        mock_popen.assert_not_called()
