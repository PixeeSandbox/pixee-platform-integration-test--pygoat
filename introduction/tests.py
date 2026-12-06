from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from unittest.mock import patch


class CmdLab3Tests(TestCase):
    def test_rejects_domain_with_shell_metacharacters(self):
        user = User.objects.create_user(username='cmd-lab-user', password='test-password')
        self.client.force_login(user)

        with patch('introduction.other_views.subprocess.Popen') as popen:
            response = self.client.post(
                reverse('Command Injection Lab 3'),
                {'domain': 'example.com; whoami', 'os': 'win'},
            )

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()
