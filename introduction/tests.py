from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class CmdLabTests(TestCase):
    def test_cmd_lab_rejects_shell_metacharacters(self):
        user_model = get_user_model()
        user_model.objects.create_user(username='testuser', password='testpassword')
        self.client.login(username='testuser', password='testpassword')

        with patch('introduction.views.subprocess.Popen') as popen:
            response = self.client.post(reverse('Command Injection Lab'), {
                'domain': 'example.com; echo injected',
                'os': 'linux',
            })

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()
