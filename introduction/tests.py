import subprocess
from types import SimpleNamespace
from unittest.mock import call, patch

from django.test import RequestFactory, TestCase

from introduction.other_views import cmd_lab3


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def post_lookup(self, domain, os='linux'):
        request = self.factory.post('/cmd_lab3/', {'domain': domain, 'os': os})
        request.user = SimpleNamespace(is_authenticated=True)
        return cmd_lab3(request)

    @patch('introduction.other_views.subprocess.Popen')
    def test_rejects_malicious_domain_without_starting_subprocess(self, popen):
        response = self.post_lookup('example.com; touch /tmp/injected')

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()

    @patch('introduction.other_views.render')
    @patch('introduction.other_views.subprocess.Popen')
    def test_valid_domain_uses_argument_list_without_shell(self, popen, render):
        popen.return_value.communicate.return_value = (b'lookup result', b'')

        for os, executable in (('win', 'nslookup'), ('linux', 'dig')):
            with self.subTest(os=os):
                self.post_lookup('example.com', os)

        self.assertEqual(popen.call_args_list, [
            call(['nslookup', 'example.com'], shell=False,
                 stdout=subprocess.PIPE, stderr=subprocess.PIPE),
            call(['dig', 'example.com'], shell=False,
                 stdout=subprocess.PIPE, stderr=subprocess.PIPE),
        ])
