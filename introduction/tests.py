from django.test import TestCase
from django.contrib.auth import get_user_model
from unittest.mock import patch


class CommandLabTests(TestCase):
    def test_rejects_shell_metacharacters_before_process_execution(self):
        user = get_user_model().objects.create_user(username='testuser', password='testpassword')
        self.client.force_login(user)

        with patch('introduction.other_views.subprocess.Popen') as popen:
            response = self.client.post('/cmd_lab3', {'domain': 'example.com;whoami', 'os': 'linux'})

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'Lab/CMD/cmd_lab.html')
        self.assertContains(response, 'Invalid domain')
        popen.assert_not_called()
