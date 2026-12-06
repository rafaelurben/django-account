from unittest import TestCase
from unittest.mock import patch

from account.backends import MicrosoftOAuth2


class MicrosoftOAuth2Tests(TestCase):
    @patch(
        "account.backends.azuread.AzureADOAuth2.extra_data",
        return_value={"access_token": "token"},
    )
    def test_extra_data_uses_email_as_display_name(self, _extra_data):
        backend = object.__new__(MicrosoftOAuth2)

        data = backend.extra_data(None, "stable-id", {"email": "user@example.com"}, {}, {})

        self.assertEqual(data, {"access_token": "token", "display_name": "user@example.com"})
