from unittest.mock import Mock, patch

from django.test import RequestFactory, TestCase

from introduction import other_views


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def test_shell_injection_domain_is_rejected(self):
        request = self.factory.post('/cmd_lab3/', {'domain': 'example.com; whoami', 'os': 'win'})
        request.user = Mock(is_authenticated=True)

        with patch('introduction.other_views.subprocess.Popen') as popen:
            response = other_views.cmd_lab3(request)

        popen.assert_not_called()
        self.assertContains(response, 'Invalid domain')

    def test_valid_hostname_is_passed_as_process_argument(self):
        request = self.factory.post('/cmd_lab3/', {'domain': 'www.example.com', 'os': 'win'})
        request.user = Mock(is_authenticated=True)
        process = Mock()
        process.communicate.return_value = (b'lookup output', b'')

        with patch('introduction.other_views.subprocess.Popen', return_value=process) as popen:
            other_views.cmd_lab3(request)

        popen.assert_called_once_with(
            ['nslookup', 'www.example.com'],
            shell=False,
            stdout=other_views.subprocess.PIPE,
            stderr=other_views.subprocess.PIPE,
        )
