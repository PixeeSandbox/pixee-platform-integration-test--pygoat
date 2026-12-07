import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class CmdLab3Tests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.user = user_model.objects.create_user(username='testuser', password='testpassword')
        self.client.force_login(self.user)
        self.url = reverse('Command Injection Lab 3')

    @patch('introduction.other_views.subprocess.Popen')
    def test_cmd_lab3_valid_domain_default_branch(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b'dns output', b'')

        response = self.client.post(self.url, {'domain': 'example.com'})

        self.assertEqual(response.status_code, 200)
        mock_popen.assert_called_once_with(
            ['dig', 'example.com'], shell=False,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    @patch('introduction.other_views.subprocess.Popen')
    def test_cmd_lab3_valid_domain_windows_branch(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b'dns output', b'')

        response = self.client.post(self.url, {'domain': 'example.com', 'os': 'win'})

        self.assertEqual(response.status_code, 200)
        mock_popen.assert_called_once_with(
            ['nslookup', 'example.com'], shell=False,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    @patch('introduction.other_views.subprocess.Popen')
    def test_cmd_lab3_rejects_shell_metacharacters(self, mock_popen):
        response = self.client.post(self.url, {'domain': 'example.com; whoami'})

        self.assertEqual(response.status_code, 400)
        mock_popen.assert_not_called()
