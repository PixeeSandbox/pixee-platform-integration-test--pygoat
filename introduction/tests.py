from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase


class CmdLabTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='cmd-test', password='test-password')
        self.client.force_login(self.user)

    @patch('introduction.views.subprocess.Popen')
    def test_rejects_shell_syntax_without_starting_subprocess(self, popen):
        response = self.client.post('/cmd_lab', {
            'domain': 'example.com; whoami',
            'os': 'linux',
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Please enter a valid domain')
        popen.assert_not_called()

    @patch('introduction.views.subprocess.Popen')
    def test_valid_domain_uses_fixed_executable_without_shell(self, popen):
        process = popen.return_value
        process.communicate.return_value = (b'example.com lookup', b'')

        response = self.client.post('/cmd_lab', {
            'domain': 'example.com',
            'os': 'linux',
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'example.com lookup')
        popen.assert_called_once()
        args, kwargs = popen.call_args
        self.assertEqual(args, (['dig', 'example.com'],))
        self.assertIs(kwargs['shell'], False)
