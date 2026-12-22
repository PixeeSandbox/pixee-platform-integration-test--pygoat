from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from subprocess import PIPE


class CmdLabTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username='cmd-test-user', password='test-password')
        self.client.force_login(self.user)

    @patch('introduction.views.subprocess.Popen')
    def test_valid_hostname_uses_expected_executable_and_argument(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b'output', b'')

        for os_value, executable in (('win', 'nslookup'), ('linux', 'dig')):
            with self.subTest(os=os_value):
                response = self.client.post('/cmd_lab', {
                    'domain': 'example.com',
                    'os': os_value,
                })

                self.assertEqual(response.status_code, 200)
                mock_popen.assert_called_with(
                    [executable, 'example.com'], shell=False,
                    stdout=PIPE, stderr=PIPE)

    @patch('introduction.views.subprocess.Popen')
    def test_shell_metacharacter_hostname_is_rejected(self, mock_popen):
        response = self.client.post('/cmd_lab', {
            'domain': 'example.com; whoami',
            'os': 'linux',
        })

        self.assertEqual(response.status_code, 400)
        mock_popen.assert_not_called()
