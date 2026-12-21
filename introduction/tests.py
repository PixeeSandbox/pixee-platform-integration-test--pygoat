from types import SimpleNamespace
from unittest.mock import Mock, patch

from django.test import RequestFactory, TestCase

from . import other_views


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def _post_request(self, domain, os_name='linux'):
        request = self.factory.post('/cmd_lab3', {'domain': domain, 'os': os_name})
        request.user = SimpleNamespace(is_authenticated=True)
        return request

    @patch('introduction.other_views.render')
    @patch('introduction.other_views.subprocess.Popen')
    def test_rejects_shell_metacharacters_without_launching_process(self, mock_popen, mock_render):
        other_views.cmd_lab3(self._post_request('example.com; touch /tmp/injected'))

        mock_popen.assert_not_called()
        mock_render.assert_called_once()

    @patch('introduction.other_views.render')
    @patch('introduction.other_views.subprocess.Popen')
    def test_valid_domain_launches_expected_arguments_without_shell(self, mock_popen, mock_render):
        process = Mock()
        process.communicate.return_value = (b'lookup result', b'')
        mock_popen.return_value = process

        for os_name, executable in (('win', 'nslookup'), ('linux', 'dig')):
            with self.subTest(os=os_name):
                mock_popen.reset_mock()
                other_views.cmd_lab3(self._post_request('https://www.example.com', os_name))

                mock_popen.assert_called_once_with(
                    [executable, 'example.com'],
                    shell=False,
                    stdout=other_views.subprocess.PIPE,
                    stderr=other_views.subprocess.PIPE,
                )
