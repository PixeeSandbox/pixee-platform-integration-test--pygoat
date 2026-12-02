from unittest.mock import patch

from django.test import RequestFactory, TestCase

from introduction.views import cmd_lab


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def test_rejects_shell_command_in_domain(self):
        request = self.factory.post('/cmd_lab/', {
            'domain': 'example.com; touch /tmp/pwned',
            'os': 'linux',
        })
        request.user = type('AuthenticatedUser', (), {'is_authenticated': True})()

        with patch('introduction.views.subprocess.Popen') as popen:
            response = cmd_lab(request)

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()
