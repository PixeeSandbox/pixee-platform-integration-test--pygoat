from django.contrib.auth.models import User
from django.test import TestCase
from unittest.mock import patch


class CommandInjectionTests(TestCase):
    def test_cmd_lab_rejects_shell_metacharacters(self):
        user = User.objects.create_user(username='testuser', password='testpass')
        self.client.force_login(user)

        with patch('introduction.views.subprocess.Popen') as popen:
            response = self.client.post('/cmd_lab', {'domain': 'example.com; whoami', 'os': 'linux'})

        self.assertEqual(response.status_code, 400)
        self.assertContains(response, 'Invalid input', status_code=400)
        self.assertNotContains(response, 'Output', status_code=400)
        popen.assert_not_called()
