from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from introduction import views


class CmdLabSecurityTests(TestCase):
    def test_cmd_lab_rejects_domain_with_shell_metacharacters(self):
        request = RequestFactory().post('/cmd_lab', {
            'domain': 'example.com; touch /tmp/injected',
            'os': 'linux',
        })
        request.user = SimpleNamespace(is_authenticated=True)

        with patch('introduction.views.subprocess.Popen') as popen:
            response = views.cmd_lab(request)

        popen.assert_not_called()
        self.assertContains(response, 'Invalid domain')
