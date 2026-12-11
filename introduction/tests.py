import subprocess
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class CmdLabTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='cmd-test', password='test-password')
        self.client.force_login(self.user)

    @patch('introduction.views.subprocess.Popen')
    def test_rejects_injection_shaped_domain(self, popen):
        response = self.client.post(reverse('Command Injection Lab'), {
            'domain': 'example.com; echo INJECTED',
            'os': 'linux',
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid domain name')
        self.assertNotContains(response, 'INJECTED')
        popen.assert_not_called()

    @patch('introduction.views.subprocess.Popen')
    def test_accepts_valid_hostname(self, popen):
        popen.return_value.communicate.return_value = (b'lookup output', b'')

        response = self.client.post(reverse('Command Injection Lab'), {
            'domain': 'www.example.com',
            'os': 'linux',
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'lookup output')
        popen.assert_called_once_with(
            ['dig', 'www.example.com'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
