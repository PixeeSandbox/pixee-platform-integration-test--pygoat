from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from . import views


class CommandInjectionTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def test_cmd_lab_rejects_injection_shaped_domain_without_process(self):
        request = self.factory.post('/cmd_lab', {
            'domain': 'example.com; touch /tmp/injected',
            'os': 'linux',
        })
        request.user = SimpleNamespace(is_authenticated=True)

        with patch('introduction.views.subprocess.Popen') as popen:
            response = views.cmd_lab(request)

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()

    def test_cmd_lab_passes_valid_hostname_as_argument_without_shell(self):
        request = self.factory.post('/cmd_lab', {
            'domain': 'www.example.com',
            'os': 'linux',
        })
        request.user = SimpleNamespace(is_authenticated=True)

        with patch('introduction.views.subprocess.Popen') as popen:
            popen.return_value.communicate.return_value = (b'lookup output', b'')
            response = views.cmd_lab(request)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'lookup output')
        popen.assert_called_once_with(
            ['dig', 'www.example.com'],
            shell=False,
            stdout=views.subprocess.PIPE,
            stderr=views.subprocess.PIPE,
        )
