import subprocess
from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from .views import cmd_lab


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def test_valid_domain_uses_dns_utility_without_shell(self):
        for os_name, utility in [('win', 'nslookup'), ('linux', 'dig')]:
            with self.subTest(os=os_name):
                request = self.factory.post('/cmd_lab', {
                    'domain': 'https://www.example.com',
                    'os': os_name,
                })
                request.user = SimpleNamespace(is_authenticated=True)
                with patch('introduction.views.subprocess.Popen') as popen:
                    popen.return_value.communicate.return_value = (b'output', b'')

                    cmd_lab(request)

                popen.assert_called_once_with(
                    [utility, 'example.com'],
                    shell=False,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                )

    def test_domain_with_shell_metacharacters_is_rejected(self):
        request = self.factory.post('/cmd_lab', {
            'domain': 'example.com; whoami',
            'os': 'linux',
        })
        request.user = SimpleNamespace(is_authenticated=True)

        with patch('introduction.views.subprocess.Popen') as popen:
            response = cmd_lab(request)

        popen.assert_not_called()
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid domain')
