from django.contrib.auth import get_user_model
from django.test import TestCase


class CommandInjectionTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username='testuser', password='testpassword')
        self.client.force_login(user)

    def test_cmd_lab3_rejects_shell_metacharacters(self):
        response = self.client.post('/cmd_lab3', {'domain': 'example.com; whoami'})

        self.assertEqual(response.status_code, 400)

    def test_cmd_lab3_rejects_missing_domain(self):
        response = self.client.post('/cmd_lab3', {'domain': ''})

        self.assertEqual(response.status_code, 400)
