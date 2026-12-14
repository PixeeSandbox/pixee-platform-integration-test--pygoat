from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, TestCase

from . import views


class CmdLabTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def post_cmd_lab(self, domain, os="linux"):
        request = self.factory.post("/cmd_lab/", {"domain": domain, "os": os})
        request.user = SimpleNamespace(is_authenticated=True)
        return views.cmd_lab(request)

    @patch("introduction.views.subprocess.Popen")
    def test_cmd_lab_rejects_shell_syntax(self, popen):
        self.post_cmd_lab("example.com; touch /tmp/injected")

        popen.assert_not_called()

    @patch("introduction.views.subprocess.Popen")
    def test_cmd_lab_runs_dig_with_validated_hostname(self, popen):
        popen.return_value.communicate.return_value = (b"lookup result", b"")

        self.post_cmd_lab("https://www.example.com")

        popen.assert_called_once_with(
            ["dig", "example.com"],
            shell=False,
            stdout=views.subprocess.PIPE,
            stderr=views.subprocess.PIPE,
        )
