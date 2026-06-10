"""
Payment views with Stripe integration.
"""
import stripe
import json
import logging

from django.shortcuts import render, redirect
from django.urls import reverse
from django.utils import timezone
from django.views import View
from django.views.generic import TemplateView
from django.http import JsonResponse, HttpResponse
from django.conf import settings
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from apps.core.mixins import YoCodeLoginRequiredMixin
from apps.core.rate_limit import RateLimitMixin
from .models import Payment, PaymentLog

logger = logging.getLogger(__name__)

# Configure Stripe
stripe.api_key = settings.STRIPE_SECRET_KEY


def _get_or_create_customer(user):
    """Return the user's Stripe customer id, creating one if needed."""
    if hasattr(user, 'profile') and user.profile.stripe_customer_id:
        return user.profile.stripe_customer_id
    customer = stripe.Customer.create(
        email=user.email,
        name=f"{user.first_name} {user.last_name}".strip(),
        metadata={'user_id': user.id},
    )
    if hasattr(user, 'profile'):
        user.profile.stripe_customer_id = customer.id
        user.profile.save(update_fields=['stripe_customer_id', 'updated_at'])
    return customer.id


class CheckoutView(YoCodeLoginRequiredMixin, TemplateView):
    """Subscription plan selection page (Básico / Pro)."""
    template_name = 'payments/checkout.html'

    def get(self, request, *args, **kwargs):
        # If user already has access, send them to the dashboard.
        if hasattr(request.user, 'profile') and request.user.profile.has_paid:
            messages.info(request, 'Ya tienes acceso a Equinox Finance.')
            return redirect('content:dashboard')
        return super().get(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({
            'stripe_public_key': settings.STRIPE_PUBLIC_KEY,
            'currency': settings.COURSE_CURRENCY,
            'basic_price': settings.SUBSCRIPTION_BASIC_DISPLAY,
            'pro_price': settings.SUBSCRIPTION_PRO_DISPLAY,
        })
        return context


class CreateCheckoutSessionView(RateLimitMixin, YoCodeLoginRequiredMixin, View):
    """Create a Stripe subscription Checkout session (rate limited: 5/min).

    Accepts a `plan` of 'basic' or 'pro' (JSON body or form field), defaulting
    to 'pro'. Uses `mode='subscription'` with the matching recurring Price id.
    """
    rate_limit_group = 'checkout'
    rate_limit_max = 5
    rate_limit_window = 60
    rate_limit_json = True

    def _read_plan(self, request):
        plan = None
        if request.content_type and 'application/json' in request.content_type:
            try:
                plan = json.loads(request.body or '{}').get('plan')
            except (ValueError, json.JSONDecodeError):
                plan = None
        plan = plan or request.POST.get('plan') or 'pro'
        return plan if plan in settings.SUBSCRIPTION_PLANS else 'pro'

    def post(self, request):
        user = request.user
        plan = self._read_plan(request)
        plan_cfg = settings.SUBSCRIPTION_PLANS[plan]
        price_id = plan_cfg['price_id']

        if not price_id:
            logger.error("Stripe price id for plan '%s' is not configured", plan)
            return JsonResponse(
                {'error': 'El plan no está disponible por el momento. Intenta más tarde.'},
                status=400,
            )

        try:
            customer_id = _get_or_create_customer(user)

            checkout_session = stripe.checkout.Session.create(
                customer=customer_id,
                mode='subscription',
                line_items=[{'price': price_id, 'quantity': 1}],
                success_url=request.build_absolute_uri('/pagos/exito/') + '?session_id={CHECKOUT_SESSION_ID}',
                cancel_url=request.build_absolute_uri('/pagos/cancelado/'),
                metadata={'user_id': user.id, 'plan': plan},
                subscription_data={'metadata': {'user_id': user.id, 'plan': plan}},
            )

            PaymentLog.objects.create(
                event_type='checkout.session.created',
                event_data={
                    'session_id': checkout_session.id,
                    'user_id': user.id,
                    'plan': plan,
                    'mode': 'subscription',
                },
            )

            return JsonResponse({'sessionId': checkout_session.id})

        except Exception as e:
            logger.error(f"Stripe session creation error: {str(e)}")
            return JsonResponse(
                {'error': 'No se pudo crear la sesión de pago. Intenta de nuevo.'},
                status=400,
            )


class CreatePortalSessionView(RateLimitMixin, YoCodeLoginRequiredMixin, View):
    """Create a Stripe Billing customer-portal session (rate limited: 5/min).

    Lets a subscribed user manage / cancel their plan or update their card.
    Redirects to the hosted Stripe portal.
    """
    rate_limit_group = 'portal'
    rate_limit_max = 5
    rate_limit_window = 60
    rate_limit_json = False

    def post(self, request):
        user = request.user
        customer_id = getattr(getattr(user, 'profile', None), 'stripe_customer_id', None)
        if not customer_id:
            messages.warning(request, 'No encontramos una suscripción asociada a tu cuenta.')
            return redirect('accounts:profile')

        try:
            session = stripe.billing_portal.Session.create(
                customer=customer_id,
                return_url=request.build_absolute_uri(reverse('accounts:profile')),
            )
            return redirect(session.url)
        except Exception as e:
            logger.error(f"Stripe portal session error: {str(e)}")
            messages.warning(
                request,
                'No pudimos abrir el portal de suscripción. Intenta de nuevo en unos minutos.',
            )
            return redirect('accounts:profile')


class PaymentSuccessView(YoCodeLoginRequiredMixin, TemplateView):
    """Payment success page.

    This view verifies payment with Stripe and grants access only if the
    session belongs to the current user (prevents IDOR attacks).
    The webhook handler is the authoritative source for granting access;
    this view acts as a fast-path for immediate user feedback.
    """
    template_name = 'payments/success.html'

    def get(self, request, *args, **kwargs):
        session_id = request.GET.get('session_id')

        if session_id:
            try:
                # Verify the session with Stripe
                session = stripe.checkout.Session.retrieve(session_id)

                # SECURITY: Verify the session belongs to the current user
                session_user_id = session.metadata.get('user_id')
                if str(request.user.id) != str(session_user_id):
                    logger.warning(
                        f"Session IDOR attempt: user {request.user.id} tried to use "
                        f"session belonging to user {session_user_id}"
                    )
                    messages.warning(
                        request,
                        'No pudimos verificar tu pago. Si pagaste, el acceso se activará pronto.'
                    )
                    return super().get(request, *args, **kwargs)

                if session.payment_status == 'paid':
                    # Grant access to user
                    user = request.user
                    if hasattr(user, 'profile') and not user.profile.has_paid:
                        user.profile.grant_access()

                    # Subscription mode: record plan + subscription id so the
                    # billing card and portal have context immediately (the
                    # webhook remains authoritative for renewals/cancellations).
                    if getattr(session, 'mode', None) == 'subscription' and hasattr(user, 'profile'):
                        plan = (session.metadata or {}).get('plan') or ''
                        user.profile.sync_subscription(
                            plan=plan if plan in ('basic', 'pro') else None,
                            status='active',
                            stripe_subscription_id=getattr(session, 'subscription', None),
                        )

                    # Create payment record only if webhook hasn't already
                    Payment.objects.get_or_create(
                        stripe_checkout_session_id=session_id,
                        defaults={
                            'user': user,
                            'amount': settings.COURSE_PRICE_AMOUNT,
                            'currency': settings.COURSE_CURRENCY,
                            'status': 'completed',
                            'stripe_payment_intent_id': session.payment_intent,
                            'receipt_email': user.email,
                        }
                    )

                    messages.success(
                        request,
                        'Suscripción activada! Ya tienes acceso completo a Equinox Finance.'
                    )

            except stripe.error.StripeError as e:
                logger.error(f"Stripe verification error: {str(e)}")
                messages.warning(
                    request,
                    'No pudimos verificar tu pago. Si pagaste, el acceso se activará pronto.'
                )

        return super().get(request, *args, **kwargs)


class PaymentCancelledView(YoCodeLoginRequiredMixin, TemplateView):
    """Payment cancelled page."""
    template_name = 'payments/cancelled.html'


@method_decorator(csrf_exempt, name='dispatch')
class StripeWebhookView(View):
    """Handle Stripe webhooks with idempotency and signature verification."""

    def post(self, request):
        payload = request.body
        sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
        webhook_secret = settings.STRIPE_WEBHOOK_SECRET

        # Reject if webhook secret is not configured
        if not webhook_secret:
            logger.critical("STRIPE_WEBHOOK_SECRET is not configured — rejecting webhook")
            return HttpResponse(status=500)

        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, webhook_secret
            )
        except ValueError:
            logger.error("Invalid webhook payload")
            return HttpResponse(status=400)
        except stripe.error.SignatureVerificationError:
            logger.error("Invalid webhook signature")
            return HttpResponse(status=400)

        # Idempotency: skip events we've already processed
        if PaymentLog.objects.filter(stripe_event_id=event['id']).exists():
            logger.info(f"Webhook event {event['id']} already processed, skipping")
            return HttpResponse(status=200)

        # Log the event
        PaymentLog.objects.create(
            event_type=event['type'],
            event_data=event['data']['object'],
            stripe_event_id=event['id']
        )

        # Handle the event
        event_type = event['type']
        obj = event['data']['object']

        if event_type == 'checkout.session.completed':
            self._handle_checkout_completed(obj)
        elif event_type == 'invoice.paid':
            self._handle_invoice_paid(obj)
        elif event_type == 'invoice.payment_failed':
            self._handle_invoice_payment_failed(obj)
        elif event_type in ('customer.subscription.updated',
                            'customer.subscription.deleted'):
            self._handle_subscription_change(obj)
        elif event_type == 'payment_intent.succeeded':
            logger.info(f"Payment succeeded: {obj['id']}")

        return HttpResponse(status=200)

    # --- helpers ----------------------------------------------------------

    @staticmethod
    def _profile_for_customer(customer_id):
        """Return the UserProfile linked to a Stripe customer id, or None."""
        if not customer_id:
            return None
        from apps.accounts.models import UserProfile
        return UserProfile.objects.filter(stripe_customer_id=customer_id).first()

    @staticmethod
    def _period_end(subscription_like):
        """Best-effort extraction of current_period_end as an aware datetime."""
        ts = None
        if isinstance(subscription_like, dict):
            ts = subscription_like.get('current_period_end')
        if not ts:
            return None
        try:
            from datetime import datetime, timezone as dt_timezone
            return datetime.fromtimestamp(int(ts), tz=dt_timezone.utc)
        except (TypeError, ValueError, OSError):
            return None

    def _handle_checkout_completed(self, session):
        """Handle a completed Checkout session (subscription or one-time)."""
        try:
            user_id = (session.get('metadata') or {}).get('user_id')
            if not user_id:
                return
            from django.contrib.auth.models import User
            user = User.objects.get(id=user_id)

            if hasattr(user, 'profile'):
                user.profile.grant_access()
                # Subscription checkout: persist the plan + subscription id.
                if session.get('mode') == 'subscription':
                    plan = (session.get('metadata') or {}).get('plan')
                    user.profile.sync_subscription(
                        plan=plan if plan in ('basic', 'pro') else None,
                        status='active',
                        stripe_subscription_id=session.get('subscription'),
                    )

            # Create or update payment record
            payment, created = Payment.objects.update_or_create(
                stripe_checkout_session_id=session['id'],
                defaults={
                    'user': user,
                    'amount': (session.get('amount_total') or 0) / 100,
                    'currency': (session.get('currency') or 'mxn').upper(),
                    'status': 'completed',
                    'stripe_payment_intent_id': session.get('payment_intent'),
                    'receipt_email': session.get('customer_email', user.email),
                }
            )

            # Send admin notification email (non-blocking)
            try:
                from apps.notifications.email_service import send_admin_new_payment_email
                send_admin_new_payment_email(user, payment)
            except Exception:
                logger.exception("Failed to send admin payment notification email")

            logger.info(f"Access granted to user {user_id}")

        except Exception as e:
            logger.error(f"Error processing checkout: {str(e)}")

    def _handle_invoice_paid(self, invoice):
        """A subscription invoice was paid (initial or renewal): keep access."""
        try:
            profile = self._profile_for_customer(invoice.get('customer'))
            if profile:
                profile.sync_subscription(
                    status='active',
                    current_period_end=self._period_end(
                        (invoice.get('lines', {}).get('data') or [{}])[0].get('period')
                    ),
                )
                logger.info("invoice.paid: access kept for customer %s", invoice.get('customer'))
        except Exception as e:
            logger.error(f"Error processing invoice.paid: {str(e)}")

    def _handle_invoice_payment_failed(self, invoice):
        """A subscription payment failed: mark past_due (Stripe will retry).

        Access is not revoked here; Stripe retries, and the final
        `customer.subscription.deleted` event revokes access if it gives up.
        """
        try:
            profile = self._profile_for_customer(invoice.get('customer'))
            if profile:
                profile.sync_subscription(status='past_due')
                logger.info("invoice.payment_failed: marked past_due for customer %s", invoice.get('customer'))
        except Exception as e:
            logger.error(f"Error processing invoice.payment_failed: {str(e)}")

    def _handle_subscription_change(self, subscription):
        """customer.subscription.updated/deleted: sync status + access."""
        try:
            profile = self._profile_for_customer(subscription.get('customer'))
            if profile:
                profile.sync_subscription(
                    status=subscription.get('status') or 'canceled',
                    stripe_subscription_id=subscription.get('id'),
                    current_period_end=self._period_end(subscription),
                )
                logger.info(
                    "subscription change (%s) for customer %s",
                    subscription.get('status'), subscription.get('customer'),
                )
        except Exception as e:
            logger.error(f"Error processing subscription change: {str(e)}")
