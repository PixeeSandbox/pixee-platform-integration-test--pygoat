from unittest.mock import patch
from types import SimpleNamespace

from django.test import RequestFactory, TestCase

from . import views


class CmdLabSecurityTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def test_cmd_lab_rejects_shell_metacharacters(self):
        request = self.factory.post('/cmd_lab', {'domain': 'example.com; whoami', 'os': 'win'})
        request.user = SimpleNamespace(is_authenticated=True)

        with patch('introduction.views.subprocess.Popen') as popen, patch('introduction.views.render'):
            views.cmd_lab(request)

        popen.assert_not_called()

    def test_cmd_lab_passes_valid_hostname_as_argument(self):
        request = self.factory.post('/cmd_lab', {'domain': 'www.example.com', 'os': 'win'})
        request.user = SimpleNamespace(is_authenticated=True)
        process = SimpleNamespace(communicate=lambda: (b'output', b''))

        with patch('introduction.views.subprocess.Popen', return_value=process) as popen, patch('introduction.views.render'):
            views.cmd_lab(request)

        self.assertEqual(popen.call_args.args[0], ['nslookup', 'www.example.com'])
        self.assertFalse(popen.call_args.kwargs['shell'])

