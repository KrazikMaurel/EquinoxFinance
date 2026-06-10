"""
Management command to send payment reminder emails.

Finds users who registered 24+ hours ago but haven't paid,
and sends them a one-time reminder email.

Usage:
    python manage.py send_payment_reminders
    python manage.py send_payment_reminders --dry-run
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone

from datetime import timedelta

from apps.notifications.email_service import send_payment_reminder_email
from apps.notifications.models import EmailNotification


class Command(BaseCommand):
    help = 'Send payment reminder emails to users who registered 24+ hours ago without paying.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show which users would receive reminders without sending.',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        cutoff = timezone.now() - timedelta(hours=24)

        # Find users who:
        # 1. Registered 24+ hours ago
        # 2. Have NOT paid (profile.has_paid = False)
        # 3. Have NOT already received a payment reminder
        # 4. Are not staff/superuser
        eligible_users = User.objects.filter(
            date_joined__lte=cutoff,
            is_staff=False,
            is_superuser=False,
            profile__has_paid=False,
        ).exclude(
            email_notifications__notification_type='payment_reminder',
            email_notifications__sent=True,
        )

        count = eligible_users.count()

        if count == 0:
            self.stdout.write(self.style.SUCCESS('No users need payment reminders.'))
            return

        self.stdout.write(f'Found {count} user(s) eligible for payment reminders.')

        if dry_run:
            self.stdout.write(self.style.WARNING('[DRY RUN] No emails will be sent.'))
            for user in eligible_users:
                self.stdout.write(f'  - {user.username} ({user.email}) registered {user.date_joined}')
            return

        sent = 0
        failed = 0

        for user in eligible_users:
            try:
                notification = send_payment_reminder_email(user)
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
