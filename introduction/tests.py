from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CmdLab3SecurityTests(TestCase):
    def test_rejects_shell_metacharacters_without_launching_subprocess(self):
        user = get_user_model().objects.create_user(username='cmd-test', password='password')
        self.client.force_login(user)

        with patch('introduction.other_views.subprocess.Popen') as process:
            response = self.client.post('/cmd_lab3', {
                'domain': 'example.com; whoami',
                'os': 'win',
            })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid domain')
        process.assert_not_called()
