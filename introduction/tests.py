from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CommandInjectionRegressionTest(TestCase):
    def test_cmd_lab3_rejects_injection_domain_before_subprocess(self):
        user = get_user_model().objects.create_user(username='testuser', password='testpassword')
        self.client.force_login(user)

        with patch('introduction.other_views.subprocess.Popen') as mocked_popen:
            response = self.client.post('/cmd_lab3', {
                'domain': 'example.com; touch /tmp/injected',
                'os': 'linux',
            })

        self.assertEqual(response.status_code, 400)
        mocked_popen.assert_not_called()
