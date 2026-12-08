from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from . import views


class CmdLabSecurityTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def post_cmd_lab(self, data):
        request = self.factory.post('/cmd_lab', data)
        request.user = SimpleNamespace(is_authenticated=True)
        return views.cmd_lab(request)

    @patch('introduction.views.subprocess.Popen')
    def test_rejects_domain_with_shell_metacharacters(self, popen):
        response = self.post_cmd_lab({'domain': 'example.com; whoami', 'os': 'linux'})

        popen.assert_not_called()
        self.assertContains(response, 'Invalid domain')

    @patch('introduction.views.subprocess.Popen')
    def test_rejects_unsupported_operating_system(self, popen):
        response = self.post_cmd_lab({'domain': 'example.com', 'os': 'other'})

        popen.assert_not_called()
        self.assertContains(response, 'Unsupported operating system')

    @patch('introduction.views.subprocess.Popen')
    def test_passes_valid_domain_as_argument_without_shell(self, popen):
        popen.return_value.communicate.return_value = (b'lookup result', b'')

        self.post_cmd_lab({'domain': 'https://www.example.com', 'os': 'linux'})

        popen.assert_called_once_with(
            ['dig', 'example.com'],
            shell=False,
            stdout=views.subprocess.PIPE,
            stderr=views.subprocess.PIPE,
        )
