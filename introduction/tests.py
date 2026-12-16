from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from introduction import views


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def test_rejects_domain_with_shell_metacharacters(self):
        request = self.factory.post('/cmd_lab/', {
            'domain': 'example.com; touch /tmp/injected',
            'os': 'win',
        })
        request.user = SimpleNamespace(is_authenticated=True)

        with patch('introduction.views.subprocess.Popen') as popen:
            response = views.cmd_lab(request)

        self.assertContains(response, 'Invalid domain')
        popen.assert_not_called()

    def test_valid_domain_uses_argument_list_without_shell(self):
        request = self.factory.post('/cmd_lab/', {
            'domain': 'example.com',
            'os': 'win',
        })
        request.user = SimpleNamespace(is_authenticated=True)
        process = SimpleNamespace(communicate=lambda: (b'lookup output', b''))

        with patch('introduction.views.subprocess.Popen', return_value=process) as popen:
            response = views.cmd_lab(request)

        self.assertContains(response, 'lookup output')
        popen.assert_called_once()
        args, kwargs = popen.call_args
        self.assertEqual(args, (['nslookup', 'example.com'],))
        self.assertIs(kwargs['shell'], False)
        self.assertIs(kwargs['stdout'], views.subprocess.PIPE)
        self.assertIs(kwargs['stderr'], views.subprocess.PIPE)
