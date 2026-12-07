from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db.models import Q
from django.utils import timezone

from account.models import (
    MULTIDOMAIN_AUTH_FLOW_MAX_AGE_SECONDS,
    MultiDomainAuthFlow,
)


class Command(BaseCommand):
    help = "Delete expired multidomain authentication flows."

    def handle(self, *args, **options):
        cutoff = timezone.now() - timedelta(seconds=MULTIDOMAIN_AUTH_FLOW_MAX_AGE_SECONDS)
        expired_flows = MultiDomainAuthFlow.objects.filter(timestamp_created__lt=cutoff).filter(
            ~Q(status=MultiDomainAuthFlow.Status.CONFIRMED)
            | Q(timestamp_answered__isnull=True)
            | Q(timestamp_answered__lt=cutoff)
        )
        deleted_count, _ = expired_flows.delete()

        self.stdout.write(
            self.style.SUCCESS(
                f"Deleted {deleted_count} expired multidomain authentication flow(s)."
            )
        )
