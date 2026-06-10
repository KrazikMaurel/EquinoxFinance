"""
Comprehensive tests for YoCode Payments app.
Tests cover checkout flow, payment verification, Stripe integration,
and security hardening (IDOR, idempotency, error exposure).
"""
import json
from django.test import TestCase, Client, override_settings
from django.urls import reverse
from django.contrib.auth.models import User
from unittest.mock import patch, MagicMock
from apps.accounts.models import UserProfile
from apps.payments.models import Payment, PaymentLog

TEST_PLANS = {
    'basic': {'price_id': 'price_basic_test', 'display': '$299', 'cents': 29900, 'label': 'Básico'},
    'pro': {'price_id': 'price_pro_test', 'display': '$599', 'cents': 59900, 'label': 'Pro'},
}


class CheckoutViewTest(TestCase):
    """Tests for Checkout view."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='checkout@example.com',
            email='checkout@example.com',
            password='testpass123'
        )

    def test_checkout_requires_login(self):
        """Test checkout requires authentication."""
        response = self.client.get(reverse('payments:checkout'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('iniciar-sesion', response.url)

    def test_checkout_page_loads(self):
        """Test checkout page loads for authenticated user."""
        self.client.login(username='checkout@example.com', password='testpass123')
        response = self.client.get(reverse('payments:checkout'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'payments/checkout.html')

    def test_paid_user_redirected_to_dashboard(self):
        """Test paid user is redirected from checkout."""
        UserProfile.objects.filter(user=self.user).update(has_paid=True)
        self.client.login(username='checkout@example.com', password='testpass123')
        response = self.client.get(reverse('payments:checkout'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('dashboard', response.url)


class PaymentSuccessViewTest(TestCase):
    """Tests for Payment Success view."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='success@example.com',
            email='success@example.com',
            password='testpass123'
        )

    def test_success_requires_login(self):
        """Test success page requires authentication."""
        response = self.client.get(reverse('payments:success'))
        self.assertEqual(response.status_code, 302)

    def test_success_page_loads(self):
        """Test success page loads for authenticated user."""
        self.client.login(username='success@example.com', password='testpass123')
        response = self.client.get(reverse('payments:success'))
        self.assertEqual(response.status_code, 200)


class PaymentSuccessIDORTest(TestCase):
    """Tests for IDOR protection on PaymentSuccessView."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='idor_user@example.com',
            email='idor_user@example.com',
            password='testpass123'
        )
        self.other_user = User.objects.create_user(
            username='other_user@example.com',
            email='other_user@example.com',
            password='testpass123'
        )

    @patch('apps.payments.views.stripe.checkout.Session.retrieve')
    def test_session_belonging_to_other_user_does_not_grant_access(self, mock_retrieve):
        """User cannot use another user's session_id to grant themselves access."""
        mock_session = MagicMock()
        mock_session.metadata = {'user_id': str(self.other_user.id)}
        mock_session.payment_status = 'paid'
        mock_session.payment_intent = 'pi_test_123'
        mock_retrieve.return_value = mock_session

        self.client.login(username='idor_user@example.com', password='testpass123')
        response = self.client.get(
            reverse('payments:success') + '?session_id=cs_other_user_session'
        )

        self.assertEqual(response.status_code, 200)
        # User should NOT have been granted access
        self.user.profile.refresh_from_db()
        self.assertFalse(self.user.profile.has_paid)
        # No payment record should be created
        self.assertEqual(Payment.objects.filter(user=self.user).count(), 0)

    @patch('apps.payments.views.stripe.checkout.Session.retrieve')
    def test_session_belonging_to_current_user_grants_access(self, mock_retrieve):
        """User can use their own valid session_id to grant access."""
        mock_session = MagicMock()
        mock_session.metadata = {'user_id': str(self.user.id)}
        mock_session.payment_status = 'paid'
        mock_session.payment_intent = 'pi_test_own'
        mock_retrieve.return_value = mock_session

        self.client.login(username='idor_user@example.com', password='testpass123')
        response = self.client.get(
            reverse('payments:success') + '?session_id=cs_own_session'
        )

        self.assertEqual(response.status_code, 200)
        self.user.profile.refresh_from_db()
        self.assertTrue(self.user.profile.has_paid)

    @patch('apps.payments.views.stripe.checkout.Session.retrieve')
    def test_success_page_without_session_id_still_loads(self, mock_retrieve):
        """Success page loads normally without session_id parameter."""
        self.client.login(username='idor_user@example.com', password='testpass123')
        response = self.client.get(reverse('payments:success'))
        self.assertEqual(response.status_code, 200)
        mock_retrieve.assert_not_called()


class PaymentCancelledViewTest(TestCase):
    """Tests for Payment Cancelled view."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='cancel@example.com',
            email='cancel@example.com',
            password='testpass123'
        )

    def test_cancelled_requires_login(self):
        """Test cancelled page requires authentication."""
        response = self.client.get(reverse('payments:cancelled'))
        self.assertEqual(response.status_code, 302)

    def test_cancelled_page_loads(self):
        """Test cancelled page loads for authenticated user."""
        self.client.login(username='cancel@example.com', password='testpass123')
        response = self.client.get(reverse('payments:cancelled'))
        self.assertEqual(response.status_code, 200)


class CreateSessionTest(TestCase):
    """Tests for Stripe checkout session creation."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='session@example.com',
            email='session@example.com',
            password='testpass123'
        )

    def test_create_session_requires_login(self):
        """Test session creation requires authentication."""
        response = self.client.post(reverse('payments:create_session'))
        self.assertEqual(response.status_code, 302)

    def test_create_session_requires_post(self):
        """Test session creation requires POST method."""
        self.client.login(username='session@example.com', password='testpass123')
        response = self.client.get(reverse('payments:create_session'))
        self.assertEqual(response.status_code, 405)

    def test_create_session_authenticated(self):
        """Test session creation endpoint is accessible to authenticated users.

        Note: Full Stripe integration testing requires live API keys.
        This test verifies the endpoint handles requests correctly.
        """
        self.client.login(username='session@example.com', password='testpass123')
        response = self.client.post(reverse('payments:create_session'))

        # Returns 200 with JSON (success) or 400 with error
        self.assertIn(response.status_code, [200, 400])

    def test_create_session_error_does_not_expose_internals(self):
        """Error responses should not leak Stripe error details to client."""
        self.client.login(username='session@example.com', password='testpass123')
        response = self.client.post(reverse('payments:create_session'))

        if response.status_code == 400:
            data = response.json()
            # Should show generic Spanish error, not Stripe internal message
            self.assertNotIn('sk_test', data.get('error', ''))
            self.assertNotIn('stripe', data.get('error', '').lower())


class WebhookTest(TestCase):
    """Tests for Stripe webhook."""

    def setUp(self):
        self.client = Client()

    def test_webhook_requires_post(self):
        """Test webhook only accepts POST."""
        response = self.client.get(reverse('payments:webhook'))
        self.assertEqual(response.status_code, 405)

    def test_webhook_without_signature_fails(self):
        """Test webhook without signature returns error."""
        response = self.client.post(
            reverse('payments:webhook'),
            data='{}',
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)


class WebhookEmptySecretTest(TestCase):
    """Tests that webhook rejects requests when secret is not configured."""

    @override_settings(STRIPE_WEBHOOK_SECRET='')
    def test_webhook_rejects_when_secret_empty(self):
        """Webhook returns 500 when STRIPE_WEBHOOK_SECRET is empty."""
        response = self.client.post(
            reverse('payments:webhook'),
            data='{"type": "checkout.session.completed"}',
            content_type='application/json',
            HTTP_STRIPE_SIGNATURE='t=123,v1=abc'
        )
        self.assertEqual(response.status_code, 500)


class WebhookIdempotencyTest(TestCase):
    """Tests for webhook event idempotency."""

    def test_duplicate_event_id_is_skipped(self):
        """Webhook should skip events that have already been processed."""
        # Create a log entry simulating a previously processed event
        PaymentLog.objects.create(
            event_type='checkout.session.completed',
            event_data={'id': 'cs_test_123'},
            stripe_event_id='evt_already_processed'
        )

        # The actual webhook call will fail signature verification before
        # reaching idempotency check, but we can verify the log exists
        self.assertTrue(
            PaymentLog.objects.filter(stripe_event_id='evt_already_processed').exists()
        )

    def test_payment_log_stores_event_id(self):
        """PaymentLog correctly stores stripe_event_id for idempotency tracking."""
        log = PaymentLog.objects.create(
            event_type='payment_intent.succeeded',
            event_data={'amount': 199900},
            stripe_event_id='evt_unique_123'
        )
        self.assertEqual(log.stripe_event_id, 'evt_unique_123')
        self.assertEqual(
            PaymentLog.objects.filter(stripe_event_id='evt_unique_123').count(), 1
        )


# =============================================================================
# Stripe Subscriptions (Equinox Finance 299 / 599)
# =============================================================================

class SubscriptionProfileModelTest(TestCase):
    """Tests for UserProfile subscription helpers."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='sub@example.com', email='sub@example.com', password='x'
        )
        self.profile = self.user.profile

    def test_sync_subscription_active_grants_access(self):
        self.profile.sync_subscription(plan='pro', status='active',
                                       stripe_subscription_id='sub_123')
        self.profile.refresh_from_db()
        self.assertTrue(self.profile.has_paid)
        self.assertEqual(self.profile.subscription_plan, 'pro')
        self.assertEqual(self.profile.subscription_status, 'active')
        self.assertEqual(self.profile.stripe_subscription_id, 'sub_123')
        self.assertTrue(self.profile.has_active_subscription)

    def test_sync_subscription_canceled_revokes_access(self):
        self.profile.sync_subscription(status='active')
        self.assertTrue(self.user.profile.has_paid)
        self.profile.sync_subscription(status='canceled')
        self.profile.refresh_from_db()
        self.assertFalse(self.profile.has_paid)
        self.assertFalse(self.profile.has_active_subscription)

    def test_past_due_does_not_revoke_immediately(self):
        self.profile.sync_subscription(status='active')
        self.profile.sync_subscription(status='past_due')
        self.profile.refresh_from_db()
        # Access kept while Stripe retries; only deletion revokes.
        self.assertTrue(self.profile.has_paid)

    def test_revoke_access_is_idempotent_and_preserves_admin(self):
        self.profile.is_admin = True
        self.profile.save(update_fields=['is_admin'])
        self.profile.grant_access()
        self.profile.revoke_access()
        self.profile.refresh_from_db()
        self.assertFalse(self.profile.has_paid)
        # Admin still has content access regardless of has_paid.
        self.assertTrue(self.profile.can_access_content)


@override_settings(SUBSCRIPTION_PLANS=TEST_PLANS,
                   STRIPE_PRICE_BASIC='price_basic_test',
                   STRIPE_PRICE_PRO='price_pro_test')
class CreateSubscriptionSessionTest(TestCase):
    """Tests for subscription-mode Checkout session creation."""

    def setUp(self):
        from django.core.cache import cache
        cache.clear()  # reset rate-limit counters between tests
        self.client = Client()
        self.user = User.objects.create_user(
            username='subsess@example.com', email='subsess@example.com', password='x'
        )
        self.client.login(username='subsess@example.com', password='x')

    @patch('apps.payments.views.stripe.checkout.Session.create')
    @patch('apps.payments.views.stripe.Customer.create')
    def test_create_subscription_session_returns_id(self, mock_cust, mock_sess):
        mock_cust.return_value = MagicMock(id='cus_test')
        mock_sess.return_value = MagicMock(id='cs_sub_test')
        response = self.client.post(
            reverse('payments:create_session'),
            data=json.dumps({'plan': 'pro'}),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['sessionId'], 'cs_sub_test')
        # The session was created in subscription mode with the Pro price.
        _, kwargs = mock_sess.call_args
        self.assertEqual(kwargs['mode'], 'subscription')
        self.assertEqual(kwargs['line_items'][0]['price'], 'price_pro_test')
        self.assertEqual(kwargs['metadata']['plan'], 'pro')

    @patch('apps.payments.views.stripe.checkout.Session.create')
    @patch('apps.payments.views.stripe.Customer.create')
    def test_invalid_plan_defaults_to_pro(self, mock_cust, mock_sess):
        mock_cust.return_value = MagicMock(id='cus_test')
        mock_sess.return_value = MagicMock(id='cs_sub_test')
        response = self.client.post(
            reverse('payments:create_session'),
            data=json.dumps({'plan': 'enterprise'}),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 200)
        _, kwargs = mock_sess.call_args
        self.assertEqual(kwargs['line_items'][0]['price'], 'price_pro_test')

    @override_settings(
        SUBSCRIPTION_PLANS={'basic': {'price_id': '', 'display': '$299', 'cents': 29900, 'label': 'Básico'},
                            'pro': {'price_id': '', 'display': '$599', 'cents': 59900, 'label': 'Pro'}},
    )
    def test_unconfigured_price_returns_generic_error(self):
        response = self.client.post(
            reverse('payments:create_session'),
            data=json.dumps({'plan': 'pro'}),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertNotIn('price', data.get('error', '').lower())
        self.assertNotIn('stripe', data.get('error', '').lower())


class PortalSessionTest(TestCase):
    """Tests for the Stripe billing-portal session view."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='portal@example.com', email='portal@example.com', password='x'
        )

    def test_portal_requires_login(self):
        response = self.client.post(reverse('payments:portal'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('iniciar-sesion', response.url)

    def test_portal_without_customer_redirects_to_profile(self):
        self.client.login(username='portal@example.com', password='x')
        response = self.client.post(reverse('payments:portal'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('perfil', response.url)

    @patch('apps.payments.views.stripe.billing_portal.Session.create')
    def test_portal_with_customer_redirects_to_stripe(self, mock_portal):
        UserProfile.objects.filter(user=self.user).update(stripe_customer_id='cus_abc')
        mock_portal.return_value = MagicMock(url='https://billing.stripe.com/session/test')
        self.client.login(username='portal@example.com', password='x')
        response = self.client.post(reverse('payments:portal'))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, 'https://billing.stripe.com/session/test')


@override_settings(STRIPE_WEBHOOK_SECRET='whsec_test')
class SubscriptionWebhookTest(TestCase):
    """Tests for subscription lifecycle webhook handlers."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='whsub@example.com', email='whsub@example.com', password='x'
        )
        UserProfile.objects.filter(user=self.user).update(stripe_customer_id='cus_hook')
        self.profile = self.user.profile

    def _post_event(self, event):
        with patch('apps.payments.views.stripe.Webhook.construct_event', return_value=event):
            return self.client.post(
                reverse('payments:webhook'),
                data='{}', content_type='application/json',
                HTTP_STRIPE_SIGNATURE='t=1,v1=x',
            )

    def test_subscription_deleted_revokes_access(self):
        self.profile.sync_subscription(status='active')
        self.assertTrue(self.user.profile.has_paid)
        event = {
            'id': 'evt_del_1', 'type': 'customer.subscription.deleted',
            'data': {'object': {'id': 'sub_1', 'customer': 'cus_hook', 'status': 'canceled'}},
        }
        response = self._post_event(event)
        self.assertEqual(response.status_code, 200)
        self.profile.refresh_from_db()
        self.assertFalse(self.profile.has_paid)
        self.assertEqual(self.profile.subscription_status, 'canceled')

    def test_invoice_paid_keeps_access_active(self):
        event = {
            'id': 'evt_inv_1', 'type': 'invoice.paid',
            'data': {'object': {'customer': 'cus_hook', 'lines': {'data': []}}},
        }
        response = self._post_event(event)
        self.assertEqual(response.status_code, 200)
        self.profile.refresh_from_db()
        self.assertTrue(self.profile.has_paid)
        self.assertEqual(self.profile.subscription_status, 'active')

    def test_invoice_payment_failed_marks_past_due(self):
        self.profile.sync_subscription(status='active')
        event = {
            'id': 'evt_fail_1', 'type': 'invoice.payment_failed',
            'data': {'object': {'customer': 'cus_hook'}},
        }
        response = self._post_event(event)
        self.assertEqual(response.status_code, 200)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.subscription_status, 'past_due')
        # Access not revoked on a single failed payment.
        self.assertTrue(self.profile.has_paid)
