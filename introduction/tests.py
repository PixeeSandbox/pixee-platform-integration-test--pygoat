from unittest.mock import MagicMock, patch
from types import SimpleNamespace

from django.http import HttpResponse
from django.test import RequestFactory, TestCase

from . import other_views


class CmdLab3SecurityTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def post_lookup(self, domain, os='unix'):
        request = self.factory.post('/cmd_lab3/', {'domain': domain, 'os': os})
        request.user = SimpleNamespace(is_authenticated=True)
        return other_views.cmd_lab3(request)

    def test_invalid_hostnames_are_rejected_without_launching_process(self):
        for domain in ('example.com; touch /tmp/injected', 'bad hostname', ''):
            with self.subTest(domain=domain):
                with patch('introduction.other_views.subprocess.Popen') as popen:
                    response = self.post_lookup(domain)

                self.assertEqual(response.status_code, 400)
                popen.assert_not_called()

    def test_valid_hostname_is_passed_as_single_argument_without_shell(self):
        for os, utility in (('win', 'nslookup'), ('unix', 'dig')):
            with self.subTest(os=os):
                process = MagicMock()
                process.communicate.return_value = (b'lookup result', b'')
                with patch('introduction.other_views.subprocess.Popen', return_value=process) as popen, \
                        patch('introduction.other_views.render', return_value=HttpResponse()):
                    self.post_lookup('example.com', os)

                args, kwargs = popen.call_args
                self.assertEqual(args[0], [utility, 'example.com'])
                self.assertIs(kwargs['shell'], False)
