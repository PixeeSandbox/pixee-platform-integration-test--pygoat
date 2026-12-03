from django.test import TestCase
from django.contrib.auth.models import User
from unittest.mock import patch
import subprocess


class CmdLabSecurityTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='cmd-lab-user', password='test-password')
        self.client.force_login(self.user)

    @patch('introduction.views.subprocess.Popen')
    def test_rejects_shell_metacharacters(self, mock_popen):
        response = self.client.post('/cmd_lab', {'domain': 'example.com; whoami', 'os': 'win'})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Please enter a valid domain name')
        mock_popen.assert_not_called()

    @patch('introduction.views.subprocess.Popen')
    def test_launches_dns_utility_with_validated_hostname(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b'lookup output', b'lookup error')

        response = self.client.post('/cmd_lab', {'domain': 'example.com', 'os': 'win'})

        self.assertEqual(response.status_code, 200)
        mock_popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE)
        self.assertContains(response, 'lookup outputlookup error')
