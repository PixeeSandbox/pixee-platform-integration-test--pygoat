from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class CmdLab3Tests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username='cmdtest', password='password')
        self.client.force_login(user)

    def test_cmd_lab3_valid_domain_passes_arguments_and_renders_output(self):
        with patch('introduction.other_views.subprocess.Popen') as mock_popen:
            mock_popen.return_value.communicate.return_value = (b'lookup result', b'')

            response = self.client.post(reverse('Command Injection Lab 3'), {
                'domain': 'example.com',
                'os': 'win',
            })

        self.assertEqual(response.status_code, 200)
        args, kwargs = mock_popen.call_args
        self.assertEqual(args[0], ['nslookup', 'example.com'])
        self.assertFalse(kwargs['shell'])
        self.assertContains(response, 'lookup result')

    def test_cmd_lab3_malicious_domain_is_rejected(self):
        with patch('introduction.other_views.subprocess.Popen') as mock_popen:
            response = self.client.post(reverse('Command Injection Lab 3'), {
                'domain': 'example.com; whoami',
                'os': 'win',
            })

        self.assertEqual(response.status_code, 400)
        mock_popen.assert_not_called()
