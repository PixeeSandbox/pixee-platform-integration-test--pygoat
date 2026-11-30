import subprocess
from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from introduction.views import cmd_lab


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def make_request(self, domain, operating_system):
        request = self.factory.post('/cmd_lab', {'domain': domain, 'os': operating_system})
        request.user = SimpleNamespace(is_authenticated=True)
        return request

    @patch('introduction.views.subprocess.Popen')
    def test_valid_os_values_use_expected_command_arguments(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b'lookup output', b'')

        for operating_system, utility in [('linux', 'dig'), ('win', 'nslookup')]:
            with self.subTest(operating_system=operating_system):
                response = cmd_lab(self.make_request('https://www.example.com', operating_system))

                self.assertEqual(response.status_code, 200)
                mock_popen.assert_called_with(
                    [utility, 'example.com'],
                    shell=False,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                )
                mock_popen.reset_mock()

    @patch('introduction.views.subprocess.Popen')
    def test_invalid_domain_is_rejected_without_running_command(self, mock_popen):
        response = cmd_lab(self.make_request('example.com; id', 'linux'))

        self.assertEqual(response.status_code, 400)
        mock_popen.assert_not_called()

    @patch('introduction.views.subprocess.Popen')
    def test_unsupported_os_is_rejected_without_running_command(self, mock_popen):
        response = cmd_lab(self.make_request('example.com', 'other'))

        self.assertEqual(response.status_code, 400)
        mock_popen.assert_not_called()
