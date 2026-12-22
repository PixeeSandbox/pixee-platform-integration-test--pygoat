from django.contrib.auth import get_user_model
from django.test import TestCase


class CommandInjectionTests(TestCase):
    def test_cmd_lab3_rejects_shell_metacharacters(self):
        user = get_user_model().objects.create_user(username="cmd_test", password="test-password")
        self.client.force_login(user)

        response = self.client.post("/cmd_lab3", {"domain": "example.com; id", "os": "win"})

        self.assertEqual(response.status_code, 400)
