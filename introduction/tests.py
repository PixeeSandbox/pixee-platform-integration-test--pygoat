from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase

from introduction import views


class CmdLabTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.user = user_model.objects.create_user(username='cmd-test', password='test-password')
        self.client.login(username='cmd-test', password='test-password')

    @patch('introduction.views.subprocess.Popen')
    def test_valid_domain_uses_argument_list_without_shell(self, mock_popen):
        process = mock_popen.return_value
        process.communicate.return_value = (b'example.com', b'')

        self.client.post('/cmd_lab', {'domain': 'example.com', 'os': 'linux'})

        mock_popen.assert_called_once_with(
            ['dig', 'example.com'],
            shell=False,
            stdout=views.subprocess.PIPE,
            stderr=views.subprocess.PIPE,
        )

    @patch('introduction.views.subprocess.Popen')
    def test_command_injection_domain_is_rejected(self, mock_popen):
        response = self.client.post(
            '/cmd_lab',
            {'domain': 'example.com; touch /tmp/pwned', 'os': 'linux'},
        )

        self.assertEqual(response.status_code, 400)
        mock_popen.assert_not_called()
