from unittest.mock import Mock, patch

from django.test import RequestFactory, TestCase

from . import other_views


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.request_factory = RequestFactory()

    def test_domain_with_shell_metacharacters_is_rejected(self):
        request = self.request_factory.post('/cmd-lab3/', {'domain': 'example.com;whoami', 'os': 'win'})
        request.user = Mock(is_authenticated=True)

        with patch('introduction.other_views.subprocess.Popen') as popen:
            response = other_views.cmd_lab3(request)

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()

    def test_valid_domain_invokes_dns_utility_without_shell(self):
        request = self.request_factory.post('/cmd-lab3/', {'domain': 'https://www.example.com', 'os': 'win'})
        request.user = Mock(is_authenticated=True)
        process = Mock()
        process.communicate.return_value = (b'answer', b'')

        with patch('introduction.other_views.subprocess.Popen', return_value=process) as popen:
            with patch('introduction.other_views.render') as render:
                other_views.cmd_lab3(request)

        popen.assert_called_once_with(
            ['nslookup', 'example.com'],
            shell=False,
            stdout=other_views.subprocess.PIPE,
            stderr=other_views.subprocess.PIPE,
        )
        render.assert_called_once()
