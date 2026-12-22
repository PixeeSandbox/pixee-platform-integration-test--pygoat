from django.contrib.auth.models import User
from django.test import TestCase
from unittest.mock import patch


class CmdLabTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="testpassword")
        self.client.force_login(self.user)

    @patch("introduction.views.subprocess.Popen")
    def test_cmd_lab_rejects_injection_shaped_domain(self, mock_popen):
        response = self.client.post(
            "/cmd_lab",
            {"domain": "example.com;whoami", "os": "linux"},
        )

        self.assertContains(response, "Invalid domain")
        mock_popen.assert_not_called()
