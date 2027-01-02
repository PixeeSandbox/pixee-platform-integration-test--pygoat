import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='cmd-test', password='test-password')
        self.client.force_login(self.user)

    @patch('introduction.other_views.subprocess.Popen')
    def test_valid_domain_is_passed_as_separate_arguments(self, popen):
        process = popen.return_value
        process.communicate.return_value = (b'answer', b'')

        response = self.client.post('/cmd_lab3', {'domain': 'https://www.example.com', 'os': 'win'})

        self.assertEqual(response.status_code, 200)
        popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

    @patch('introduction.other_views.subprocess.Popen')
    def test_invalid_domain_is_rejected_without_starting_process(self, popen):
        response = self.client.post('/cmd_lab3', {'domain': 'example.com; touch /tmp/injected', 'os': 'win'})

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()
