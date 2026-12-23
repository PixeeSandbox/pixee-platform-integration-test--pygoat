from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase

from introduction import views


class CmdLabTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='cmd-test', password='test-password')
        self.client.force_login(self.user)

    def test_valid_domain_uses_fixed_executable_without_shell(self):
        for os_choice, executable in (('win', 'nslookup'), ('linux', 'dig')):
            with self.subTest(os_choice=os_choice), patch.object(views.subprocess, 'Popen') as popen:
                popen.return_value.communicate.return_value = (b'lookup output', b'')

                self.client.post('/cmd_lab', {'domain': 'example.com', 'os': os_choice})

                popen.assert_called_once_with(
                    [executable, 'example.com'],
                    shell=False,
                    stdout=views.subprocess.PIPE,
                    stderr=views.subprocess.PIPE,
                )

    def test_domain_with_shell_metacharacters_is_rejected(self):
        with patch.object(views.subprocess, 'Popen') as popen:
            response = self.client.post('/cmd_lab', {'domain': 'example.com;whoami', 'os': 'linux'})

        popen.assert_not_called()
        self.assertContains(response, 'Invalid domain')
