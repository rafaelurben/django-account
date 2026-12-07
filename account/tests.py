from datetime import timedelta
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

from django.core.management import call_command
from django.test import TestCase as DjangoTestCase
from django.utils import timezone

from account.backends import MicrosoftOAuth2
from account.models import MultiDomainAuthFlow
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


class ClearAccountMultidomainFlowsTests(DjangoTestCase):
    def create_flow(self, **kwargs):
        defaults = {
            "nonce": "nonce",
            "callback_uri": "https://example.com/callback",
            "flow_type": MultiDomainAuthFlow.FlowType.LOGIN,
        }
        defaults.update(kwargs)
        return MultiDomainAuthFlow.objects.create(**defaults)

    def test_command_deletes_expired_flows_but_keeps_recent_flows(self):
        now = timezone.now()
        expired_created = self.create_flow()
        recent_created = self.create_flow()
        expired_confirmed = self.create_flow(status=MultiDomainAuthFlow.Status.CONFIRMED)
        recent_confirmed = self.create_flow(status=MultiDomainAuthFlow.Status.CONFIRMED)

        MultiDomainAuthFlow.objects.filter(uid=expired_created.uid).update(
            timestamp_created=now - timedelta(seconds=121)
        )
        MultiDomainAuthFlow.objects.filter(uid=recent_created.uid).update(
            timestamp_created=now - timedelta(seconds=119)
        )
        MultiDomainAuthFlow.objects.filter(uid=expired_confirmed.uid).update(
            timestamp_created=now - timedelta(seconds=121),
            timestamp_answered=now - timedelta(seconds=121),
        )
        MultiDomainAuthFlow.objects.filter(uid=recent_confirmed.uid).update(
            timestamp_created=now - timedelta(seconds=121),
            timestamp_answered=now - timedelta(seconds=119),
        )

        call_command("clearaccountmultidomainflows", stdout=None)

        self.assertFalse(MultiDomainAuthFlow.objects.filter(uid=expired_created.uid).exists())
        self.assertTrue(MultiDomainAuthFlow.objects.filter(uid=recent_created.uid).exists())
        self.assertFalse(MultiDomainAuthFlow.objects.filter(uid=expired_confirmed.uid).exists())
        self.assertTrue(MultiDomainAuthFlow.objects.filter(uid=recent_confirmed.uid).exists())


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
        self.assertEqual(pop_session_next(request), "https://example.com/")
