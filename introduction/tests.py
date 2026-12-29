from django.contrib.auth import get_user_model
from django.test import TestCase
from unittest.mock import patch


class CmdLabCommandInjectionTest(TestCase):
    def test_domain_is_passed_as_data_to_dig(self):
        user = get_user_model().objects.create_user(username='testuser', password='testpass')
        self.client.force_login(user)
        submitted_domain = 'example.com; echo injected'

        with patch('introduction.views.subprocess.Popen') as mock_popen:
            mock_popen.return_value.communicate.return_value = (b'lookup output', b'')
            self.client.post('/cmd_lab', {'domain': submitted_domain})

        mock_popen.assert_called_once()
        args, kwargs = mock_popen.call_args
        self.assertEqual(args[0], ['dig', submitted_domain])
        self.assertIs(kwargs['shell'], False)
