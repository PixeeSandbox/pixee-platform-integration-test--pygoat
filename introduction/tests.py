from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase

import subprocess


class CmdLab3Tests(TestCase):
    def test_domain_is_passed_as_a_single_argument_without_a_shell(self):
        user = get_user_model().objects.create_user(username='testuser', password='testpass')
        self.client.force_login(user)
        domain = 'example.com; touch /tmp/pwned'

        with patch('introduction.other_views.subprocess.Popen') as mocked_popen:
            mocked_popen.return_value.communicate.return_value = (b'lookup result', b'')

            response = self.client.post('/cmd_lab3', {'domain': domain, 'os': 'win'})

        mocked_popen.assert_called_once_with(
            ['nslookup', domain],
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        self.assertEqual(response.status_code, 200)
