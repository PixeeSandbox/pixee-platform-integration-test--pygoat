from django.contrib.auth import get_user_model
from django.test import TestCase
from unittest.mock import patch


class CmdLabSecurityTests(TestCase):
    def test_cmd_lab_rejects_shell_metacharacters(self):
        user = get_user_model().objects.create_user(username="cmd_lab_user", password="password")
        self.client.force_login(user)

        with patch('introduction.views.subprocess.Popen') as process:
            response = self.client.post(
                '/cmd_lab',
                {'domain': 'example.com; whoami', 'os': 'linux'},
            )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Invalid domain")
        self.assertEqual(response.context['output'], "Invalid domain")
        process.assert_not_called()
