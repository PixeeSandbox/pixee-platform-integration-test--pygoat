from django.test import TestCase
from django.contrib.auth import get_user_model
from unittest.mock import ANY, call, patch


class CmdLabSecurityTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='cmdtest', password='password')
        self.client.force_login(self.user)

    @patch('introduction.views.subprocess.Popen')
    def test_valid_domains_use_fixed_executables_without_a_shell(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b'lookup output', b'')

        for os_value, executable in (('linux', 'dig'), ('win', 'nslookup')):
            with self.subTest(os=os_value):
                self.client.post('/cmd_lab', {'domain': 'example.com', 'os': os_value})
                self.assertEqual(
                    mock_popen.call_args,
                    call(
                        [executable, 'example.com'],
                        shell=False,
                        stdout=ANY,
                        stderr=ANY,
                    ),
                )

    @patch('introduction.views.subprocess.Popen')
    def test_rejects_malformed_domains(self, mock_popen):
        for domain in ('', 'example.com; id', '-bad.example', 'bad..example'):
            with self.subTest(domain=domain):
                response = self.client.post('/cmd_lab', {'domain': domain, 'os': 'linux'})
                self.assertEqual(response.status_code, 200)
        mock_popen.assert_not_called()

    @patch('introduction.views.subprocess.Popen')
    def test_rejects_unsupported_operating_system(self, mock_popen):
        response = self.client.post('/cmd_lab', {'domain': 'example.com', 'os': 'other'})
        self.assertEqual(response.status_code, 200)
        mock_popen.assert_not_called()
