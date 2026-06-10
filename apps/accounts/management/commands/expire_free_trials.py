"""
v3.28: Nightly task that expires 7-day free trials granted via the Django
admin checkbox.

Usage (PythonAnywhere scheduled task at 03:30 UTC, for example):

    python manage.py expire_free_trials

What it does for each `UserProfile` where:
  - is_free_trial = True
  - free_trial_ends_at <= now
  - free_trial_expiry_notified = False
  - has_paid = False    (paid users keep access regardless)
  - is_admin = False    (admins never get trial-expired)

1. Sends the "tu acceso de prueba ha terminado" email via
   `email_service.send_free_trial_expired_email`.
2. On successful send, flips `free_trial_expiry_notified=True` AND
   `is_free_trial=False` so the user reads as "Trial vencido" /
   deactivated in admin, and subsequent runs don't re-email.
3. Access stays gated by the `UserProfile.can_access_content` property
   (checks paid + admin + trial date); flipping `is_free_trial=False`
   makes the deactivation explicit in the UI.

v3.29: now also flips `is_free_trial=False` so the admin sees the user
as fully deactivated (per the "everytime the admin gives a free account
the account gets deactivated" requirement). The admin can re-grant the
trial by re-checking the box, which the model's `save()` override
detects and resets the dates.

Use --dry-run to preview which users would be notified without sending.
"""
import logging

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.accounts.models import UserProfile

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = (
        'Notify users whose 7-day free trial has expired and mark them as '
        'notified so we do not double-email.'
    )

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run', action='store_true',
            help='Preview without sending emails or writing to the DB.',
        )

    def handle(self, *args, **options):
        from apps.notifications import email_service

        dry_run = options['dry_run']
        now = timezone.now()

        qs = UserProfile.objects.filter(
            is_free_trial=True,
            free_trial_ends_at__lte=now,
            free_trial_expiry_notified=False,
            has_paid=False,
            is_admin=False,
        ).select_related('user')

        total = qs.count()
        self.stdout.write(self.style.NOTICE(
            f'Found {total} expired trial(s) pending notification.'
        ))

        if dry_run:
            self.stdout.write(self.style.WARNING('--dry-run: no emails sent, no flags flipped.'))
            for profile in qs[:25]:
                self.stdout.write(
                    f'  would notify: {profile.user.email} '
                    f'(trial ended {profile.free_trial_ends_at:%Y-%m-%d %H:%M})'
                )
            return

        sent = 0
        failed = 0
        for profile in qs:
            try:
                # v3.48: delegate to the single source of truth. The
                # method sends the email + flips both flags atomically,
                # returns None when not eligible (e.g. concurrent
                # expiration already happened via the post_save signal
                # or the PaidUserRequiredMixin hook). The two non-cron
                # paths can drain the queue between cron runs, so the
                # command must tolerate finding zero eligible rows that
                # match the queryset but are no longer eligible inside
                # the loop.
                notification = profile.expire_trial_if_due()
                if notification and notification.sent:
                    sent += 1
                else:
                    failed += 1
            except Exception as exc:
                logger.exception(
                    'Failed to notify user %s of trial expiry: %s',
                    profile.user.email, exc,
                )
                failed += 1

        self.stdout.write(self.style.SUCCESS(
            f'Done: {sent} notified + deactivated, {failed} failed.'
        ))
