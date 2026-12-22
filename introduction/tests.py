from django.contrib.auth import get_user_model
from django.test import TestCase
from unittest.mock import patch


class CommandInjectionTests(TestCase):
    def test_cmd_lab_rejects_shell_syntax(self):
        user = get_user_model().objects.create_user(username='testuser', password='password')
        self.client.force_login(user)

        with patch('introduction.views.subprocess.Popen') as mock_popen:
            response = self.client.post('/cmd_lab', {
                'domain': 'example.com; whoami',
                'os': 'linux',
            })

        self.assertContains(response, 'Invalid domain')
        mock_popen.assert_not_called()
