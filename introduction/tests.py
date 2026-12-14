from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CommandInjectionLabTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username='cmd-test', password='password')
        self.client.force_login(user)

    @patch('introduction.other_views.subprocess.Popen')
    def test_valid_hostname_uses_nslookup_without_shell(self, popen):
        popen.return_value.communicate.return_value = (b'output', b'')

        response = self.client.post('/cmd_lab3', {'domain': 'Example.com', 'os': 'win'})

        self.assertEqual(response.status_code, 200)
        popen.assert_called_once()
        self.assertEqual(popen.call_args.args[0], ['nslookup', 'example.com'])
        self.assertFalse(popen.call_args.kwargs['shell'])

    @patch('introduction.other_views.subprocess.Popen')
    def test_shell_syntax_in_hostname_is_rejected(self, popen):
        response = self.client.post('/cmd_lab3', {'domain': 'example.com; whoami', 'os': 'win'})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid domain')
        popen.assert_not_called()
