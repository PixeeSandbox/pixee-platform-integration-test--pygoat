import subprocess
from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from introduction.other_views import cmd_lab3


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    @patch('introduction.other_views.subprocess.Popen')
    def test_cmd_lab3_valid_domain_uses_safe_arguments(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b'lookup output', b'lookup warning')
        request = self.factory.post('/cmd_lab3', {
            'domain': 'https://www.example.com',
            'os': 'linux',
        })
        request.user = SimpleNamespace(is_authenticated=True)

        response = cmd_lab3(request)

        mock_popen.assert_called_once_with(
            ['dig', 'example.com'],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'lookup output')
        self.assertContains(response, 'lookup warning')

    @patch('introduction.other_views.subprocess.Popen')
    def test_cmd_lab3_injection_domain_is_rejected(self, mock_popen):
        request = self.factory.post('/cmd_lab3', {
            'domain': 'example.com; id',
            'os': 'linux',
        })
        request.user = SimpleNamespace(is_authenticated=True)

        response = cmd_lab3(request)

        self.assertEqual(response.status_code, 400)
        mock_popen.assert_not_called()
