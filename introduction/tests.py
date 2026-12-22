import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CmdLabTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username='cmdlabuser', password='test-password')
        self.client.force_login(user)

    @patch('introduction.views.subprocess.Popen')
    def test_missing_and_malformed_domains_are_rejected(self, popen):
        for data in ({}, {'domain': 'example.com; whoami'}):
            with self.subTest(data=data):
                response = self.client.post('/cmd_lab', data)
                self.assertEqual(response.status_code, 400)
        popen.assert_not_called()

    @patch('introduction.views.subprocess.Popen')
    def test_valid_domain_uses_safe_argument_list_and_renders_output(self, popen):
        popen.return_value.communicate.return_value = (b'DNS answer', b'DNS warning')

        response = self.client.post('/cmd_lab', {'domain': 'https://www.example.com', 'os': 'linux'})

        self.assertEqual(response.status_code, 200)
        popen.assert_called_once_with(
            ['dig', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        self.assertContains(response, 'DNS answerDNS warning')
