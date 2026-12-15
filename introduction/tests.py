from unittest.mock import Mock, patch
import subprocess
from types import SimpleNamespace

from django.test import RequestFactory
from django.test import TestCase

from introduction import views


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def post_cmd_lab(self, data):
        request = self.factory.post('/cmd_lab', data)
        request.user = SimpleNamespace(is_authenticated=True)
        return views.cmd_lab(request)

    @patch('introduction.views.subprocess.Popen')
    def test_rejects_shell_metacharacters_without_launching_process(self, mock_popen):
        response = self.post_cmd_lab({'domain': 'example.com; whoami', 'os': 'win'})

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Invalid domain', response.content)
        mock_popen.assert_not_called()

    @patch('introduction.views.subprocess.Popen')
    def test_invokes_lookup_with_separate_arguments_and_shell_disabled(self, mock_popen):
        process = Mock()
        process.communicate.return_value = (b'lookup result', b'')
        mock_popen.return_value = process

        response = self.post_cmd_lab({'domain': 'example.com', 'os': 'win'})

        self.assertEqual(response.status_code, 200)
        mock_popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        process.communicate.assert_called_once_with()
