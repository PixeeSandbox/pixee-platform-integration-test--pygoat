from django.test import TestCase
from django.contrib.auth import get_user_model
from unittest.mock import patch


class CommandInjectionTests(TestCase):
    def test_cmd_lab3_rejects_shell_metacharacters(self):
        user = get_user_model().objects.create_user(username="testuser", password="password")
        self.client.force_login(user)

        with patch("introduction.other_views.subprocess.Popen") as popen:
            self.client.post("/cmd_lab3", {"domain": "example.com;whoami", "os": "win"})

        popen.assert_not_called()
