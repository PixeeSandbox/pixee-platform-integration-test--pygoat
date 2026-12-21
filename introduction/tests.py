from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model


class CmdLab3SecurityTests(TestCase):
    @patch('introduction.other_views.subprocess.Popen')
    def test_rejects_shell_injection_domain(self, mock_popen):
        user = get_user_model().objects.create_user(username='cmd-test', password='test-password')
        self.client.force_login(user)

        response = self.client.post(reverse('Command Injection Lab 3'), {
            'domain': 'example.com; whoami',
            'os': 'win',
        })

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'Lab/CMD/cmd_lab.html')
        self.assertEqual(response.context['output'], 'Invalid domain')
        mock_popen.assert_not_called()
