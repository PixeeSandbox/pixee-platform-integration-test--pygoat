from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CmdLabTests(TestCase):
    def test_rejects_malformed_domain_without_running_lookup(self):
        user = get_user_model().objects.create_user(username='cmd-lab-test', password='test-password')
        self.client.force_login(user)

        with patch('introduction.views.subprocess.Popen') as process_mock:
            response = self.client.post('/cmd_lab', {'domain': 'example.com; id', 'os': 'linux'})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['output'], 'Invalid domain')
        process_mock.assert_not_called()
