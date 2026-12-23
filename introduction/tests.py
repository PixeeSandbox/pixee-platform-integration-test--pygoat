from django.test import TestCase
from django.test import RequestFactory
from unittest.mock import Mock, patch

from .other_views import cmd_lab3


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def _post_request(self, domain, os='win'):
        request = self.factory.post('/cmd_lab3/', {'domain': domain, 'os': os})
        request.user = Mock(is_authenticated=True)
        return request

    @patch('introduction.other_views.render')
    @patch('introduction.other_views.subprocess.Popen')
    def test_rejects_domain_with_shell_syntax(self, popen, render):
        request = self._post_request('example.com; whoami')

        cmd_lab3(request)

        popen.assert_not_called()
        render.assert_called_once()

    @patch('introduction.other_views.render')
    @patch('introduction.other_views.subprocess.Popen')
    def test_invokes_dns_utility_with_hostname_arguments(self, popen, render):
        process = Mock()
        process.communicate.return_value = (b'address information', b'')
        popen.return_value = process
        request = self._post_request('example.com', os='linux')

        cmd_lab3(request)

        args, kwargs = popen.call_args
        self.assertEqual(args[0], ['dig', 'example.com'])
        self.assertIs(kwargs['shell'], False)
        process.communicate.assert_called_once_with()
