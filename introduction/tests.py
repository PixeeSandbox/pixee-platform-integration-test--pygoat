from unittest.mock import Mock, patch

from django.test import RequestFactory, TestCase

from introduction import views


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def test_rejects_shell_metacharacters_without_running_process(self):
        request = self.factory.post('/cmd_lab', {'domain': 'example.com; whoami'})
        request.user = Mock(is_authenticated=True)

        with patch('introduction.views.subprocess.Popen') as popen, patch('introduction.views.render'):
            views.cmd_lab(request)

        popen.assert_not_called()

    def test_valid_hostname_is_passed_as_argument_without_shell(self):
        request = self.factory.post('/cmd_lab', {'domain': 'example.com', 'os': 'win'})
        request.user = Mock(is_authenticated=True)
        process = Mock()
        process.communicate.return_value = (b'lookup result', b'')

        with patch('introduction.views.subprocess.Popen', return_value=process) as popen, patch('introduction.views.render'):
            views.cmd_lab(request)

        popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=views.subprocess.PIPE,
            stderr=views.subprocess.PIPE,
        )
