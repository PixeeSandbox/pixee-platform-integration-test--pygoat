import subprocess
from unittest.mock import patch

from django.test import RequestFactory, TestCase
from types import SimpleNamespace

from introduction import views


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def post_cmd_lab(self, data):
        request = self.factory.post('/cmd_lab', data)
        request.user = SimpleNamespace(is_authenticated=True)
        return views.cmd_lab(request)

    @patch('introduction.views.subprocess.Popen')
    def test_rejects_domain_with_shell_metacharacters(self, popen):
        response = self.post_cmd_lab({'domain': 'example.com; touch /tmp/pwned', 'os': 'win'})

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Invalid domain', response.content)
        popen.assert_not_called()

    @patch('introduction.views.subprocess.Popen')
    def test_valid_domains_use_fixed_executables_and_argument_lists(self, popen):
        popen.return_value.communicate.return_value = (b'lookup output', b'')

        for os_choice, expected_command in [('win', ['nslookup', 'example.com']), ('linux', ['dig', 'example.com'])]:
            with self.subTest(os=os_choice):
                popen.reset_mock()
                response = self.post_cmd_lab({'domain': 'https://www.example.com', 'os': os_choice})

                self.assertEqual(response.status_code, 200)
                popen.assert_called_once_with(
                    expected_command,
                    shell=False,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE)
