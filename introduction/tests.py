import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='cmd-test', password='password')
        self.client.force_login(self.user)

    @patch('introduction.other_views.subprocess.Popen')
    def test_rejects_invalid_hostnames_without_starting_process(self, popen):
        for domain in ('example.com; whoami', '-example.com', 'bad host', 'a' * 64 + '.com'):
            with self.subTest(domain=domain):
                response = self.client.post('/cmd_lab3', {'domain': domain, 'os': 'win'})
                self.assertEqual(response.status_code, 400)
        response = self.client.post('/cmd_lab3', {'os': 'win'})
        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()

    @patch('introduction.other_views.subprocess.Popen')
    def test_runs_lookup_with_validated_hostname(self, popen):
        process = popen.return_value
        process.communicate.return_value = (b'lookup output', b'lookup error')

        for os_value, expected_command in (
                ('win', ['nslookup', 'example.com']),
                ('linux', ['dig', 'example.com'])):
            with self.subTest(os=os_value):
                response = self.client.post('/cmd_lab3', {
                    'domain': 'https://www.example.com',
                    'os': os_value,
                })
                self.assertEqual(response.status_code, 200)
                popen.assert_called_with(
                    expected_command,
                    shell=False,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                )
                self.assertIn(b'lookup outputlookup error', response.content)
