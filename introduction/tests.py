import subprocess
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import RequestFactory, TestCase

from introduction.other_views import cmd_lab3


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.user = User()

    @patch('introduction.other_views.subprocess.Popen')
    def test_valid_domain_is_passed_as_separate_arguments(self, popen):
        process = popen.return_value
        process.communicate.return_value = (b'lookup result', b'')
        request = self.factory.post('/cmd_lab', {
            'domain': 'https://www.example.com',
            'os': 'win',
        })
        request.user = self.user

        response = cmd_lab3(request)

        self.assertEqual(response.status_code, 200)
        popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

    @patch('introduction.other_views.subprocess.Popen')
    def test_malformed_domain_is_rejected_without_running_command(self, popen):
        request = self.factory.post('/cmd_lab', {
            'domain': 'example.com; touch /tmp/injected',
            'os': 'win',
        })
        request.user = self.user

        response = cmd_lab3(request)

        self.assertEqual(response.status_code, 200)
        popen.assert_not_called()
