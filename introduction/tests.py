from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CmdLabSecurityTests(TestCase):
    def test_cmd_lab_rejects_malicious_domain(self):
        user = get_user_model().objects.create_user(username='cmd-lab-test', password='test-password')
        self.client.force_login(user)

        with patch('introduction.views.subprocess.Popen') as popen:
            self.client.post('/cmd_lab', {'domain': 'example.com; touch /tmp/injected', 'os': 'linux'})

        popen.assert_not_called()
