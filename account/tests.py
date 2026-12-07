from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

from account.backends import MicrosoftOAuth2
from account.utils import NEXT_SESSION_KEY, pop_session_next, save_session_next


class MicrosoftOAuth2Tests(TestCase):
    @patch(
        "account.backends.azuread.AzureADOAuth2.extra_data",
        return_value={"access_token": "token"},
    )
    def test_extra_data_uses_email_as_display_name(self, _extra_data):
        backend = object.__new__(MicrosoftOAuth2)

        data = backend.extra_data(None, "stable-id", {"email": "user@example.com"}, {}, {})

        self.assertEqual(data, {"access_token": "token", "display_name": "user@example.com"})


class SessionNextTests(TestCase):
    @patch("account.utils.config.DEFAULT_NEXT_URL", "https://example.com/")
    def test_save_session_next_uses_configured_default(self):
        request = SimpleNamespace(session={}, GET={})

        save_session_next(request)

        self.assertEqual(request.session[NEXT_SESSION_KEY], "https://example.com/")

    @patch("account.utils.config.DEFAULT_NEXT_URL", "https://example.com/")
    def test_pop_session_next_uses_configured_default(self):
        request = SimpleNamespace(session={})

        self.assertEqual(pop_session_next(request), "https://example.com/")
