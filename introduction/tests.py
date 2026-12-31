import subprocess
from unittest.mock import patch

from django.test import TestCase


class CmdLabTests(TestCase):
    def setUp(self):
        self.user = self._create_user()
        self.client.force_login(self.user)

    def _create_user(self):
        from django.contrib.auth import get_user_model

        return get_user_model().objects.create_user(username='cmd-test', password='test-password')

    @patch('introduction.views.subprocess.Popen')
    def test_rejects_hostname_with_shell_metacharacters(self, mock_popen):
        response = self.client.post('/cmd_lab', {
            'domain': 'example.com; touch /tmp/injected',
            'os': 'win',
        })

        self.assertContains(response, 'Invalid hostname')
        mock_popen.assert_not_called()

    @patch('introduction.views.subprocess.Popen')
    def test_invokes_lookup_with_hostname_as_separate_argument(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b'lookup result', b'')

        response = self.client.post('/cmd_lab', {
            'domain': 'www.example.com',
            'os': 'win',
        })

        self.assertContains(response, 'lookup result')
        mock_popen.assert_called_once_with(
            ['nslookup', 'www.example.com'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        self.assertNotIn('shell', mock_popen.call_args.kwargs)
