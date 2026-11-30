from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import RequestFactory, TestCase

from .views import cmd_lab


class CmdLabTests(TestCase):
    def test_rejects_shell_command_in_domain(self):
        user = get_user_model().objects.create_user(username='cmd_test', password='password')
        request = RequestFactory().post('/cmd_lab', {
            'domain': 'example.com; whoami',
            'os': 'linux',
        })
        request.user = user

        with patch('introduction.views.subprocess.Popen') as popen:
            response = cmd_lab(request)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid domain')
        self.assertFalse(popen.called)
