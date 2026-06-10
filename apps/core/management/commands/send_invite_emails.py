"""
Management command to send invite drip emails to unpaid users.

Sends 3 emails in sequence based on registration age:
  - Week 1 (7+ days): Friendly intro to benefits
  - Week 2 (14+ days): More urgent, what they're missing
  - Final (21+ days): Last reminder before stopping

Each email is idempotent - only sent once per user per type.

Usage:
    python manage.py send_invite_emails
    python manage.py send_invite_emails --dry-run
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone

from datetime import timedelta

from apps.notifications.email_service import (
    send_invite_week1_email,
    send_invite_week2_email,
    send_invite_final_email,
)
from apps.notifications.models import EmailNotification


class Command(BaseCommand):
    help = 'Send invite drip emails to registered users who have not paid.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show which users would receive invites without sending.',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        now = timezone.now()

        # Base queryset: unpaid, non-staff users
        unpaid_users = User.objects.filter(
            is_staff=False,
            is_superuser=False,
            profile__has_paid=False,
        )

        # Define the 3 drip stages
        stages = [
            {
                'name': 'Week 1',
                'type': 'invite_week1',
                'min_days': 7,
                'max_days': 14,
                'send_fn': send_invite_week1_email,
            },
            {
                'name': 'Week 2',
                'type': 'invite_week2',
                'min_days': 14,
                'max_days': 21,
                'send_fn': send_invite_week2_email,
            },
            {
                'name': 'Final',
                'type': 'invite_final',
                'min_days': 21,
                'max_days': None,
                'send_fn': send_invite_final_email,
            },
        ]

        total_sent = 0
        total_failed = 0

        for stage in stages:
            cutoff_min = now - timedelta(days=stage['min_days'])
            filters = {
                'date_joined__lte': cutoff_min,
            }
            if stage['max_days'] is not None:
                cutoff_max = now - timedelta(days=stage['max_days'])
                filters['date_joined__gt'] = cutoff_max

            eligible = unpaid_users.filter(**filters).exclude(
                email_notifications__notification_type=stage['type'],
                email_notifications__sent=True,
            )

            count = eligible.count()

            if count == 0:
                self.stdout.write(f"[{stage['name']}] No users eligible.")
                continue

            self.stdout.write(f"[{stage['name']}] Found {count} user(s) eligible.")

            if dry_run:
                self.stdout.write(self.style.WARNING(f"  [DRY RUN] No emails will be sent."))
                for user in eligible:
                    self.stdout.write(
                        f"  - {user.username} ({user.email}) registered {user.date_joined}"
                    )
                continue

            sent = 0
            failed = 0

            for user in eligible:
                try:
                    notification = stage['send_fn'](user)
                    if notification and notification.sent:
                        sent += 1
                        self.stdout.write(f"  Sent {stage['name']} invite to {user.email}")
                    elif notification is None:
                        self.stdout.write(f"  Skipped {user.email} (already sent)")
                    else:
                        failed += 1
                        self.stdout.write(self.style.ERROR(
                            f"  Failed for {user.email}: {notification.error_message}"
                        ))
                except Exception as e:
                    failed += 1
                    self.stdout.write(self.style.ERROR(f"  Error for {user.email}: {e}"))

            total_sent += sent
            total_failed += failed
            self.stdout.write(f"  [{stage['name']}] Sent: {sent}, Failed: {failed}")

        self.stdout.write(self.style.SUCCESS(
            f'Done. Total sent: {total_sent}, Total failed: {total_failed}'
        ))
