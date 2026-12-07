import subprocess
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class CommandInjectionTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username='cmd-test', password='password')
        self.client.force_login(user)
        self.url = reverse('Command Injection Lab')

    @patch('introduction.views.subprocess.Popen')
    def test_valid_domains_use_argument_lists(self, popen):
        process = popen.return_value
        process.communicate.return_value = (b'lookup output', b'')

        for os_choice, executable, domain in (
            ('win', 'nslookup', 'example.com'),
            ('linux', 'dig', 'example.org'),
        ):
            with self.subTest(os=os_choice):
                response = self.client.post(
                    self.url,
                    {'domain': 'https://www.' + domain, 'os': os_choice},
                )

                self.assertEqual(response.status_code, 200)
                popen.assert_called_once_with(
                    [executable, domain],
                    shell=False,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                )
                popen.reset_mock()

    @patch('introduction.views.subprocess.Popen')
    def test_malicious_domain_is_rejected(self, popen):
        response = self.client.post(
            self.url,
            {'domain': 'example.com; touch /tmp/pwned', 'os': 'linux'},
        )

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()
