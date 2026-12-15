from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase


class CmdLabCommandInjectionTest(TestCase):
    def test_malicious_domain_is_rejected_without_launching_process(self):
        user = get_user_model().objects.create_user(username='testuser', password='testpassword')
        self.client.force_login(user)

        with patch('introduction.views.subprocess.Popen') as popen:
            response = self.client.post('/cmd_lab', {'domain': 'example.com; touch /tmp/pwned'})

        self.assertEqual(response.status_code, 400)
        popen.assert_not_called()
