from unittest.mock import patch

from django.test import RequestFactory, TestCase

from .views import cmd_lab


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    @patch('introduction.views.subprocess.Popen')
    def test_cmd_lab_rejects_shell_metacharacters_before_subprocess_execution(self, mock_popen):
        request = self.factory.post('/cmd_lab/', {
            'domain': 'example.com; touch /tmp/command-injection',
            'os': 'linux',
        })
        request.user = type('AuthenticatedUser', (), {'is_authenticated': True})()

        response = cmd_lab(request)

        self.assertEqual(response.status_code, 200)
        mock_popen.assert_not_called()
