"""
Tests for YoCode email notification system.
Covers: welcome emails, payment reminders, admin alerts, management command,
and integration tests for registration and payment flows.
"""
from datetime import timedelta
from decimal import Decimal
from io import StringIO
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core import mail
from django.test import TestCase, Client, override_settings
from django.urls import reverse
from django.utils import timezone

from apps.notifications.email_service import (
    send_admin_new_payment_email,
    send_admin_new_registration_email,
    send_engagement_reminder_email,
    send_invite_final_email,
    send_invite_week1_email,
    send_invite_week2_email,
    send_payment_reminder_email,
    send_welcome_email,
)
from apps.notifications.models import EmailNotification
from apps.payments.models import Payment


@override_settings(
    EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
    SITE_URL='http://localhost:8000',
    DEFAULT_FROM_EMAIL='YoCode <admin@yocode.mx>',
    ADMIN_EMAIL='admin@yocode.mx',
    COURSE_PRICE_DISPLAY='$599',
)
class WelcomeEmailTests(TestCase):
    """Tests for send_welcome_email."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
            first_name='Carlos',
        )

    def test_welcome_email_sent(self):
        """Welcome email is sent and recorded."""
        notification = send_welcome_email(self.user)

        self.assertIsNotNone(notification)
        self.assertTrue(notification.sent)
        self.assertEqual(notification.notification_type, 'welcome')
        self.assertEqual(notification.recipient_email, 'test@example.com')
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('Bienvenid@', mail.outbox[0].subject)

    def test_welcome_email_html_content(self):
        """Welcome email contains expected HTML content."""
        send_welcome_email(self.user)

        self.assertEqual(len(mail.outbox), 1)
        html_content = mail.outbox[0].alternatives[0][0]
        self.assertIn('Carlos', html_content)
        self.assertIn('Equinox Finance', html_content)
        self.assertIn('/pagos/checkout/', html_content)

    def test_welcome_email_idempotent(self):
        """Welcome email is not sent twice to the same user."""
        send_welcome_email(self.user)
        result = send_welcome_email(self.user)

        self.assertIsNone(result)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(
            EmailNotification.objects.filter(
                user=self.user, notification_type='welcome', sent=True
            ).count(),
            1,
        )

    def test_welcome_email_uses_username_when_no_first_name(self):
        """Falls back to username when first_name is empty."""
        self.user.first_name = ''
        self.user.save()
        send_welcome_email(self.user)

        html_content = mail.outbox[0].alternatives[0][0]
        self.assertIn('testuser', html_content)

    def test_welcome_email_failure_logged(self):
        """Email send failures are recorded in the notification."""
        with patch('apps.notifications.email_service.EmailMultiAlternatives.send',
                   side_effect=Exception('SMTP error')):
            notification = send_welcome_email(self.user)

        self.assertFalse(notification.sent)
        self.assertIn('SMTP error', notification.error_message)
        self.assertEqual(len(mail.outbox), 0)


@override_settings(
    EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
    SITE_URL='http://localhost:8000',
    DEFAULT_FROM_EMAIL='YoCode <admin@yocode.mx>',
    ADMIN_EMAIL='admin@yocode.mx',
    COURSE_PRICE_DISPLAY='$599',
)
class PaymentReminderEmailTests(TestCase):
    """Tests for send_payment_reminder_email."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
            first_name='María',
        )

    def test_payment_reminder_sent(self):
        """Payment reminder email is sent and recorded."""
        notification = send_payment_reminder_email(self.user)

        self.assertIsNotNone(notification)
        self.assertTrue(notification.sent)
        self.assertEqual(notification.notification_type, 'payment_reminder')
        self.assertEqual(len(mail.outbox), 1)

    def test_payment_reminder_content(self):
        """Reminder includes price and checkout URL."""
        send_payment_reminder_email(self.user)

        html_content = mail.outbox[0].alternatives[0][0]
        self.assertIn('$599', html_content)
        self.assertIn('/pagos/checkout/', html_content)

    def test_payment_reminder_idempotent(self):
        """Payment reminder is not sent twice to the same user."""
        send_payment_reminder_email(self.user)
        result = send_payment_reminder_email(self.user)

        self.assertIsNone(result)
        self.assertEqual(len(mail.outbox), 1)


@override_settings(
    EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
    SITE_URL='http://localhost:8000',
    DEFAULT_FROM_EMAIL='YoCode <admin@yocode.mx>',
    ADMIN_EMAIL='admin@yocode.mx',
)
class AdminPaymentEmailTests(TestCase):
    """Tests for send_admin_new_payment_email."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='paiduser',
            email='paid@example.com',
            password='testpass123',
            first_name='Ana',
            last_name='García',
        )
        self.payment = Payment.objects.create(
            user=self.user,
            amount=Decimal('1999.00'),
            currency='MXN',
            status='completed',
            stripe_payment_intent_id='pi_test123',
        )

    def test_admin_email_sent(self):
        """Admin email is sent when payment is made."""
        notification = send_admin_new_payment_email(self.user, self.payment)

        self.assertTrue(notification.sent)
        self.assertEqual(notification.notification_type, 'admin_alert')
        self.assertEqual(notification.recipient_email, 'admin@yocode.mx')
        self.assertEqual(len(mail.outbox), 1)

    def test_admin_email_contains_payment_details(self):
        """Admin email includes user and payment information."""
        send_admin_new_payment_email(self.user, self.payment)

        html_content = mail.outbox[0].alternatives[0][0]
        self.assertIn('Ana', html_content)
        self.assertIn('paid@example.com', html_content)
        self.assertIn('1999', html_content)
        self.assertIn('MXN', html_content)

    def test_admin_email_subject_includes_user(self):
        """Admin email subject contains user info."""
        send_admin_new_payment_email(self.user, self.payment)

        self.assertIn('Ana', mail.outbox[0].subject)


@override_settings(
    EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
    SITE_URL='http://localhost:8000',
    DEFAULT_FROM_EMAIL='YoCode <admin@yocode.mx>',
    ADMIN_EMAIL='admin@yocode.mx',
)
class AdminRegistrationEmailTests(TestCase):
    """Tests for send_admin_new_registration_email."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='newuser',
            email='newuser@example.com',
            password='testpass123',
            first_name='Luis',
            last_name='Ramírez',
        )

    def test_admin_registration_email_sent(self):
        """Admin email is sent when a new user registers."""
        notification = send_admin_new_registration_email(self.user)

        self.assertTrue(notification.sent)
        self.assertEqual(notification.notification_type, 'admin_alert')
        self.assertEqual(notification.recipient_email, 'admin@yocode.mx')
        self.assertEqual(len(mail.outbox), 1)

    def test_admin_registration_email_contains_user_details(self):
        """Admin registration email includes user name, email, and username."""
        send_admin_new_registration_email(self.user)

        html_content = mail.outbox[0].alternatives[0][0]
        self.assertIn('Luis', html_content)
        self.assertIn('newuser@example.com', html_content)
        self.assertIn('newuser', html_content)

    def test_admin_registration_email_subject_includes_user(self):
        """Admin registration email subject contains user info."""
        send_admin_new_registration_email(self.user)

        self.assertIn('Nuevo usuario registrado', mail.outbox[0].subject)
        self.assertIn('Luis', mail.outbox[0].subject)

    def test_admin_registration_email_includes_method(self):
        """Admin registration email shows the registration method."""
        send_admin_new_registration_email(self.user, registration_method='Google OAuth')

        html_content = mail.outbox[0].alternatives[0][0]
        self.assertIn('Google OAuth', html_content)

    def test_admin_registration_email_default_method(self):
        """Default registration method is Email/Contraseña."""
        send_admin_new_registration_email(self.user)

        html_content = mail.outbox[0].alternatives[0][0]
        self.assertIn('Email/', html_content)

    def test_admin_registration_email_includes_admin_url(self):
        """Admin registration email includes link to user management."""
        send_admin_new_registration_email(self.user)

        html_content = mail.outbox[0].alternatives[0][0]
        self.assertIn('/administracion/usuarios/', html_content)

    def test_admin_registration_email_failure_handled(self):
        """Email send failure is recorded, not raised."""
        with patch('apps.notifications.email_service.EmailMultiAlternatives.send',
                   side_effect=Exception('SMTP timeout')):
            notification = send_admin_new_registration_email(self.user)

        self.assertFalse(notification.sent)
        self.assertIn('SMTP timeout', notification.error_message)


@override_settings(
    EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
    SITE_URL='http://localhost:8000',
    DEFAULT_FROM_EMAIL='YoCode <admin@yocode.mx>',
    ADMIN_EMAIL='admin@yocode.mx',
    COURSE_PRICE_DISPLAY='$599',
)
class SendPaymentRemindersCommandTests(TestCase):
    """Tests for the send_payment_reminders management command."""

    def setUp(self):
        from django.core.management import call_command
        self.call_command = call_command

        # User who registered 25 hours ago and hasn't paid
        self.eligible_user = User.objects.create_user(
            username='eligible',
            email='eligible@example.com',
            password='testpass123',
        )
        self.eligible_user.date_joined = timezone.now() - timedelta(hours=25)
        self.eligible_user.save()

        # User who registered 25 hours ago but HAS paid
        self.paid_user = User.objects.create_user(
            username='paiduser',
            email='paid@example.com',
            password='testpass123',
        )
        self.paid_user.date_joined = timezone.now() - timedelta(hours=25)
        self.paid_user.save()
        self.paid_user.profile.has_paid = True
        self.paid_user.profile.save()

        # User who registered only 2 hours ago (too recent)
        self.recent_user = User.objects.create_user(
            username='recent',
            email='recent@example.com',
            password='testpass123',
        )
        self.recent_user.date_joined = timezone.now() - timedelta(hours=2)
        self.recent_user.save()

        # Staff user (should be excluded)
        self.staff_user = User.objects.create_user(
            username='staffuser',
            email='staff@example.com',
            password='testpass123',
            is_staff=True,
        )
        self.staff_user.date_joined = timezone.now() - timedelta(hours=25)
        self.staff_user.save()

    def test_sends_to_eligible_users(self):
        """Command sends reminders to eligible unpaid users."""
        out = StringIO()
        self.call_command('send_payment_reminders', stdout=out)

        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ['eligible@example.com'])

    def test_skips_paid_users(self):
        """Command does not send reminders to users who have paid."""
        out = StringIO()
        self.call_command('send_payment_reminders', stdout=out)

        recipients = [m.to[0] for m in mail.outbox]
        self.assertNotIn('paid@example.com', recipients)

    def test_skips_recent_users(self):
        """Command does not send reminders to users registered less than 24h ago."""
        out = StringIO()
        self.call_command('send_payment_reminders', stdout=out)

        recipients = [m.to[0] for m in mail.outbox]
        self.assertNotIn('recent@example.com', recipients)

    def test_skips_staff_users(self):
        """Command excludes staff users."""
        out = StringIO()
        self.call_command('send_payment_reminders', stdout=out)

        recipients = [m.to[0] for m in mail.outbox]
        self.assertNotIn('staff@example.com', recipients)

    def test_dry_run_sends_nothing(self):
        """Dry run mode shows eligible users but sends no emails."""
        out = StringIO()
        self.call_command('send_payment_reminders', '--dry-run', stdout=out)

        self.assertEqual(len(mail.outbox), 0)
        output = out.getvalue()
        self.assertIn('eligible@example.com', output)
        self.assertIn('DRY RUN', output)

    def test_no_eligible_users(self):
        """Command reports when no users need reminders."""
        # Make the only eligible user paid
        self.eligible_user.profile.has_paid = True
        self.eligible_user.profile.save()

        out = StringIO()
        self.call_command('send_payment_reminders', stdout=out)

        self.assertEqual(len(mail.outbox), 0)
        self.assertIn('No users need payment reminders', out.getvalue())


@override_settings(
    EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
    SITE_URL='http://localhost:8000',
    DEFAULT_FROM_EMAIL='YoCode <admin@yocode.mx>',
    ADMIN_EMAIL='admin@yocode.mx',
    COURSE_PRICE_DISPLAY='$599',
    COURSE_PRICE_AMOUNT=Decimal('1999.00'),
    COURSE_CURRENCY='MXN',
)
class RegistrationWelcomeEmailIntegrationTests(TestCase):
    """
    Integration tests: verify that a welcome email is sent when a new user
    registers through the registration view (full HTTP flow).
    """

    def setUp(self):
        self.client = Client()
        self.register_url = reverse('accounts:register')

    def test_registration_sends_welcome_email(self):
        """Registration view triggers a welcome email and admin notification."""
        data = {
            'first_name': 'Roberto',
            'last_name': 'Hernández',
            'email': 'roberto@example.com',
            'password': 'securepass123',
            'password_confirm': 'securepass123',
        }
        response = self.client.post(self.register_url, data)

        # Registration should redirect (302) to checkout
        self.assertEqual(response.status_code, 302)

        # Welcome email + admin registration notification
        self.assertEqual(len(mail.outbox), 2)
        # First email is welcome
        self.assertIn('Bienvenid@', mail.outbox[0].subject)
        self.assertEqual(mail.outbox[0].to, ['roberto@example.com'])
        # Second email is admin notification
        self.assertIn('Nuevo usuario registrado', mail.outbox[1].subject)
        self.assertEqual(mail.outbox[1].to, ['admin@yocode.mx'])

    def test_registration_welcome_email_has_html_content(self):
        """Welcome email sent during registration contains expected HTML."""
        data = {
            'first_name': 'Lucía',
            'last_name': 'Pérez',
            'email': 'lucia@example.com',
            'password': 'securepass123',
            'password_confirm': 'securepass123',
        }
        self.client.post(self.register_url, data)

        self.assertEqual(len(mail.outbox), 2)
        html_content = mail.outbox[0].alternatives[0][0]
        self.assertIn('Lucía', html_content)
        self.assertIn('Equinox Finance', html_content)
        self.assertIn('/pagos/checkout/', html_content)

    def test_registration_welcome_email_recorded_in_db(self):
        """Welcome email sent during registration is recorded in EmailNotification."""
        data = {
            'first_name': 'Diego',
            'last_name': 'Martínez',
            'email': 'diego@example.com',
            'password': 'securepass123',
            'password_confirm': 'securepass123',
        }
        self.client.post(self.register_url, data)

        user = User.objects.get(email='diego@example.com')
        notification = EmailNotification.objects.filter(
            user=user, notification_type='welcome', sent=True
        )
        self.assertEqual(notification.count(), 1)

    def test_registration_welcome_email_not_sent_twice(self):
        """If send_welcome_email is called again, welcome email is not duplicated."""
        data = {
            'first_name': 'Elena',
            'last_name': 'Gómez',
            'email': 'elena@example.com',
            'password': 'securepass123',
            'password_confirm': 'securepass123',
        }
        self.client.post(self.register_url, data)
        self.assertEqual(len(mail.outbox), 2)  # welcome + admin notification

        # Manually call send_welcome_email again
        user = User.objects.get(email='elena@example.com')
        result = send_welcome_email(user)
        self.assertIsNone(result)
        self.assertEqual(len(mail.outbox), 2)  # Still only 2

    def test_registration_succeeds_even_if_email_fails(self):
        """Registration completes even if emails fail to send."""
        with patch('apps.notifications.email_service.EmailMultiAlternatives.send',
                   side_effect=Exception('SMTP connection refused')):
            data = {
                'first_name': 'Pablo',
                'last_name': 'Ruiz',
                'email': 'pablo@example.com',
                'password': 'securepass123',
                'password_confirm': 'securepass123',
            }
            response = self.client.post(self.register_url, data)

        # Registration should still succeed (302 redirect)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(email='pablo@example.com').exists())

        # Welcome email was attempted but failed - recorded in DB
        notification = EmailNotification.objects.get(
            user__email='pablo@example.com', notification_type='welcome'
        )
        self.assertFalse(notification.sent)
        self.assertIn('SMTP connection refused', notification.error_message)

        # Admin notification was also attempted but failed
        admin_notification = EmailNotification.objects.filter(
            notification_type='admin_alert',
            recipient_email='admin@yocode.mx',
        ).last()
        self.assertFalse(admin_notification.sent)


@override_settings(
    EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
    SITE_URL='http://localhost:8000',
    DEFAULT_FROM_EMAIL='YoCode <admin@yocode.mx>',
    ADMIN_EMAIL='admin@yocode.mx',
    COURSE_PRICE_DISPLAY='$599',
    COURSE_PRICE_AMOUNT=Decimal('1999.00'),
    COURSE_CURRENCY='MXN',
)
class AdminPaymentEmailIntegrationTests(TestCase):
    """
    Integration tests: verify that an admin notification email is sent
    when a user completes payment (simulating the webhook flow).
    """

    def setUp(self):
        self.user = User.objects.create_user(
            username='buyer',
            email='buyer@example.com',
            password='testpass123',
            first_name='Sofía',
            last_name='López',
        )

    def test_admin_email_sent_after_payment(self):
        """Admin receives email when payment is completed via webhook handler."""
        payment = Payment.objects.create(
            user=self.user,
            amount=Decimal('1999.00'),
            currency='MXN',
            status='completed',
            stripe_payment_intent_id='pi_integration_test',
        )
        notification = send_admin_new_payment_email(self.user, payment)

        self.assertTrue(notification.sent)
        self.assertEqual(notification.notification_type, 'admin_alert')
        self.assertEqual(notification.recipient_email, 'admin@yocode.mx')
        self.assertEqual(len(mail.outbox), 1)

    def test_admin_email_contains_user_and_payment_info(self):
        """Admin email includes the student name, email, amount, and currency."""
        payment = Payment.objects.create(
            user=self.user,
            amount=Decimal('1999.00'),
            currency='MXN',
            status='completed',
            stripe_payment_intent_id='pi_integration_detail',
        )
        send_admin_new_payment_email(self.user, payment)

        html_content = mail.outbox[0].alternatives[0][0]
        self.assertIn('Sofía', html_content)
        self.assertIn('buyer@example.com', html_content)
        self.assertIn('1999', html_content)
        self.assertIn('MXN', html_content)
        self.assertIn('Nuevo pago recibido', html_content)

    def test_admin_email_subject_contains_user_name(self):
        """Admin email subject includes the paying user's name."""
        payment = Payment.objects.create(
            user=self.user,
            amount=Decimal('1999.00'),
            currency='MXN',
            status='completed',
            stripe_payment_intent_id='pi_integration_subject',
        )
        send_admin_new_payment_email(self.user, payment)

        subject = mail.outbox[0].subject
        self.assertIn('Nuevo pago recibido', subject)
        self.assertIn('Sofía', subject)

    def test_admin_email_includes_admin_panel_link(self):
        """Admin email has a link to view payment in admin panel."""
        payment = Payment.objects.create(
            user=self.user,
            amount=Decimal('1999.00'),
            currency='MXN',
            status='completed',
            stripe_payment_intent_id='pi_integration_link',
        )
        send_admin_new_payment_email(self.user, payment)

        html_content = mail.outbox[0].alternatives[0][0]
        self.assertIn(f'/admin/payments/payment/{payment.id}/change/', html_content)

    def test_admin_email_failure_does_not_crash(self):
        """Admin email failure is gracefully handled (non-blocking)."""
        payment = Payment.objects.create(
            user=self.user,
            amount=Decimal('1999.00'),
            currency='MXN',
            status='completed',
            stripe_payment_intent_id='pi_integration_fail',
        )

        with patch('apps.notifications.email_service.EmailMultiAlternatives.send',
                   side_effect=Exception('Network timeout')):
            notification = send_admin_new_payment_email(self.user, payment)

        self.assertFalse(notification.sent)
        self.assertIn('Network timeout', notification.error_message)

    def test_multiple_payments_send_multiple_admin_emails(self):
        """Each payment triggers its own admin notification."""
        payment1 = Payment.objects.create(
            user=self.user,
            amount=Decimal('1999.00'),
            currency='MXN',
            status='completed',
            stripe_payment_intent_id='pi_multi_1',
        )
        payment2 = Payment.objects.create(
            user=self.user,
            amount=Decimal('1999.00'),
            currency='MXN',
            status='completed',
            stripe_payment_intent_id='pi_multi_2',
        )

        send_admin_new_payment_email(self.user, payment1)
        send_admin_new_payment_email(self.user, payment2)

        self.assertEqual(len(mail.outbox), 2)
        self.assertEqual(
            EmailNotification.objects.filter(notification_type='admin_alert').count(), 2
        )


@override_settings(
    EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
    SITE_URL='http://localhost:8000',
    DEFAULT_FROM_EMAIL='YoCode <admin@yocode.mx>',
    ADMIN_EMAIL='admin@yocode.mx',
)
class EmailNotificationModelTests(TestCase):
    """Tests for the EmailNotification model."""

    def test_notification_str_sent(self):
        """Sent notification shows checkmark."""
        notification = EmailNotification.objects.create(
            notification_type='welcome',
            recipient_email='test@example.com',
            subject='Test',
            content='Test content',
            sent=True,
        )
        self.assertIn('✓', str(notification))

    def test_notification_str_failed(self):
        """Failed notification shows X."""
        notification = EmailNotification.objects.create(
            notification_type='welcome',
            recipient_email='test@example.com',
            subject='Test',
            content='Test content',
            sent=False,
        )
        self.assertIn('✗', str(notification))


@override_settings(
    EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
    SITE_URL='http://localhost:8000',
    DEFAULT_FROM_EMAIL='YoCode <admin@yocode.mx>',
    ADMIN_EMAIL='admin@yocode.mx',
)
class EngagementReminderEmailTests(TestCase):
    """Tests for send_engagement_reminder_email."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
            first_name='Carlos',
        )

    def test_engagement_reminder_sent(self):
        """Engagement reminder email is sent and recorded."""
        notification = send_engagement_reminder_email(self.user)

        self.assertIsNotNone(notification)
        self.assertTrue(notification.sent)
        self.assertEqual(notification.notification_type, 'engagement_reminder')
        self.assertEqual(notification.recipient_email, 'test@example.com')
        self.assertEqual(len(mail.outbox), 1)

    def test_engagement_reminder_subject(self):
        """Engagement reminder has correct personalized subject.

        Subject reflects the builder messaging from index.html ("tu idea sigue
        esperando") rather than a generic AI/career mention.
        """
        send_engagement_reminder_email(self.user)

        self.assertIn('Carlos', mail.outbox[0].subject)
        self.assertIn('idea', mail.outbox[0].subject)

    def test_engagement_reminder_html_content(self):
        """Engagement reminder contains expected HTML content."""
        send_engagement_reminder_email(self.user)

        html_content = mail.outbox[0].alternatives[0][0]
        self.assertIn('Carlos', html_content)
        self.assertIn('Equinox Finance', html_content)
        self.assertIn('/curso/dashboard/', html_content)
        self.assertIn('Retomar mi curso', html_content)

    def test_engagement_reminder_contains_benefits(self):
        """Engagement reminder includes the 4 builder-themed benefit sections.

        Bullets mirror index.html: dashboards/reportes, páginas web, automations,
        and the "quien crea, no quien espera" identity hook.
        """
        send_engagement_reminder_email(self.user)

        html_content = mail.outbox[0].alternatives[0][0]
        self.assertIn('Construyes tus tableros financieros', html_content)
        self.assertIn('Concilias y categorizas', html_content)
        self.assertIn('Automatizas lo repetitivo', html_content)
        self.assertIn('quien crea, no en quien espera', html_content)

    def test_engagement_reminder_idempotent(self):
        """Engagement reminder is not sent twice to the same user."""
        send_engagement_reminder_email(self.user)
        result = send_engagement_reminder_email(self.user)

        self.assertIsNone(result)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(
            EmailNotification.objects.filter(
                user=self.user, notification_type='engagement_reminder', sent=True
            ).count(),
            1,
        )

    def test_engagement_reminder_uses_username_when_no_first_name(self):
        """Falls back to username when first_name is empty."""
        self.user.first_name = ''
        self.user.save()
        send_engagement_reminder_email(self.user)

        self.assertIn('testuser', mail.outbox[0].subject)
        html_content = mail.outbox[0].alternatives[0][0]
        self.assertIn('testuser', html_content)

    def test_engagement_reminder_failure_logged(self):
        """Email send failure is recorded in the notification."""
        with patch('apps.notifications.email_service.EmailMultiAlternatives.send',
                   side_effect=Exception('SMTP error')):
            notification = send_engagement_reminder_email(self.user)

        self.assertFalse(notification.sent)
        self.assertIn('SMTP error', notification.error_message)
        self.assertEqual(len(mail.outbox), 0)


@override_settings(
    EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
    SITE_URL='http://localhost:8000',
    DEFAULT_FROM_EMAIL='YoCode <admin@yocode.mx>',
    ADMIN_EMAIL='admin@yocode.mx',
)
class SendEngagementRemindersCommandTests(TestCase):
    """Tests for the send_engagement_reminders management command."""

    def setUp(self):
        from django.core.management import call_command
        self.call_command = call_command

        # User who last logged in 8 days ago (eligible)
        self.eligible_user = User.objects.create_user(
            username='eligible',
            email='eligible@example.com',
            password='testpass123',
            first_name='Ana',
        )
        self.eligible_user.last_login = timezone.now() - timedelta(days=8)
        self.eligible_user.save()

        # User who last logged in 2 days ago (too recent)
        self.recent_user = User.objects.create_user(
            username='recent',
            email='recent@example.com',
            password='testpass123',
        )
        self.recent_user.last_login = timezone.now() - timedelta(days=2)
        self.recent_user.save()

        # User who never logged in (last_login is None)
        self.never_logged_user = User.objects.create_user(
            username='neverlogged',
            email='neverlogged@example.com',
            password='testpass123',
        )

        # Staff user (should be excluded)
        self.staff_user = User.objects.create_user(
            username='staffuser',
            email='staff@example.com',
            password='testpass123',
            is_staff=True,
        )
        self.staff_user.last_login = timezone.now() - timedelta(days=10)
        self.staff_user.save()

    def test_sends_to_eligible_users(self):
        """Command sends reminders to users who last logged in 7+ days ago."""
        out = StringIO()
        self.call_command('send_engagement_reminders', stdout=out)

        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ['eligible@example.com'])

    def test_skips_recent_users(self):
        """Command does not send reminders to users who logged in recently."""
        out = StringIO()
        self.call_command('send_engagement_reminders', stdout=out)

        recipients = [m.to[0] for m in mail.outbox]
        self.assertNotIn('recent@example.com', recipients)

    def test_skips_never_logged_in_users(self):
        """Command does not send reminders to users who never logged in."""
        out = StringIO()
        self.call_command('send_engagement_reminders', stdout=out)

        recipients = [m.to[0] for m in mail.outbox]
        self.assertNotIn('neverlogged@example.com', recipients)

    def test_skips_staff_users(self):
        """Command excludes staff users."""
        out = StringIO()
        self.call_command('send_engagement_reminders', stdout=out)

        recipients = [m.to[0] for m in mail.outbox]
        self.assertNotIn('staff@example.com', recipients)

    def test_dry_run_sends_nothing(self):
        """Dry run mode shows eligible users but sends no emails."""
        out = StringIO()
        self.call_command('send_engagement_reminders', '--dry-run', stdout=out)

        self.assertEqual(len(mail.outbox), 0)
        output = out.getvalue()
        self.assertIn('eligible@example.com', output)
        self.assertIn('DRY RUN', output)

    def test_no_eligible_users(self):
        """Command reports when no users need reminders."""
        # Make the eligible user recent
        self.eligible_user.last_login = timezone.now() - timedelta(days=1)
        self.eligible_user.save()

        out = StringIO()
        self.call_command('send_engagement_reminders', stdout=out)

        self.assertEqual(len(mail.outbox), 0)
        self.assertIn('No users need engagement reminders', out.getvalue())

    def test_idempotent_via_command(self):
        """Running command twice does not send duplicate reminders."""
        out1 = StringIO()
        self.call_command('send_engagement_reminders', stdout=out1)
        self.assertEqual(len(mail.outbox), 1)

        out2 = StringIO()
        self.call_command('send_engagement_reminders', stdout=out2)
        # Still only 1 email total
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('No users need engagement reminders', out2.getvalue())


# ============================================================
# Invite Drip Email Tests (Week 1, Week 2, Final)
# ============================================================

@override_settings(
    EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
    SITE_URL='http://localhost:8000',
    DEFAULT_FROM_EMAIL='YoCode <admin@yocode.mx>',
    ADMIN_EMAIL='admin@yocode.mx',
    COURSE_PRICE_DISPLAY='$599',
)
class InviteWeek1EmailTests(TestCase):
    """Tests for send_invite_week1_email."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
            first_name='Carlos',
        )

    def test_invite_week1_sent(self):
        """Week 1 invite email is sent and recorded."""
        notification = send_invite_week1_email(self.user)

        self.assertIsNotNone(notification)
        self.assertTrue(notification.sent)
        self.assertEqual(notification.notification_type, 'invite_week1')
        self.assertEqual(notification.recipient_email, 'test@example.com')
        self.assertEqual(len(mail.outbox), 1)

    def test_invite_week1_subject(self):
        """Week 1 invite has personalized subject.

        Subject mirrors index.html hero ("tu idea millonaria ya no necesita un
        programador") so the inbox preview reinforces the same builder message
        as the landing page.
        """
        send_invite_week1_email(self.user)

        self.assertIn('Carlos', mail.outbox[0].subject)
        self.assertIn('idea', mail.outbox[0].subject)

    def test_invite_week1_html_content(self):
        """Week 1 invite contains expected HTML content."""
        send_invite_week1_email(self.user)

        html_content = mail.outbox[0].alternatives[0][0]
        self.assertIn('Carlos', html_content)
        self.assertIn('Equinox Finance', html_content)
        self.assertIn('/pagos/checkout/', html_content)
        self.assertIn('Empieza a dominar tus finanzas', html_content)

    def test_invite_week1_contains_benefits(self):
        """Week 1 invite includes the 4 builder-themed benefit sections.

        Bullets mirror index.html: dashboards/reportes, páginas web, automations,
        and the "quien crea, no quien espera" identity hook.
        """
        send_invite_week1_email(self.user)

        html_content = mail.outbox[0].alternatives[0][0]
        self.assertIn('Tableros financieros y reportes', html_content)
        self.assertIn('Conciliaciones y presupuestos', html_content)
        self.assertIn('Automatizaciones', html_content)
        self.assertIn('quien crea, no en quien espera', html_content)

    def test_invite_week1_idempotent(self):
        """Week 1 invite is not sent twice to the same user."""
        send_invite_week1_email(self.user)
        result = send_invite_week1_email(self.user)

        self.assertIsNone(result)
        self.assertEqual(len(mail.outbox), 1)

    def test_invite_week1_uses_username_when_no_first_name(self):
        """Falls back to username when first_name is empty."""
        self.user.first_name = ''
        self.user.save()
        send_invite_week1_email(self.user)

        self.assertIn('testuser', mail.outbox[0].subject)

    def test_invite_week1_failure_logged(self):
        """Email send failure is recorded in the notification."""
        with patch('apps.notifications.email_service.EmailMultiAlternatives.send',
                   side_effect=Exception('SMTP error')):
            notification = send_invite_week1_email(self.user)

        self.assertFalse(notification.sent)
        self.assertIn('SMTP error', notification.error_message)


@override_settings(
    EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
    SITE_URL='http://localhost:8000',
    DEFAULT_FROM_EMAIL='YoCode <admin@yocode.mx>',
    ADMIN_EMAIL='admin@yocode.mx',
    COURSE_PRICE_DISPLAY='$599',
)
class InviteWeek2EmailTests(TestCase):
    """Tests for send_invite_week2_email."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser2',
            email='test2@example.com',
            password='testpass123',
            first_name='María',
        )

    def test_invite_week2_sent(self):
        """Week 2 invite email is sent and recorded."""
        notification = send_invite_week2_email(self.user)

        self.assertIsNotNone(notification)
        self.assertTrue(notification.sent)
        self.assertEqual(notification.notification_type, 'invite_week2')
        self.assertEqual(len(mail.outbox), 1)

    def test_invite_week2_subject(self):
        """Week 2 invite has personalized subject."""
        send_invite_week2_email(self.user)

        self.assertIn('María', mail.outbox[0].subject)

    def test_invite_week2_html_content(self):
        """Week 2 invite contains expected HTML content with feature cards."""
        send_invite_week2_email(self.user)

        html_content = mail.outbox[0].alternatives[0][0]
        self.assertIn('María', html_content)
        self.assertIn('/pagos/checkout/', html_content)
        self.assertIn('automatizar tus finanzas con IA', html_content)
        self.assertIn('10 lecciones', html_content)
        self.assertIn('Asistente de IA', html_content)

    def test_invite_week2_includes_price(self):
        """Week 2 invite shows the course price."""
        send_invite_week2_email(self.user)

        html_content = mail.outbox[0].alternatives[0][0]
        self.assertIn('$599', html_content)

    def test_invite_week2_idempotent(self):
        """Week 2 invite is not sent twice to the same user."""
        send_invite_week2_email(self.user)
        result = send_invite_week2_email(self.user)

        self.assertIsNone(result)
        self.assertEqual(len(mail.outbox), 1)

    def test_invite_week2_failure_logged(self):
        """Email send failure is recorded."""
        with patch('apps.notifications.email_service.EmailMultiAlternatives.send',
                   side_effect=Exception('Connection refused')):
            notification = send_invite_week2_email(self.user)

        self.assertFalse(notification.sent)
        self.assertIn('Connection refused', notification.error_message)


@override_settings(
    EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
    SITE_URL='http://localhost:8000',
    DEFAULT_FROM_EMAIL='YoCode <admin@yocode.mx>',
    ADMIN_EMAIL='admin@yocode.mx',
    COURSE_PRICE_DISPLAY='$599',
)
class InviteFinalEmailTests(TestCase):
    """Tests for send_invite_final_email."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser3',
            email='test3@example.com',
            password='testpass123',
            first_name='Ana',
        )

    def test_invite_final_sent(self):
        """Final invite email is sent and recorded."""
        notification = send_invite_final_email(self.user)

        self.assertIsNotNone(notification)
        self.assertTrue(notification.sent)
        self.assertEqual(notification.notification_type, 'invite_final')
        self.assertEqual(len(mail.outbox), 1)

    def test_invite_final_subject(self):
        """Final invite has personalized subject."""
        send_invite_final_email(self.user)

        self.assertIn('Ana', mail.outbox[0].subject)
        self.assertIn('ltimo', mail.outbox[0].subject)

    def test_invite_final_html_content(self):
        """Final invite contains expected HTML content with builder skills list.

        The bullets here mirror the builder messaging on index.html (dashboards,
        páginas web, automatizaciones, mini-proyectos) — keep these assertions
        in sync with invite_final.html when refreshing copy.
        """
        send_invite_final_email(self.user)

        html_content = mail.outbox[0].alternatives[0][0]
        self.assertIn('Ana', html_content)
        self.assertIn('/pagos/checkout/', html_content)
        self.assertIn('Quiero empezar ahora', html_content)
        self.assertIn('Tableros', html_content)
        self.assertIn('Automatizaciones', html_content)
        self.assertIn('Conciliaciones', html_content)

    def test_invite_final_includes_price(self):
        """Final invite shows the course price."""
        send_invite_final_email(self.user)

        html_content = mail.outbox[0].alternatives[0][0]
        self.assertIn('$599', html_content)

    def test_invite_final_idempotent(self):
        """Final invite is not sent twice to the same user."""
        send_invite_final_email(self.user)
        result = send_invite_final_email(self.user)

        self.assertIsNone(result)
        self.assertEqual(len(mail.outbox), 1)

    def test_invite_final_failure_logged(self):
        """Email send failure is recorded."""
        with patch('apps.notifications.email_service.EmailMultiAlternatives.send',
                   side_effect=Exception('Timeout')):
            notification = send_invite_final_email(self.user)

        self.assertFalse(notification.sent)
        self.assertIn('Timeout', notification.error_message)


@override_settings(
    EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
    SITE_URL='http://localhost:8000',
    DEFAULT_FROM_EMAIL='YoCode <admin@yocode.mx>',
    ADMIN_EMAIL='admin@yocode.mx',
    COURSE_PRICE_DISPLAY='$599',
)
class SendInviteEmailsCommandTests(TestCase):
    """Tests for the send_invite_emails management command."""

    def setUp(self):
        from django.core.management import call_command
        self.call_command = call_command

        # User registered 8 days ago (eligible for week 1)
        self.week1_user = User.objects.create_user(
            username='week1user',
            email='week1@example.com',
            password='testpass123',
            first_name='Luis',
        )
        self.week1_user.date_joined = timezone.now() - timedelta(days=8)
        self.week1_user.save()

        # User registered 15 days ago (eligible for week 2)
        self.week2_user = User.objects.create_user(
            username='week2user',
            email='week2@example.com',
            password='testpass123',
            first_name='Elena',
        )
        self.week2_user.date_joined = timezone.now() - timedelta(days=15)
        self.week2_user.save()

        # User registered 22 days ago (eligible for final)
        self.final_user = User.objects.create_user(
            username='finaluser',
            email='final@example.com',
            password='testpass123',
            first_name='Pedro',
        )
        self.final_user.date_joined = timezone.now() - timedelta(days=22)
        self.final_user.save()

        # User registered 3 days ago (too recent for any invite)
        self.recent_user = User.objects.create_user(
            username='recent',
            email='recent@example.com',
            password='testpass123',
        )
        self.recent_user.date_joined = timezone.now() - timedelta(days=3)
        self.recent_user.save()

        # Paid user registered 10 days ago (should be excluded)
        self.paid_user = User.objects.create_user(
            username='paiduser',
            email='paid@example.com',
            password='testpass123',
        )
        self.paid_user.date_joined = timezone.now() - timedelta(days=10)
        self.paid_user.save()
        self.paid_user.profile.has_paid = True
        self.paid_user.profile.save()

        # Staff user (should be excluded)
        self.staff_user = User.objects.create_user(
            username='staffuser',
            email='staff@example.com',
            password='testpass123',
            is_staff=True,
        )
        self.staff_user.date_joined = timezone.now() - timedelta(days=10)
        self.staff_user.save()

    def test_sends_all_three_stages(self):
        """Command sends emails to users in all 3 drip stages."""
        out = StringIO()
        self.call_command('send_invite_emails', stdout=out)

        self.assertEqual(len(mail.outbox), 3)
        recipients = [m.to[0] for m in mail.outbox]
        self.assertIn('week1@example.com', recipients)
        self.assertIn('week2@example.com', recipients)
        self.assertIn('final@example.com', recipients)

    def test_skips_recent_users(self):
        """Command does not send to users registered less than 7 days ago."""
        out = StringIO()
        self.call_command('send_invite_emails', stdout=out)

        recipients = [m.to[0] for m in mail.outbox]
        self.assertNotIn('recent@example.com', recipients)

    def test_skips_paid_users(self):
        """Command does not send to users who have paid."""
        out = StringIO()
        self.call_command('send_invite_emails', stdout=out)

        recipients = [m.to[0] for m in mail.outbox]
        self.assertNotIn('paid@example.com', recipients)

    def test_skips_staff_users(self):
        """Command excludes staff users."""
        out = StringIO()
        self.call_command('send_invite_emails', stdout=out)

        recipients = [m.to[0] for m in mail.outbox]
        self.assertNotIn('staff@example.com', recipients)

    def test_dry_run_sends_nothing(self):
        """Dry run mode shows eligible users but sends no emails."""
        out = StringIO()
        self.call_command('send_invite_emails', '--dry-run', stdout=out)

        self.assertEqual(len(mail.outbox), 0)
        output = out.getvalue()
        self.assertIn('DRY RUN', output)
        self.assertIn('week1@example.com', output)
        self.assertIn('week2@example.com', output)
        self.assertIn('final@example.com', output)

    def test_idempotent_via_command(self):
        """Running command twice does not send duplicate invites."""
        out1 = StringIO()
        self.call_command('send_invite_emails', stdout=out1)
        self.assertEqual(len(mail.outbox), 3)

        out2 = StringIO()
        self.call_command('send_invite_emails', stdout=out2)
        # Still only 3 emails total
        self.assertEqual(len(mail.outbox), 3)

    def test_correct_email_type_per_stage(self):
        """Each stage sends the correct notification type."""
        out = StringIO()
        self.call_command('send_invite_emails', stdout=out)

        week1_notif = EmailNotification.objects.filter(
            user=self.week1_user, notification_type='invite_week1', sent=True
        )
        week2_notif = EmailNotification.objects.filter(
            user=self.week2_user, notification_type='invite_week2', sent=True
        )
        final_notif = EmailNotification.objects.filter(
            user=self.final_user, notification_type='invite_final', sent=True
        )
        self.assertEqual(week1_notif.count(), 1)
        self.assertEqual(week2_notif.count(), 1)
        self.assertEqual(final_notif.count(), 1)


# =============================================================================
# INLINE BRAND LOGO TESTS (bugs.md #1 - 2026-05-12)
# =============================================================================
# The brand logo is embedded as an inline cid:logo attachment so every email
# client renders it without needing SITE_URL to be reachable or external-image
# loading to be enabled. These tests pin that behavior across every send path.

@override_settings(
    EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
    SITE_URL='http://localhost:8000',
    DEFAULT_FROM_EMAIL='YoCode <admin@yocode.mx>',
    ADMIN_EMAIL='admin@yocode.mx',
    COURSE_PRICE_DISPLAY='$599',
)
class InlineLogoEmailTests(TestCase):
    """Every email must embed the YoCode logo inline via cid:logo."""

    def setUp(self):
        from apps.notifications import email_service as _es
        # Reset the in-process cache so tests don't depend on order.
        _es._LOGO_BYTES_CACHE = None
        self.user = User.objects.create_user(
            username='logotest',
            email='logo@example.com',
            password='testpass123',
            first_name='Carlos',
        )

    def _assert_inline_logo(self, email_message):
        """Each sent email must (a) reference cid:logo in HTML, (b) have an
        inline image MIME part with Content-ID <logo>, and (c) NOT leak the
        old localhost static URL into the rendered HTML."""
        html_content = email_message.alternatives[0][0]
        self.assertIn('cid:logo', html_content)
        self.assertNotIn('/static/images/logo-primary.png', html_content)
        self.assertNotIn('localhost:8000/static', html_content)

        # The MIME message itself must carry the inline logo part.
        mime_msg = email_message.message()
        logo_parts = [
            p for p in mime_msg.walk()
            if (p.get('Content-ID') or '').strip('<>') == 'logo'
        ]
        self.assertEqual(
            len(logo_parts), 1,
            f"Expected exactly 1 inline logo part, got {len(logo_parts)}",
        )
        logo_part = logo_parts[0]
        self.assertEqual(logo_part.get_content_type(), 'image/png')
        self.assertIn('inline', logo_part.get('Content-Disposition', ''))
        # The payload must be real image bytes, not empty.
        self.assertGreater(len(logo_part.get_payload(decode=True)), 1000)

    def test_welcome_email_embeds_logo(self):
        send_welcome_email(self.user)
        self.assertEqual(len(mail.outbox), 1)
        self._assert_inline_logo(mail.outbox[0])

    def test_payment_reminder_embeds_logo(self):
        send_payment_reminder_email(self.user)
        self._assert_inline_logo(mail.outbox[0])

    def test_engagement_reminder_embeds_logo(self):
        send_engagement_reminder_email(self.user)
        self._assert_inline_logo(mail.outbox[0])

    def test_invite_week1_embeds_logo(self):
        send_invite_week1_email(self.user)
        self._assert_inline_logo(mail.outbox[0])

    def test_invite_week2_embeds_logo(self):
        send_invite_week2_email(self.user)
        self._assert_inline_logo(mail.outbox[0])

    def test_invite_final_embeds_logo(self):
        send_invite_final_email(self.user)
        self._assert_inline_logo(mail.outbox[0])

    def test_admin_new_registration_embeds_logo(self):
        send_admin_new_registration_email(self.user)
        self._assert_inline_logo(mail.outbox[0])

    def test_admin_new_payment_embeds_logo(self):
        payment = Payment.objects.create(
            user=self.user,
            amount=Decimal('1999.00'),
            currency='MXN',
            status='completed',
            stripe_payment_intent_id='pi_logo_test',
        )
        send_admin_new_payment_email(self.user, payment)
        self._assert_inline_logo(mail.outbox[0])

    def test_logo_part_uses_correct_content_id_header(self):
        """The Content-ID must be exactly <logo> (angle brackets matter for
        RFC 2392 / cid: URL resolution)."""
        send_welcome_email(self.user)
        mime_msg = mail.outbox[0].message()
        cids = [p.get('Content-ID') for p in mime_msg.walk() if p.get('Content-ID')]
        self.assertIn('<logo>', cids)

    def test_logo_bytes_are_cached_after_first_send(self):
        """The logo file is read once and reused — avoids hitting disk per email."""
        from apps.notifications import email_service as _es
        self.assertIsNone(_es._LOGO_BYTES_CACHE)
        send_welcome_email(self.user)
        self.assertIsNotNone(_es._LOGO_BYTES_CACHE)
        self.assertGreater(len(_es._LOGO_BYTES_CACHE), 1000)

    def test_missing_logo_file_does_not_break_send(self):
        """If the static asset can't be located, the email still sends
        (logo just won't render) — never silently drop the user-facing email."""
        from apps.notifications import email_service as _es
        _es._LOGO_BYTES_CACHE = None
        with patch('apps.notifications.email_service.finders.find',
                   return_value=None):
            notification = send_welcome_email(self.user)
        self.assertIsNotNone(notification)
        self.assertTrue(notification.sent)
        self.assertEqual(len(mail.outbox), 1)
        # No inline part this time, but template still references cid:logo.
        html_content = mail.outbox[0].alternatives[0][0]
        self.assertIn('cid:logo', html_content)


@override_settings(
    EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
    SITE_URL='http://localhost:8000',
    DEFAULT_FROM_EMAIL='YoCode <admin@yocode.mx>',
)
class EmailTemplateRenderTests(TestCase):
    """Smoke-test that every email template renders without raising."""

    def setUp(self):
        from apps.notifications import email_service as _es
        _es._LOGO_BYTES_CACHE = None
        self.user = User.objects.create_user(
            username='render',
            email='render@example.com',
            password='testpass123',
            first_name='Sofía',
        )

    def test_all_user_facing_templates_render_and_include_brand(self):
        """Each user-facing email must render and contain the YoCode brand
        marker in the footer + use the inline logo reference."""
        from apps.notifications.email_service import (
            send_free_pass_expiring_email,
            send_free_trial_expired_email,
            send_new_lessons_announcement_email,
        )

        senders = [
            send_welcome_email,
            send_payment_reminder_email,
            send_engagement_reminder_email,
            send_invite_week1_email,
            send_invite_week2_email,
            send_invite_final_email,
            send_free_pass_expiring_email,
            send_free_trial_expired_email,
            send_new_lessons_announcement_email,
        ]
        for send_fn in senders:
            with self.subTest(sender=send_fn.__name__):
                mail.outbox = []
                EmailNotification.objects.all().delete()
                send_fn(self.user)
                self.assertEqual(len(mail.outbox), 1,
                                 f"{send_fn.__name__} did not send an email")
                html = mail.outbox[0].alternatives[0][0]
                self.assertIn('cid:logo', html)
                self.assertIn('Equinox Finance', html)
                # Mobile responsive style block is inherited from base.
                self.assertIn('@media only screen and (max-width: 600px)', html)


# =============================================================================
# v3.75 — Inline-logo attachment regression guard
# -----------------------------------------------------------------------------
# Bug 0 (2026-05-29): production crashed with "content must be provided" on
# every free_trial_expired email at 14:15 UTC. Root cause: `_build_inline_logo`
# returned an `email.message.MIMEPart` instance, which Django 6 understands
# but Django <=5.x does not. On 5.x, `EmailMessage.attach(mimepart)` falls
# through to the `content is None` branch and raises. The fix in v3.75
# switches the helper to return a `MIMEImage` (a `MIMEBase` subclass) which
# Django has supported since the beginning, plus a defensive try/except so
# any future attach() incompatibility silently degrades to "no embedded
# logo" instead of taking down the whole send.
#
# These tests pin the fix:
#   1. `_build_inline_logo()` returns a `MIMEBase` instance with the right
#      Content-ID, Content-Disposition, and Content-Type headers.
#   2. `send_free_trial_expired_email()` end-to-end: notification.sent==True,
#      no error_message, the email reaches mail.outbox, the attachment is
#      present, and the serialized MIME contains both `cid:logo` and the
#      `inline` Content-Disposition.
#   3. Defensive: if `_build_inline_logo()` returns something that DJango
#      can't attach (simulated by a bad object), the email still sends.
# =============================================================================
@override_settings(
    EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
    SITE_URL='http://localhost:8000',
    DEFAULT_FROM_EMAIL='YoCode <admin@yocode.mx>',
)
class InlineLogoAttachmentRegressionTests(TestCase):
    """v3.75: guard against the production crash where every transactional
    email failed with `content must be provided` because the inline logo
    was a `MIMEPart` on a Django <=5.x box that only knew `MIMEBase`."""

    def setUp(self):
        from apps.notifications import email_service as _es
        _es._LOGO_BYTES_CACHE = None
        self.user = User.objects.create_user(
            username='trial-fix',
            email='trialfix@example.com',
            password='testpass123',
            first_name='Diego',
        )

    def test_build_inline_logo_returns_mimebase_with_inline_disposition(self):
        """The helper must return a MIMEBase subclass (Django attach()-safe
        on every supported version) with the cid:logo header and inline
        disposition so the brand image embeds in Gmail / Apple Mail."""
        from email.mime.base import MIMEBase
        from apps.notifications.email_service import _build_inline_logo, EMAIL_LOGO_CID

        logo = _build_inline_logo()
        self.assertIsNotNone(logo, 'logo asset should be loadable from staticfiles')
        self.assertIsInstance(logo, MIMEBase,
            'logo MUST be a MIMEBase subclass for Django <=5.x attach() compatibility')
        self.assertEqual(logo['Content-ID'], f'<{EMAIL_LOGO_CID}>')
        disposition = logo['Content-Disposition']
        self.assertIn('inline', disposition,
            'Content-Disposition must be "inline" so clients embed the image')
        self.assertEqual(logo.get_content_type(), 'image/png')

    def test_send_free_trial_expired_email_sends_successfully(self):
        """End-to-end regression for the production crash. send() must NOT
        raise, EmailNotification.sent must be True, the attachment must be
        present, and the serialized MIME must include cid:logo + inline."""
        from apps.notifications.email_service import send_free_trial_expired_email

        notification = send_free_trial_expired_email(self.user)

        self.assertTrue(notification.sent,
            f'free_trial_expired email failed to send: {notification.error_message!r}')
        self.assertEqual(notification.error_message, '',
            'no error should have been recorded')
        self.assertEqual(len(mail.outbox), 1)

        msg = mail.outbox[0]
        self.assertEqual(msg.subject, 'Tu acceso de prueba a Equinox Finance ha terminado')
        self.assertEqual(len(msg.attachments), 1, 'inline logo must be attached')
        raw = msg.message().as_string()
        self.assertIn(f'cid:logo', raw.lower() if False else raw,
            'cid:logo reference must be embedded in the rendered MIME message')
        self.assertIn('inline', raw,
            'Content-Disposition: inline must be present')

    def test_email_still_sends_when_logo_attach_fails(self):
        """Defensive: even if a future Django bumps the attach() signature
        again and our logo helper returns something un-attachable, the email
        body itself must still send (the alt text "YoCode.mx" handles the
        fallback in the HTML)."""
        from unittest.mock import patch
        from apps.notifications.email_service import send_free_trial_expired_email

        # Simulate a broken logo helper: returns a plain object that Django
        # can't attach. The _send_email try/except should swallow it.
        class _Unattachable:
            pass

        with patch(
            'apps.notifications.email_service._build_inline_logo',
            return_value=_Unattachable(),
        ):
            notification = send_free_trial_expired_email(self.user)

        self.assertTrue(notification.sent,
            f'email should send even when logo attach fails: {notification.error_message!r}')
        self.assertEqual(len(mail.outbox), 1,
            'email body should still reach the outbox without the inline logo')


# =============================================================================
# v3.67 — Customer confirmation emails for franchise + MVP inquiries
# -----------------------------------------------------------------------------
# Bug 0: when a prospect submits /franquicia/contacto/ or /mvp/contacto/, the
# admin already got an alert. v3.67 also sends the prospect a confirmation
# receipt so they know the submission landed and what to expect next.
# =============================================================================

class FranchiseInquiryConfirmationEmailTests(TestCase):
    """v3.67: confirmation receipt sent to franchise prospects after submit."""

    def setUp(self):
        from django.test import Client
        from apps.landing.models import FranchiseInquiry
        self.client = Client()
        self.inquiry = FranchiseInquiry.objects.create(
            full_name='Maria Lopez',
            email='maria@ejemplo.com',
            organization='Universidad Ejemplo',
            plan_interest='crecimiento',
            organization_type='universidad',
            timeline='1_3_meses',
            message='Queremos lanzar un diplomado de IA',
        )

    def test_sends_confirmation_to_prospect_email(self):
        from django.core import mail
        from apps.notifications.email_service import (
            send_franchise_inquiry_confirmation_email,
        )
        send_franchise_inquiry_confirmation_email(self.inquiry)
        self.assertEqual(len(mail.outbox), 1)
        msg = mail.outbox[0]
        self.assertEqual(msg.to, ['maria@ejemplo.com'])
        self.assertIn('Recibimos', msg.subject)
        self.assertIn('licencia', msg.subject.lower())

    def test_confirmation_body_includes_personalization(self):
        from django.core import mail
        from apps.notifications.email_service import (
            send_franchise_inquiry_confirmation_email,
        )
        send_franchise_inquiry_confirmation_email(self.inquiry)
        html = mail.outbox[0].alternatives[0][0]
        # First-name greeting
        self.assertIn('Maria', html)
        # Organization name surfaced
        self.assertIn('Universidad Ejemplo', html)
        # 48-hour response promise stays consistent with the page copy
        self.assertIn('48 horas', html)
        # Brand chrome rendered through base_email.html
        self.assertIn('cid:logo', html)

    def test_logged_in_emailnotification_with_correct_type(self):
        from apps.notifications.email_service import (
            send_franchise_inquiry_confirmation_email,
        )
        from apps.notifications.models import EmailNotification
        send_franchise_inquiry_confirmation_email(self.inquiry)
        notif = EmailNotification.objects.get(
            notification_type='franchise_inquiry_confirmation',
        )
        self.assertEqual(notif.recipient_email, 'maria@ejemplo.com')
        self.assertTrue(notif.sent)


class MVPInquiryConfirmationEmailTests(TestCase):
    """v3.67: confirmation receipt sent to MVP prospects after submit."""

    def setUp(self):
        from django.test import Client
        from apps.landing.models import MVPInquiry
        self.client = Client()
        self.inquiry = MVPInquiry.objects.create(
            full_name='Carlos Founder',
            email='carlos@startup.com',
            company='PetSitter MX',
            phone='+52 55 1234 5678',
            stage='validating',
            budget='5k_10k',
            timeline='1_3_meses',
            idea_summary='Una app para conectar dueños de mascotas con cuidadores.',
        )

    def test_sends_confirmation_to_prospect_email(self):
        from django.core import mail
        from apps.notifications.email_service import (
            send_mvp_inquiry_confirmation_email,
        )
        send_mvp_inquiry_confirmation_email(self.inquiry)
        self.assertEqual(len(mail.outbox), 1)
        msg = mail.outbox[0]
        self.assertEqual(msg.to, ['carlos@startup.com'])
        self.assertIn('Recibimos', msg.subject)
        self.assertIn('Prototipo', msg.subject)

    def test_confirmation_body_includes_personalization(self):
        from django.core import mail
        from apps.notifications.email_service import (
            send_mvp_inquiry_confirmation_email,
        )
        send_mvp_inquiry_confirmation_email(self.inquiry)
        html = mail.outbox[0].alternatives[0][0]
        # First-name greeting
        self.assertIn('Carlos', html)
        # Company surfaced in the body
        self.assertIn('PetSitter MX', html)
        # 48-hour response promise stays consistent
        self.assertIn('48 horas', html)
        # Brand chrome rendered through base_email.html
        self.assertIn('cid:logo', html)

    def test_logged_in_emailnotification_with_correct_type(self):
        from apps.notifications.email_service import (
            send_mvp_inquiry_confirmation_email,
        )
        from apps.notifications.models import EmailNotification
        send_mvp_inquiry_confirmation_email(self.inquiry)
        notif = EmailNotification.objects.get(
            notification_type='mvp_inquiry_confirmation',
        )
        self.assertEqual(notif.recipient_email, 'carlos@startup.com')
        self.assertTrue(notif.sent)


# =============================================================================
# v3.67 — Bug 1: empty/None PDF attachments must not raise "content must be
# provided." from Django 6's EmailMessage.attach().
# =============================================================================

class EmailAttachmentGuardTests(TestCase):
    """v3.67: _send_email must skip empty/None attachments instead of letting
    Django 6 raise ValueError('content must be provided.')."""

    def test_send_email_skips_empty_attachment_without_raising(self):
        """A None/empty attachment in the attachments list is logged + skipped;
        the email still sends with the remaining (or no) attachments."""
        from django.contrib.auth.models import User
        from django.core import mail
        from apps.notifications.email_service import _send_email
        user = User.objects.create_user(username='emptyattach', email='e@a.com')
        # Mix: one empty (the bug condition) + one valid attachment
        notif = _send_email(
            user=user,
            notification_type='admin_alert',
            recipient_email='e@a.com',
            subject='Test mixed attachments',
            template_name='notifications/emails/welcome.html',
            context={'first_name': 'Test'},
            attachments=[
                ('empty.pdf', None, 'application/pdf'),  # bug condition
                ('empty2.pdf', b'', 'application/pdf'),  # also empty
                ('ok.txt', b'hello', 'text/plain'),
            ],
        )
        # Send did not raise; notification flagged as sent
        self.assertTrue(notif.sent)
        self.assertEqual(len(mail.outbox), 1)
        # Only the valid attachment survives; the two empty ones are skipped.
        # Django 6 stores attachments as EmailAttachment namedtuples; the
        # filename is index [0]. (Inline-CID parts like the brand logo are
        # MIMEParts on the same list, which is why we filter to attachments
        # that look like (filename, content, mimetype) tuples first.)
        sent = mail.outbox[0]
        attachment_filenames = [
            a[0] for a in sent.attachments
            if isinstance(a, tuple) or hasattr(a, '_fields')
        ]
        self.assertIn('ok.txt', attachment_filenames)
        self.assertNotIn('empty.pdf', attachment_filenames)
        self.assertNotIn('empty2.pdf', attachment_filenames)


class ProposalEmailEmptyPDFGuardTests(TestCase):
    """v3.67: send_franchise_proposal_email + send_mvp_proposal_email raise a
    clear ValueError when the rendered PDF is empty, instead of letting the
    cryptic Django 6 'content must be provided.' bubble up from attach()."""

    def test_send_franchise_proposal_raises_clear_error_on_empty_pdf(self):
        from unittest.mock import MagicMock
        from apps.notifications.email_service import (
            send_franchise_proposal_email,
        )
        inquiry = MagicMock()
        inquiry.full_name = 'Test User'
        inquiry.organization = ''
        inquiry.email = 't@u.com'
        proposal = MagicMock()
        proposal.pk = 999
        proposal.title = 'Test'
        proposal.get_recommended_plan_display.return_value = 'X'
        proposal.timeline_weeks = 4
        proposal.filename_slug = 'test'
        with self.assertRaises(ValueError) as cm:
            send_franchise_proposal_email(
                inquiry=inquiry, proposal=proposal, pdf_bytes=b'',
            )
        self.assertIn('empty bytes', str(cm.exception))
        self.assertIn('999', str(cm.exception))

    def test_send_mvp_proposal_raises_clear_error_on_empty_pdf(self):
        from unittest.mock import MagicMock
        from apps.notifications.email_service import (
            send_mvp_proposal_email,
        )
        inquiry = MagicMock()
        inquiry.full_name = 'Test User'
        inquiry.company = ''
        inquiry.email = 't@u.com'
        proposal = MagicMock()
        proposal.pk = 888
        proposal.title = 'Test'
        proposal.get_recommended_plan_display.return_value = 'X'
        proposal.timeline_weeks = 4
        proposal.investment_total = '$1,000 USD'
        proposal.filename_slug = 'test'
        with self.assertRaises(ValueError) as cm:
            send_mvp_proposal_email(
                inquiry=inquiry, proposal=proposal, pdf_bytes=b'',
            )
        self.assertIn('empty bytes', str(cm.exception))
        self.assertIn('888', str(cm.exception))
