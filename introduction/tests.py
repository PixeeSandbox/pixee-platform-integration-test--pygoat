from unittest.mock import Mock, patch

from django.test import RequestFactory, TestCase

from . import other_views


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def test_rejects_domain_with_shell_metacharacters(self):
        request = self.factory.post('/cmd/', {'domain': 'example.com; whoami', 'os': 'linux'})
        request.user = Mock(is_authenticated=True)

        with patch('introduction.other_views.subprocess.Popen') as popen:
            response = other_views.cmd_lab3(request)

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()

    def test_valid_domain_is_passed_without_shell_execution(self):
        request = self.factory.post('/cmd/', {'domain': 'example.com', 'os': 'linux'})
        request.user = Mock(is_authenticated=True)

        with patch('introduction.other_views.subprocess.Popen') as popen, patch('introduction.other_views.render'):
            popen.return_value.communicate.return_value = (b'', b'')
            other_views.cmd_lab3(request)

        popen.assert_called_once_with(
            ['dig', 'example.com'],
            shell=False,
            stdout=other_views.subprocess.PIPE,
            stderr=other_views.subprocess.PIPE,
        )
