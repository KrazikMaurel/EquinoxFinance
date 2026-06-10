"""
Management command to send engagement reminder emails.

Finds users who last logged in 7+ days ago and sends them
a one-time re-engagement reminder email.

Usage:
    python manage.py send_engagement_reminders
    python manage.py send_engagement_reminders --dry-run
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone

from datetime import timedelta

from apps.notifications.email_service import send_engagement_reminder_email
from apps.notifications.models import EmailNotification


class Command(BaseCommand):
    help = 'Send engagement reminder emails to users who last logged in 7+ days ago.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show which users would receive reminders without sending.',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        cutoff = timezone.now() - timedelta(days=7)

        # Find users who:
        # 1. Have logged in at least once (last_login is not null)
        # 2. Last logged in 7+ days ago
        # 3. Are not staff/superuser
        # 4. Have NOT already received an engagement reminder
        eligible_users = User.objects.filter(
            last_login__isnull=False,
            last_login__lte=cutoff,
            is_staff=False,
            is_superuser=False,
        ).exclude(
            email_notifications__notification_type='engagement_reminder',
            email_notifications__sent=True,
        )

        count = eligible_users.count()

        if count == 0:
            self.stdout.write(self.style.SUCCESS('No users need engagement reminders.'))
            return

        self.stdout.write(f'Found {count} user(s) eligible for engagement reminders.')

        if dry_run:
            self.stdout.write(self.style.WARNING('[DRY RUN] No emails will be sent.'))
            for user in eligible_users:
                self.stdout.write(f'  - {user.username} ({user.email}) last login {user.last_login}')
            return

        sent = 0
        failed = 0

        for user in eligible_users:
            try:
                notification = send_engagement_reminder_email(user)
                if notification and notification.sent:
                    sent += 1
                    self.stdout.write(f'  Sent reminder to {user.email}')
                elif notification is None:
                    self.stdout.write(f'  Skipped {user.email} (already sent)')
                else:
                    failed += 1
                    self.stdout.write(self.style.ERROR(
                        f'  Failed for {user.email}: {notification.error_message}'
                    ))
            except Exception as e:
                failed += 1
                self.stdout.write(self.style.ERROR(f'  Error for {user.email}: {e}'))

        self.stdout.write(self.style.SUCCESS(
            f'Done. Sent: {sent}, Failed: {failed}, Total eligible: {count}'
        ))
