"""
v3.72: production verification command for the email pipeline.

Sends a real test email (free-trial-expired template by default) to a chosen
recipient using whatever EMAIL_BACKEND the running settings provide. Useful
to confirm in production that:

1. EMAIL_BACKEND is set to SMTP (not console).
2. EMAIL_HOST_USER + EMAIL_HOST_PASSWORD are valid Gmail App Password creds.
3. The free-trial-expired template renders without missing-context errors.
4. The brand logo is inlined correctly (cid:logo) and resolves in Gmail/Apple
   Mail/Outlook.

Usage on the production server:
    python manage.py send_test_email
    python manage.py send_test_email --to other@example.com
    python manage.py send_test_email --template welcome

Refuses to send if EMAIL_BACKEND is the console backend (which would just
print to stdout instead of sending) unless --allow-console is passed.
"""
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

from apps.notifications.email_service import (
    send_free_trial_expired_email,
    send_welcome_email,
    send_admin_new_registration_email,
)


class Command(BaseCommand):
    help = (
        'Sends a real test email via the configured EMAIL_BACKEND. Use in '
        'production to verify SMTP works after deploy. Defaults to the '
        'free-trial-expired template and admin@yocode.mx as recipient.'
    )

    def add_arguments(self, parser):
        parser.add_argument(
            '--to',
            default=settings.ADMIN_EMAIL,
            help='Recipient email address. Default: settings.ADMIN_EMAIL.',
        )
        parser.add_argument(
            '--template',
            default='free_trial_expired',
            choices=['free_trial_expired', 'welcome', 'admin_new_registration'],
            help='Which template to send. Default: free_trial_expired.',
        )
        parser.add_argument(
            '--allow-console',
            action='store_true',
            help='Allow running with the console backend (for dev verification).',
        )

    def handle(self, *args, **options):
        recipient = options['to']
        template = options['template']
        allow_console = options['allow_console']

        backend = settings.EMAIL_BACKEND
        is_console = 'console' in backend.lower()

        if is_console and not allow_console:
            raise CommandError(
                f"EMAIL_BACKEND is '{backend}' which only prints to stdout. "
                f"Set EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend "
                f"in your .env before running this in production, or pass "
                f"--allow-console to send to stdout anyway."
            )

        self.stdout.write(self.style.NOTICE(
            f"Sending test '{template}' email\n"
            f"  Backend: {backend}\n"
            f"  Host: {settings.EMAIL_HOST}:{settings.EMAIL_PORT} (TLS={settings.EMAIL_USE_TLS})\n"
            f"  User: {settings.EMAIL_HOST_USER}\n"
            f"  From: {settings.DEFAULT_FROM_EMAIL}\n"
            f"  To: {recipient}\n"
        ))

        # Prefer a real user if the recipient already exists so the template
        # context (first_name, etc.) reflects reality. Otherwise get-or-create
        # a throwaway User row so the email_service can persist its
        # EmailNotification log entry (the FK requires a real User). The
        # throwaway is inactive so it can't log in.
        User = get_user_model()
        user = User.objects.filter(email__iexact=recipient).first()
        if user is None:
            username = recipient.split('@')[0] + '_emailtest'
            # Ensure unique username if collision.
            base = username
            i = 1
            while User.objects.filter(username=username).exists():
                i += 1
                username = f'{base}_{i}'
            user = User.objects.create(
                username=username,
                email=recipient,
                first_name='Equipo',
                is_active=False,
            )
            self.stdout.write(self.style.WARNING(
                f"  (no User row matched {recipient}; created throwaway "
                f"inactive user '{username}' to satisfy FK; safe to delete)\n"
            ))

        if template == 'free_trial_expired':
            notification = send_free_trial_expired_email(user)
        elif template == 'welcome':
            notification = send_welcome_email(user)
        elif template == 'admin_new_registration':
            notification = send_admin_new_registration_email(user)
        else:
            raise CommandError(f"Unknown template: {template}")

        # send_welcome_email() is idempotent and may return None (already sent).
        if notification is None:
            self.stdout.write(self.style.WARNING(
                'Email skipped (already sent previously to this user, per idempotency check). '
                'Re-run with a different --to or delete the prior EmailNotification row.'
            ))
            return

        if notification.sent:
            self.stdout.write(self.style.SUCCESS(
                f'Email sent successfully. EmailNotification id={notification.id}, '
                f'sent_at={notification.sent_at}'
            ))
        else:
            raise CommandError(
                f'Email failed to send. EmailNotification id={notification.id}, '
                f'error={notification.error_message}'
            )
