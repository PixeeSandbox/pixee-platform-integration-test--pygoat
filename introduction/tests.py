import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CmdLabTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username='cmd-test', password='test-password')
        self.client.force_login(user)

    @patch('introduction.views.subprocess.Popen')
    def test_valid_domains_use_fixed_commands(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b'mocked output', b'')

        for os_selector, executable in (('win', 'nslookup'), ('linux', 'dig')):
            with self.subTest(os=os_selector):
                response = self.client.post('/cmd_lab', {
                    'domain': 'example.com',
                    'os': os_selector,
                })

                self.assertEqual(response.status_code, 200)
                self.assertContains(response, 'mocked output')
                mock_popen.assert_called_with(
                    [executable, 'example.com'],
                    shell=False,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                )

        self.assertEqual(mock_popen.call_count, 2)

    @patch('introduction.views.subprocess.Popen')
    def test_malformed_domain_is_rejected(self, mock_popen):
        response = self.client.post('/cmd_lab', {
            'domain': 'example.com; whoami',
            'os': 'linux',
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid domain')
        mock_popen.assert_not_called()

    @patch('introduction.views.subprocess.Popen')
    def test_unsupported_os_is_rejected(self, mock_popen):
        response = self.client.post('/cmd_lab', {
            'domain': 'example.com',
            'os': 'mac',
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Unsupported operating system')
        mock_popen.assert_not_called()
