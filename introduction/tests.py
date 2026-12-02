from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from . import views


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def post_request(self, domain, os='unix'):
        request = self.factory.post('/cmd_lab/', {'domain': domain, 'os': os})
        request.user = SimpleNamespace(is_authenticated=True)
        return request

    @patch('introduction.views.subprocess.Popen')
    def test_rejects_shell_metacharacters(self, popen):
        request = self.post_request('example.com; touch /tmp/injected')

        response = views.cmd_lab(request)

        self.assertEqual(response.status_code, 200)
        popen.assert_not_called()

    @patch('introduction.views.subprocess.Popen')
    def test_uses_argument_list_for_valid_hostname(self, popen):
        popen.return_value.communicate.return_value = (b'lookup output', b'')
        request = self.post_request('example.com', os='win')

        response = views.cmd_lab(request)

        self.assertEqual(response.status_code, 200)
        args, kwargs = popen.call_args
        self.assertEqual(args[0], ['nslookup', 'example.com'])
        self.assertEqual(len(args[0]), 2)
        self.assertIs(kwargs['shell'], False)
