import subprocess
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase


class CmdLabTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='cmd-test', password='password')
        self.client.force_login(self.user)

    @patch('introduction.views.subprocess.Popen')
    def test_valid_domain_uses_fixed_program_and_argument_list_without_shell(self, popen):
        process = popen.return_value
        process.communicate.return_value = (b'lookup output', b'')

        for os_choice, executable in (('linux', 'dig'), ('win', 'nslookup')):
            with self.subTest(os_choice=os_choice):
                response = self.client.post('/cmd_lab', {
                    'domain': 'https://www.example.com',
                    'os': os_choice,
                })

                self.assertEqual(response.status_code, 200)
                self.assertTemplateUsed(response, 'Lab/CMD/cmd_lab.html')
                self.assertContains(response, 'lookup output')
                popen.assert_called_with(
                    [executable, 'example.com'],
                    shell=False,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                )

    @patch('introduction.views.subprocess.Popen')
    def test_invalid_domain_or_os_is_rejected_without_running_subprocess(self, popen):
        invalid_requests = (
            {'domain': 'example.com; touch /tmp/pwned', 'os': 'linux'},
            {'domain': 'bad..example.com', 'os': 'linux'},
            {'domain': '', 'os': 'linux'},
            {'domain': 'example.com', 'os': 'other'},
        )

        for post_data in invalid_requests:
            with self.subTest(post_data=post_data):
                response = self.client.post('/cmd_lab', post_data)

                self.assertEqual(response.status_code, 200)
                self.assertTemplateUsed(response, 'Lab/CMD/cmd_lab.html')
                self.assertContains(response, 'Invalid domain or operating system choice')
                popen.assert_not_called()
