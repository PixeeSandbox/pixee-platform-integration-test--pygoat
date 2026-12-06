from django.test import TestCase, RequestFactory
from django.contrib.auth import get_user_model
from unittest.mock import patch

from .views import cmd_lab


class CmdLabTests(TestCase):
    def test_cmd_lab_rejects_malicious_domain(self):
        user = get_user_model().objects.create_user(username='testuser', password='testpass')
        request = RequestFactory().post('/cmd_lab', {
            'domain': 'example.com; touch /tmp/injected',
            'os': 'linux',
        })
        request.user = user

        with patch('introduction.views.subprocess.Popen') as popen:
            response = cmd_lab(request)

        popen.assert_not_called()
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Invalid domain', response.content)
