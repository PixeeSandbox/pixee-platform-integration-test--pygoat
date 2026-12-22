import subprocess
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from .other_views import cmd_lab3


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def authenticated_post(self, data):
        request = self.factory.post('/cmd/', data)
        request.user = type('AuthenticatedUser', (), {'is_authenticated': True})()
        return request

    @patch('introduction.other_views.subprocess.Popen')
    def test_cmd_lab3_rejects_command_metacharacters(self, popen):
        request = self.authenticated_post({
            'domain': 'example.com; touch /tmp/injected',
            'os': 'win',
        })

        response = cmd_lab3(request)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid domain')
        popen.assert_not_called()

    @patch('introduction.other_views.subprocess.Popen')
    def test_cmd_lab3_invokes_lookup_with_argv(self, popen):
        process = popen.return_value
        process.communicate.return_value = (b'lookup output', b'')
        request = self.authenticated_post({'domain': 'example.com', 'os': 'win'})

        response = cmd_lab3(request)

        popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        process.communicate.assert_called_once_with()
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'lookup output')
