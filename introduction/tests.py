from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from introduction import views


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.user = SimpleNamespace(is_authenticated=True)

    @patch('introduction.views.subprocess.Popen')
    def test_rejects_shell_metacharacters_without_launching_process(self, popen):
        request = self.factory.post('/cmd_lab', {'domain': 'example.com; touch /tmp/pwned', 'os': 'win'})
        request.user = self.user

        response = views.cmd_lab(request)

        self.assertEqual(response.status_code, 200)
        popen.assert_not_called()

    @patch('introduction.views.subprocess.Popen')
    def test_invokes_dns_utility_with_validated_domain_without_shell(self, popen):
        process = popen.return_value
        process.communicate.return_value = (b'answer', b'')

        for os_value, executable in (('win', 'nslookup'), ('linux', 'dig')):
            with self.subTest(os=os_value):
                request = self.factory.post('/cmd_lab', {'domain': 'https://www.example.com', 'os': os_value})
                request.user = self.user

                response = views.cmd_lab(request)

                self.assertEqual(response.status_code, 200)
                popen.assert_called_with(
                    [executable, 'example.com'],
                    shell=False,
                    stdout=views.subprocess.PIPE,
                    stderr=views.subprocess.PIPE,
                )
