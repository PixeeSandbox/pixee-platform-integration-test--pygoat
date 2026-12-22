from unittest.mock import Mock, patch

from django.test import RequestFactory, TestCase

from . import views


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def post_cmd_lab(self, domain):
        request = self.factory.post('/cmd_lab/', {'domain': domain, 'os': 'win'})
        request.user = Mock(is_authenticated=True)
        return views.cmd_lab(request)

    @patch('introduction.views.subprocess.Popen')
    def test_rejects_command_separator_domain_without_execution(self, popen):
        response = self.post_cmd_lab('example.com; id')

        self.assertEqual(response.status_code, 200)
        popen.assert_not_called()

    @patch('introduction.views.subprocess.Popen')
    def test_passes_valid_domain_as_argument_without_shell(self, popen):
        process = Mock()
        process.communicate.return_value = (b'lookup output', b'')
        popen.return_value = process

        response = self.post_cmd_lab('https://www.example.com')

        self.assertEqual(response.status_code, 200)
        popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=views.subprocess.PIPE,
            stderr=views.subprocess.PIPE,
        )
