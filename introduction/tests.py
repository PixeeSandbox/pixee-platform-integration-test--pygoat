from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase

import introduction.views as views


class CmdLabSecurityTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='cmd-test', password='test-password')
        self.client.force_login(self.user)

    def test_rejects_metacharacter_domain_for_both_os_selections(self):
        for os_selection in ('win', 'linux'):
            with self.subTest(os=os_selection):
                with patch('introduction.views.subprocess.Popen') as popen:
                    response = self.client.post('/cmd_lab', {
                        'domain': 'example.com; whoami',
                        'os': os_selection,
                    })

                self.assertEqual(response.status_code, 200)
                self.assertContains(response, 'Invalid domain')
                popen.assert_not_called()

    def test_valid_domain_uses_fixed_executable_and_separate_argument(self):
        for os_selection, executable in (('win', 'nslookup'), ('linux', 'dig')):
            with self.subTest(os=os_selection):
                with patch('introduction.views.subprocess.Popen') as popen:
                    popen.return_value.communicate.return_value = (b'lookup result', b'')
                    response = self.client.post('/cmd_lab', {
                        'domain': 'https://www.example.com',
                        'os': os_selection,
                    })

                self.assertEqual(response.status_code, 200)
                self.assertContains(response, 'lookup result')
                popen.assert_called_once()
                args, kwargs = popen.call_args
                self.assertEqual(args, ([executable, 'example.com'],))
                self.assertNotIn('shell', kwargs)
                self.assertEqual(kwargs['stdout'], views.subprocess.PIPE)
                self.assertEqual(kwargs['stderr'], views.subprocess.PIPE)
