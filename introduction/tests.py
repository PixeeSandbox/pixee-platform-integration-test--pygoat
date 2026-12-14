from django.contrib.auth.models import User
from django.test import RequestFactory, TestCase
from unittest.mock import patch

from introduction import other_views


class CmdLab3Tests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.user = User.objects.create_user(username='testuser', password='password')

    def test_rejects_shell_syntax_in_domain(self):
        request = self.factory.post('/cmd_lab3', {'domain': 'example.com;id', 'os': 'linux'})
        request.user = self.user

        with patch('introduction.other_views.subprocess.Popen') as popen:
            response = other_views.cmd_lab3(request)

        self.assertEqual(response.status_code, 400)
        self.assertIn(b'Invalid domain', response.content)
        popen.assert_not_called()

    def test_valid_hostname_runs_dns_lookup_without_a_shell(self):
        request = self.factory.post('/cmd_lab3', {'domain': 'example.com', 'os': 'linux'})
        request.user = self.user

        with patch('introduction.other_views.subprocess.Popen') as popen:
            popen.return_value.communicate.return_value = (b'DNS lookup output', b'DNS lookup error')
            response = other_views.cmd_lab3(request)

        popen.assert_called_once()
        args, kwargs = popen.call_args
        self.assertEqual(args[0], ['dig', 'example.com'])
        self.assertIs(kwargs['shell'], False)
        self.assertIn(b'DNS lookup outputDNS lookup error', response.content)
