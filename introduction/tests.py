import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CommandInjectionTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='cmd-test', password='password')
        self.client.force_login(self.user)

    @patch('introduction.views.subprocess.Popen')
    def test_rejects_shell_metacharacters(self, mock_popen):
        self.client.post('/cmd_lab', {'domain': 'example.com; whoami', 'os': 'win'})

        mock_popen.assert_not_called()

    def test_valid_domain_uses_argument_list_without_shell(self):
        for os_selection, executable in [('win', 'nslookup'), ('linux', 'dig')]:
            with self.subTest(os=os_selection):
                with patch('introduction.views.subprocess.Popen') as mock_popen:
                    mock_popen.return_value.communicate.return_value = (b'output', b'')

                    self.client.post('/cmd_lab', {'domain': 'https://www.example.com', 'os': os_selection})

                    mock_popen.assert_called_once_with(
                        [executable, 'example.com'],
                        shell=False,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE,
                    )
