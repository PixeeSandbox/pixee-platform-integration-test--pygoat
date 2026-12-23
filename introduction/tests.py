from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from unittest.mock import patch
import subprocess


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='cmdtest', password='password')
        self.client.force_login(self.user)
        self.url = reverse('Command Injection Lab 3')

    def test_invalid_domain_is_rejected_without_subprocess(self):
        with patch('introduction.other_views.subprocess.Popen') as popen:
            response = self.client.post(self.url, {'domain': 'example.com;whoami', 'os': 'win'})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid domain')
        popen.assert_not_called()

    def test_missing_domain_is_rejected_without_subprocess(self):
        with patch('introduction.other_views.subprocess.Popen') as popen:
            response = self.client.post(self.url, {'os': 'win'})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid domain')
        popen.assert_not_called()

    def test_valid_domain_uses_argument_list_without_shell(self):
        with patch('introduction.other_views.subprocess.Popen') as popen:
            popen.return_value.communicate.return_value = (b'lookup result', b'')
            response = self.client.post(self.url, {'domain': 'www.example.com', 'os': 'win'})

        self.assertEqual(response.status_code, 200)
        popen.assert_called_once_with(
            ['nslookup', 'www.example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
