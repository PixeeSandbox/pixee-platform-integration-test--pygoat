from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import RequestFactory, TestCase

from . import views


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.user = User(username='test-user')

    def post_cmd_lab(self, domain, os):
        request = self.factory.post('/cmd_lab', {'domain': domain, 'os': os})
        request.user = self.user
        return views.cmd_lab(request)

    @patch('introduction.views.subprocess.Popen')
    def test_rejects_shell_metacharacters(self, popen):
        response = self.post_cmd_lab('example.com; whoami', 'win')

        self.assertContains(response, 'Something went wrong')
        popen.assert_not_called()

    @patch('introduction.views.subprocess.Popen')
    def test_valid_hostname_uses_nslookup_arguments(self, popen):
        popen.return_value.communicate.return_value = (b'lookup output', b'')

        response = self.post_cmd_lab('example.com', 'win')

        popen.assert_called_once_with(
            ['nslookup', 'example.com'], shell=False,
            stdout=views.subprocess.PIPE, stderr=views.subprocess.PIPE)
        self.assertContains(response, 'lookup output')

    @patch('introduction.views.subprocess.Popen')
    def test_valid_hostname_uses_dig_arguments(self, popen):
        popen.return_value.communicate.return_value = (b'lookup output', b'')

        response = self.post_cmd_lab('example.com', 'linux')

        popen.assert_called_once_with(
            ['dig', 'example.com'], shell=False,
            stdout=views.subprocess.PIPE, stderr=views.subprocess.PIPE)
        self.assertContains(response, 'lookup output')
