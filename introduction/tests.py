from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from introduction import views


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def post_cmd_lab(self, domain):
        request = self.factory.post('/cmd_lab/', {'domain': domain, 'os': 'linux'})
        request.user = SimpleNamespace(is_authenticated=True)
        return request

    @patch('introduction.views.render')
    @patch('introduction.views.subprocess.Popen')
    def test_rejects_shell_metacharacters(self, mock_popen, mock_render):
        request = self.post_cmd_lab('example.com; id')

        views.cmd_lab(request)

        mock_popen.assert_not_called()
        mock_render.assert_called_once_with(
            request, 'Lab/CMD/cmd_lab.html', {'output': 'Invalid domain'})

    @patch('introduction.views.render')
    @patch('introduction.views.subprocess.Popen')
    def test_valid_domain_uses_argument_list_without_shell(self, mock_popen, mock_render):
        mock_popen.return_value.communicate.return_value = (b'lookup output', b'')
        request = self.post_cmd_lab('https://www.example.com')

        views.cmd_lab(request)

        mock_popen.assert_called_once()
        args, kwargs = mock_popen.call_args
        self.assertEqual(args[0], ['dig', 'example.com'])
        self.assertIs(kwargs['shell'], False)
