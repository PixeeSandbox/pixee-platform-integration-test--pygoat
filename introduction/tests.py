from unittest.mock import Mock, patch

from django.test import RequestFactory, TestCase

from introduction.other_views import cmd_lab3


class CmdLab3Tests(TestCase):
    def test_cmd_lab3_rejects_shell_metacharacters_without_starting_subprocess(self):
        request = RequestFactory().post(
            "/cmd_lab3", {"domain": "example.com; touch /tmp/pwned", "os": "win"}
        )
        request.user = Mock(is_authenticated=True)

        with patch("introduction.other_views.subprocess.Popen") as popen:
            response = cmd_lab3(request)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Something went wrong")
        popen.assert_not_called()

    def test_cmd_lab3_uses_argument_list_for_valid_domain(self):
        request = RequestFactory().post(
            "/cmd_lab3", {"domain": "example.com", "os": "win"}
        )
        request.user = Mock(is_authenticated=True)

        with patch("introduction.other_views.subprocess.Popen") as popen:
            popen.return_value.communicate.return_value = (b"result", b"")
            response = cmd_lab3(request)

        self.assertEqual(response.status_code, 200)
        popen.assert_called_once()
        self.assertEqual(popen.call_args.args[0], ["nslookup", "example.com"])
        self.assertFalse(popen.call_args.kwargs["shell"])
