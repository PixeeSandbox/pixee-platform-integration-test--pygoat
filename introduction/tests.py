from unittest.mock import patch

from django.test import RequestFactory, TestCase

from . import other_views


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def make_request(self, domain, os='win'):
        request = self.factory.post('/cmd_lab3', {'domain': domain, 'os': os})
        request.user = type('User', (), {'is_authenticated': True})()
        return request

    @patch('introduction.other_views.render')
    @patch('introduction.other_views.subprocess.Popen')
    def test_valid_hostname_is_passed_as_argument_without_shell(self, popen, render):
        process = popen.return_value
        process.communicate.return_value = (b'lookup output', b'')

        other_views.cmd_lab3(self.make_request('www.example.com', 'win'))

        popen.assert_called_once_with(
            ['nslookup', 'www.example.com'],
            shell=False,
            stdout=other_views.subprocess.PIPE,
            stderr=other_views.subprocess.PIPE,
        )
        process.communicate.assert_called_once_with()
        render.assert_called_once()

    @patch('introduction.other_views.subprocess.Popen')
    def test_hostname_with_shell_metacharacters_is_rejected(self, popen):
        response = other_views.cmd_lab3(self.make_request('example.com; whoami'))

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()
