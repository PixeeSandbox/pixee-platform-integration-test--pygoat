from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from . import other_views


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.request_factory = RequestFactory()

    def _post_request(self, domain):
        request = self.request_factory.post('/cmd_lab3/', {'domain': domain, 'os': 'win'})
        request.user = SimpleNamespace(is_authenticated=True)
        return request

    @patch('introduction.other_views.render')
    @patch('introduction.other_views.subprocess.Popen')
    def test_rejects_invalid_domain_without_starting_process(self, mock_popen, mock_render):
        request = self._post_request('example.com; touch /tmp/injected')
        other_views.cmd_lab3(request)

        mock_popen.assert_not_called()
        mock_render.assert_called_once_with(
            request,
            'Lab/CMD/cmd_lab.html',
            {"output": "Invalid domain"},
        )

    @patch('introduction.other_views.render')
    @patch('introduction.other_views.subprocess.Popen')
    def test_passes_valid_domain_as_argument_without_shell(self, mock_popen, mock_render):
        mock_popen.return_value.communicate.return_value = (b'dns output', b'')
        request = self._post_request('https://www.example.com')

        other_views.cmd_lab3(request)

        mock_popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=other_views.subprocess.PIPE,
            stderr=other_views.subprocess.PIPE,
        )
        mock_render.assert_called_once_with(
            request, 'Lab/CMD/cmd_lab.html', {"output": "dns output"}
        )
