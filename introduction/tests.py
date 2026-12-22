from django.contrib.auth.models import User
from django.test import TestCase


class CommandInjectionTests(TestCase):
    def test_cmd_lab_rejects_shell_injection_domain(self):
        user = User.objects.create_user(username='testuser', password='testpassword')
        self.client.force_login(user)

        response = self.client.post('/cmd_lab', {'domain': 'example.com;whoami'})

        self.assertEqual(response.status_code, 400)
