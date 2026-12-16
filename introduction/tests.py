import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import RequestFactory, TestCase

from introduction.other_views import cmd_lab3


class CommandLookupTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='testuser', password='testpass')
        self.factory = RequestFactory()

    @patch('introduction.other_views.subprocess.Popen')
    def test_runs_dig_for_valid_authenticated_domain(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b'lookup result', b'')
        request = self.factory.post('/cmd_lab3', {'domain': 'https://www.example.com', 'os': 'linux'})
        request.user = self.user

        response = cmd_lab3(request)

        mock_popen.assert_called_once_with(
            ['dig', 'example.com'], shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE)
        self.assertContains(response, 'lookup result')

    @patch('introduction.other_views.subprocess.Popen')
    def test_rejects_invalid_domain_injection(self, mock_popen):
        request = self.factory.post('/cmd_lab3', {'domain': 'example.com;whoami', 'os': 'linux'})
        request.user = self.user

        response = cmd_lab3(request)

        self.assertContains(response, 'Invalid domain')
        mock_popen.assert_not_called()
