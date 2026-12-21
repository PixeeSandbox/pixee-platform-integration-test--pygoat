from django.test import TestCase
from django.contrib.auth.models import User
from unittest.mock import patch


class CmdLabSecurityTests(TestCase):
    def test_cmd_lab_rejects_shell_metacharacters(self):
        user = User.objects.create_user(username='testuser', password='testpassword')
        self.client.force_login(user)

        with patch('introduction.views.subprocess.Popen') as popen:
            response = self.client.post('/cmd_lab', {
                'domain': 'example.com && touch /tmp/injected',
                'os': 'win',
            })

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()
