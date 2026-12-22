import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CmdLabTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='cmdtest', password='password')
        self.client.force_login(self.user)

    @patch('introduction.views.subprocess.Popen')
    def test_rejects_shell_metacharacters_in_domain(self, popen_mock):
        response = self.client.post('/cmd_lab', {'domain': 'example.com;whoami', 'os': 'linux'})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['output'], 'Invalid domain')
        popen_mock.assert_not_called()

    @patch('introduction.views.subprocess.Popen')
    def test_invokes_lookup_with_valid_domain(self, popen_mock):
        popen_mock.return_value.communicate.return_value = (b'lookup output', b'')
        domain = 'example.com'

        response = self.client.post('/cmd_lab', {'domain': domain, 'os': 'linux'})

        self.assertEqual(response.status_code, 200)
        popen_mock.assert_called_once_with(
            ['dig', domain],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
