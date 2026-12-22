from django.contrib.auth import get_user_model
from django.test import TestCase
from unittest.mock import patch


class CmdLabCommandInjectionTest(TestCase):
    def test_shell_syntax_domain_is_rejected_without_running_process(self):
        user = get_user_model().objects.create_user(username='cmd-test', password='test-password')
        self.client.force_login(user)

        with patch('introduction.views.subprocess.Popen') as popen:
            response = self.client.post('/cmd_lab', {
                'domain': 'example.com; touch /tmp/injected',
                'os': 'linux',
            })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid domain or operating system')
        popen.assert_not_called()
