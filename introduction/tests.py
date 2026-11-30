from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase


class CommandInjectionLabTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='cmd-test', password='password')
        self.client.force_login(self.user)

    @patch('introduction.other_views.subprocess.Popen')
    def test_invalid_domain_is_rejected_without_launching_process(self, mock_popen):
        for domain in ('example.com; whoami', '-example.com'):
            with self.subTest(domain=domain):
                response = self.client.post('/cmd_lab3', {'domain': domain, 'os': 'linux'})
                self.assertEqual(response.status_code, 400)

        mock_popen.assert_not_called()

    @patch('introduction.other_views.subprocess.Popen')
    def test_valid_hostname_uses_argument_list_without_shell(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b'lookup output', b'')

        response = self.client.post('/cmd_lab3', {'domain': 'www.example.com', 'os': 'win'})

        self.assertEqual(response.status_code, 200)
        mock_popen.assert_called_once()
        command, options = mock_popen.call_args
        self.assertEqual(command, (['nslookup', 'www.example.com'],))
        self.assertIs(options['shell'], False)
