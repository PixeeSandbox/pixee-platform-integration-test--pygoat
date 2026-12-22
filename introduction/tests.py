from django.contrib.auth.models import User
from django.test import TestCase
from unittest.mock import patch


class CommandLookupTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpassword')
        self.client.force_login(self.user)

    @patch('introduction.views.subprocess.Popen')
    def test_cmd_lookup_valid_domain_uses_fixed_executable(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b'lookup result', b'')

        response = self.client.post('/cmd_lab', {'domain': 'example.com', 'os': 'linux'})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(mock_popen.call_args[0][0], ['dig', 'example.com'])
        self.assertEqual(mock_popen.call_args[1]['shell'], False)

    @patch('introduction.views.subprocess.Popen')
    def test_cmd_lookup_shell_metacharacters_are_rejected(self, mock_popen):
        response = self.client.post('/cmd_lab', {'domain': 'example.com; whoami', 'os': 'linux'})

        self.assertContains(response, 'Invalid domain')
        self.assertEqual(mock_popen.called, False)
