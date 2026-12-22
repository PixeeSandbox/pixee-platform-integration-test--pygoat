from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from introduction import views


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.user = SimpleNamespace(is_authenticated=True)

    def test_rejects_shell_metacharacters(self):
        request = self.factory.post('/cmd_lab', {'domain': 'example.com; id', 'os': 'linux'})
        request.user = self.user

        with patch('introduction.views.subprocess.Popen') as popen:
            response = views.cmd_lab(request)

        self.assertContains(response, 'Invalid domain')
        popen.assert_not_called()

    def test_valid_hostname_uses_fixed_lookup_arguments(self):
        request = self.factory.post('/cmd_lab', {'domain': 'example.com', 'os': 'linux'})
        request.user = self.user
        process = SimpleNamespace(communicate=lambda: (b'lookup output', b''))

        with patch('introduction.views.subprocess.Popen', return_value=process) as popen:
            response = views.cmd_lab(request)

        popen.assert_called_once_with(
            ['dig', 'example.com'],
            shell=False,
            stdout=views.subprocess.PIPE,
            stderr=views.subprocess.PIPE,
        )
        self.assertContains(response, 'lookup output')
