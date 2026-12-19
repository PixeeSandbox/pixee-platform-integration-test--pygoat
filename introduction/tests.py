from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CommandLabTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username='cmd-test', password='test-password')
        self.client.force_login(user)

    def test_valid_hostname_is_passed_as_separate_arguments(self):
        for os_value, command in (('win', 'nslookup'), ('linux', 'dig')):
            with self.subTest(os=os_value), patch('introduction.views.subprocess.Popen') as popen:
                popen.return_value.communicate.return_value = (b'lookup output', b'')

                response = self.client.post('/cmd_lab', {'domain': 'example.com', 'os': os_value})

                self.assertEqual(response.status_code, 200)
                popen.assert_called_once()
                self.assertEqual(popen.call_args.args[0], [command, 'example.com'])
                self.assertFalse(popen.call_args.kwargs['shell'])

    def test_malicious_hostname_is_rejected(self):
        with patch('introduction.views.subprocess.Popen') as popen:
            response = self.client.post('/cmd_lab', {'domain': 'example.com; touch /tmp/pwned', 'os': 'linux'})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['output'], 'Invalid domain')
        popen.assert_not_called()
