from unittest.mock import Mock, patch

from django.test import RequestFactory, TestCase

from . import views


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def test_cmd_lab_rejects_shell_syntax_without_running_subprocess(self):
        request = self.factory.post('/cmd_lab', {'domain': 'example.com; whoami', 'os': 'linux'})
        request.user = Mock(is_authenticated=True)

        with patch('introduction.views.subprocess.Popen') as popen:
            response = views.cmd_lab(request)

        self.assertEqual(response.status_code, 200)
        popen.assert_not_called()

    def test_cmd_lab_passes_valid_hostname_as_one_argument(self):
        request = self.factory.post('/cmd_lab', {'domain': 'example.com', 'os': 'win'})
        request.user = Mock(is_authenticated=True)
        process = Mock()
        process.communicate.return_value = (b'output', b'')

        with patch('introduction.views.subprocess.Popen', return_value=process) as popen:
            response = views.cmd_lab(request)

        self.assertEqual(response.status_code, 200)
        popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=views.subprocess.PIPE,
            stderr=views.subprocess.PIPE,
        )
