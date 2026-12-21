from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class CommandInjectionTests(TestCase):
    @patch("introduction.views.subprocess.Popen")
    def test_cmd_lab_passes_domain_as_argument(self, mock_popen):
        mock_popen.return_value.communicate.return_value = (b"lookup output", b"")
        user = get_user_model().objects.create_user(username="tester", password="password")
        self.client.force_login(user)
        domain = "example.com; echo injected"

        response = self.client.post(
            reverse("Command Injection Lab"),
            {"domain": domain, "os": "win"},
        )

        self.assertEqual(response.status_code, 200)
        mock_popen.assert_called_once()
        args, kwargs = mock_popen.call_args
        self.assertEqual(args[0], ["nslookup", domain])
        self.assertIs(kwargs["shell"], False)
