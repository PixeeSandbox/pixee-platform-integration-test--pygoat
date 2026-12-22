import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CmdLabTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='cmd-test-user', password='password')
        self.client.force_login(self.user)

    def test_lookup_uses_nslookup_for_windows_target(self):
        popen = patch('introduction.views.subprocess.Popen')
        process = popen.start()
        self.addCleanup(popen.stop)
        process.return_value.communicate.return_value = (b'lookup output', b'')

        response = self.client.post('/cmd_lab', {'domain': 'example.com', 'os': 'win'})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'lookup output')
        process.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

    def test_lookup_uses_dig_for_non_windows_target(self):
        popen = patch('introduction.views.subprocess.Popen')
        process = popen.start()
        self.addCleanup(popen.stop)
        process.return_value.communicate.return_value = (b'lookup output', b'')

        response = self.client.post('/cmd_lab', {'domain': '192.0.2.1', 'os': 'linux'})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'lookup output')
        process.assert_called_once_with(
            ['dig', '192.0.2.1'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

    def test_lookup_rejects_shell_injection_target(self):
        with patch('introduction.views.subprocess.Popen') as popen:
            response = self.client.post('/cmd_lab', {'domain': 'example.com; whoami', 'os': 'win'})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid target')
        popen.assert_not_called()

    def test_lookup_rejects_missing_target(self):
        with patch('introduction.views.subprocess.Popen') as popen:
            response = self.client.post('/cmd_lab', {'os': 'win'})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid target')
        popen.assert_not_called()
