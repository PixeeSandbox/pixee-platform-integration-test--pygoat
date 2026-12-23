from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase

from introduction import views


class CmdLabTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username='cmd-test-user', password='password')
        self.client.force_login(user)

    @patch('introduction.views.subprocess.Popen')
    def test_valid_domain_uses_safe_command_and_renders_output(self, popen):
        popen.return_value.communicate.return_value = (b'lookup output', b'')

        response = self.client.post('/cmd_lab', {
            'domain': 'https://www.example.com',
            'os': 'win',
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'lookup output')
        popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=views.subprocess.PIPE,
            stderr=views.subprocess.PIPE,
        )

    @patch('introduction.views.subprocess.Popen')
    def test_invalid_or_missing_domain_is_rejected_before_process_launch(self, popen):
        for data in ({'domain': 'example.com;whoami', 'os': 'win'}, {'os': 'win'}):
            with self.subTest(data=data):
                response = self.client.post('/cmd_lab', data)

                self.assertEqual(response.status_code, 200)
                self.assertContains(response, 'Something went wrong')
        popen.assert_not_called()
