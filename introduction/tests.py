from unittest.mock import Mock, patch

from django.test import RequestFactory, TestCase

from introduction.views import cmd_lab


class CommandLabTests(TestCase):
    def setUp(self):
        self.request_factory = RequestFactory()
        self.user = Mock(is_authenticated=True)

    def test_rejects_shell_metacharacters_without_starting_process(self):
        request = self.request_factory.post(
            '/cmd_lab/', {'domain': 'example.com; touch /tmp/pwned', 'os': 'win'}
        )
        request.user = self.user

        with patch('introduction.views.subprocess.Popen') as popen:
            response = cmd_lab(request)

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()

    def test_valid_domain_uses_argument_list_without_shell(self):
        request = self.request_factory.post(
            '/cmd_lab/', {'domain': 'https://www.example.com', 'os': 'win'}
        )
        request.user = self.user
        process = Mock()
        process.communicate.return_value = (b'lookup output', b'')

        with patch('introduction.views.subprocess.Popen', return_value=process) as popen:
            response = cmd_lab(request)

        self.assertEqual(response.status_code, 200)
        popen.assert_called_once()
        args, kwargs = popen.call_args
        self.assertEqual(args[0], ['nslookup', 'example.com'])
        self.assertIs(kwargs['shell'], False)
