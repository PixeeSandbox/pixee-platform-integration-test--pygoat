from django.test import TestCase
from django.contrib.auth import get_user_model
from unittest.mock import patch


class CmdLabSecurityTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.user = user_model.objects.create_user(username='cmd-test-user', password='test-password')
        self.client.force_login(self.user)

    @patch('introduction.views.subprocess.Popen')
    def test_rejects_shell_metacharacters(self, popen):
        response = self.client.post('/cmd_lab', {'domain': 'example.com;whoami', 'os': 'win'})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['output'], 'Invalid hostname')
        popen.assert_not_called()

    @patch('introduction.views.subprocess.Popen')
    def test_runs_dns_lookup_without_shell(self, popen):
        popen.return_value.communicate.return_value = (b'lookup result', b'')

        response = self.client.post('/cmd_lab', {'domain': 'https://www.example.com', 'os': 'win'})

        self.assertEqual(response.status_code, 200)
        popen.assert_called_once()
        self.assertEqual(popen.call_args.args, (['nslookup', 'example.com'],))
        self.assertFalse(popen.call_args.kwargs['shell'])

    @patch('introduction.views.subprocess.Popen')
    def test_uses_dig_for_non_windows_hosts(self, popen):
        popen.return_value.communicate.return_value = (b'lookup result', b'')

        self.client.post('/cmd_lab', {'domain': 'example.com', 'os': 'linux'})

        self.assertEqual(popen.call_args.args[0], ['dig', 'example.com'])
        self.assertFalse(popen.call_args.kwargs['shell'])
