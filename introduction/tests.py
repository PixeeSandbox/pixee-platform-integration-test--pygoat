from unittest.mock import patch

from django.test import RequestFactory, TestCase
from django.contrib.auth.models import User

from introduction.other_views import cmd_lab3


class CmdLab3SecurityTests(TestCase):
    def test_rejects_domain_with_shell_metacharacters(self):
        request = RequestFactory().post('/cmd_lab3', {'domain': 'example.com; id'})
        request.user = User(username='authenticated-user')

        with patch('introduction.other_views.subprocess.Popen') as popen:
            response = cmd_lab3(request)

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()
