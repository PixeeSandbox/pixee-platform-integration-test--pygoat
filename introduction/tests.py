from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from unittest.mock import patch
import subprocess


class CmdLab3Tests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username='cmd-test', password='test-password')
        self.client.force_login(user)
        self.url = reverse('Command Injection Lab 3')

    @patch('introduction.other_views.subprocess.Popen')
    def test_valid_hostname_is_passed_as_argument(self, popen):
        popen.return_value.communicate.return_value = (b'output', b'')

        self.client.post(self.url, {'domain': 'example.com', 'os': 'linux'})

        popen.assert_called_once_with(
            ['dig', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

    @patch('introduction.other_views.subprocess.Popen')
    def test_malformed_hostname_is_rejected(self, popen):
        self.client.post(self.url, {'domain': 'example.com; whoami', 'os': 'linux'})

        popen.assert_not_called()
