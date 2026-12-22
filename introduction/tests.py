import subprocess
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase


class CommandInjectionTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='cmd-test', password='test-password')
        self.client.force_login(self.user)

    def test_valid_hostname_uses_argument_list_without_shell(self):
        for os_choice, executable in [('linux', 'dig'), ('win', 'nslookup')]:
            with self.subTest(os=os_choice), patch('introduction.views.subprocess.Popen') as popen:
                popen.return_value.communicate.return_value = (b'lookup output', b'')

                response = self.client.post('/cmd_lab', {'domain': 'example.com', 'os': os_choice})

                self.assertEqual(response.status_code, 200)
                popen.assert_called_once_with(
                    [executable, 'example.com'],
                    shell=False,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                )

    def test_hostname_with_shell_metacharacters_is_rejected(self):
        with patch('introduction.views.subprocess.Popen') as popen:
            response = self.client.post('/cmd_lab', {'domain': 'example.com; id', 'os': 'linux'})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid domain')
        popen.assert_not_called()
