from django.test import TestCase, RequestFactory
from django.contrib.auth.models import User
from unittest.mock import patch

from .views import cmd_lab


class CmdLabCommandInjectionTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.user = User.objects.create_user(username='testuser', password='password')

    @patch('introduction.views.subprocess.Popen')
    def test_cmd_lab_rejects_shell_metacharacters(self, mock_popen):
        request = self.factory.post('/cmd_lab/', {
            'domain': 'example.com; touch /tmp/injected',
            'os': 'linux',
        })
        request.user = self.user

        cmd_lab(request)

        mock_popen.assert_not_called()
