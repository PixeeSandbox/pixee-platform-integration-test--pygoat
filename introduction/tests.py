from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from introduction import views


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def test_rejects_malicious_domain_without_subprocess(self):
        request = self.factory.post('/cmd_lab', {
            'domain': 'example.com; touch /tmp/pwned',
            'os': 'linux',
        })
        request.user = SimpleNamespace(is_authenticated=True)

        with patch('introduction.views.subprocess.Popen') as popen:
            response = views.cmd_lab(request)

        popen.assert_not_called()
        self.assertContains(response, 'Invalid domain')

    def test_passes_valid_hostname_as_argument_and_renders_output(self):
        request = self.factory.post('/cmd_lab', {
            'domain': 'https://www.example.com',
            'os': 'linux',
        })
        request.user = SimpleNamespace(is_authenticated=True)
        process = SimpleNamespace(communicate=lambda: (b'Name: example.com', b'Lookup complete'))

        with patch('introduction.views.subprocess.Popen', return_value=process) as popen:
            response = views.cmd_lab(request)

        popen.assert_called_once_with(
            ['dig', 'example.com'],
            shell=False,
            stdout=views.subprocess.PIPE,
            stderr=views.subprocess.PIPE,
        )
        self.assertContains(response, 'Name: example.com')
        self.assertContains(response, 'Lookup complete')
