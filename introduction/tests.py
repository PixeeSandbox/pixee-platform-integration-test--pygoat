import subprocess
from unittest.mock import Mock, patch

from django.test import RequestFactory, TestCase

from .views import cmd_lab


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    @patch('introduction.views.subprocess.Popen')
    def test_cmd_lab_runs_lookup_for_valid_domain(self, popen):
        process = Mock()
        process.communicate.return_value = (b'lookup output', b'')
        popen.return_value = process
        request = self.factory.post('/cmd_lab/', {'domain': 'example.com', 'os': 'win'})
        request.user = Mock(is_authenticated=True)

        cmd_lab(request)

        popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

    @patch('introduction.views.subprocess.Popen')
    def test_cmd_lab_rejects_shell_metacharacters(self, popen):
        request = self.factory.post('/cmd_lab/', {'domain': 'example.com;whoami', 'os': 'win'})
        request.user = Mock(is_authenticated=True)

        response = cmd_lab(request)

        self.assertEqual(response.status_code, 200)
        self.assertTrue('Invalid domain' in response.content.decode())
        self.assertTrue(not popen.called)
