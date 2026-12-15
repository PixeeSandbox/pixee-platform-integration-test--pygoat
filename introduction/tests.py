from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class CmdLab3SecurityTests(TestCase):
    def test_rejects_injection_shaped_domain_without_starting_process(self):
        user = User.objects.create_user(username='testuser', password='password')
        self.client.force_login(user)

        with patch('introduction.other_views.subprocess.Popen') as popen:
            response = self.client.post(
                reverse('Command Injection Lab 3'),
                {'domain': 'example.com; touch /tmp/injected', 'os': 'linux'},
            )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid domain')
        popen.assert_not_called()
