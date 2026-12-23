from unittest.mock import patch

from django.test import RequestFactory, TestCase
from types import SimpleNamespace

from introduction import views


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def post_cmd_lab(self, data):
        request = self.factory.post('/cmd_lab', data)
        request.user = SimpleNamespace(is_authenticated=True)
        return views.cmd_lab(request)

    @patch('introduction.views.subprocess.Popen')
    def test_rejects_shell_metacharacters_without_launching_process(self, popen):
        response = self.post_cmd_lab({'domain': 'example.com; whoami', 'os': 'win'})

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Invalid domain', response.content)
        popen.assert_not_called()

    @patch('introduction.views.subprocess.Popen')
    def test_passes_valid_domain_as_argument_without_shell(self, popen):
        popen.return_value.communicate.return_value = (b'lookup output', b'')

        response = self.post_cmd_lab({'domain': 'example.com', 'os': 'win'})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(popen.call_args.args[0], ['nslookup', 'example.com'])
        self.assertFalse(popen.call_args.kwargs.get('shell', False))
