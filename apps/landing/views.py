"""
Landing page views.
"""
import logging

from django.views.generic import TemplateView
from django.views import View
from django.shortcuts import redirect, render
from django.urls import reverse
from django.contrib import messages

from apps.core.rate_limit import is_rate_limited, _get_client_ip

from .forms import FranchiseInquiryForm, ContactMessageForm, MVPInquiryForm

logger = logging.getLogger(__name__)


class IndexView(TemplateView):
    """Public landing page."""
    template_name = 'landing/index.html'

    def get(self, request, *args, **kwargs):
        # If user is authenticated and has paid, redirect to dashboard
        if request.user.is_authenticated:
            try:
                if request.user.profile.can_access_content:
                    return redirect('content:dashboard')
            except AttributeError:
                pass
        return super().get(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Aprende a Automatizar tu Trabajo con IA'
        # v3.74: surface admin-approved testimonials from ContactMessage on the
        # homepage carousel (appended after the hardcoded testimonials). Only
        # rows with is_testimonial=True land here, and the admin can edit the
        # public excerpt / role / rating from /administracion/mensajes/<id>/.
        from .models import ContactMessage
        context['admin_testimonials'] = ContactMessage.objects.filter(
            is_testimonial=True,
        ).order_by('-testimonial_approved_at', '-created_at')[:20]
        return context


class PrivacyView(TemplateView):
    """Privacy Notice page (Aviso de Privacidad) - LFPDPPP compliant."""
    template_name = 'landing/privacy.html'


class TermsView(TemplateView):
    """Terms and Conditions page."""
    template_name = 'landing/terms.html'


class FAQView(TemplateView):
    """Public FAQ page (Preguntas Frecuentes)."""
    template_name = 'landing/faq.html'


class ServicesView(TemplateView):
    """v3.59: combined B2B services hub.

    Originally the homepage carried two banners back-to-back ("Digitaliza tu
    negocio" for the MVP service and "Programa de Licencia" for the
    licensing offer). User feedback was that this made the marketing flow
    too text-heavy and split attention between learning-platform conversion
    and B2B-services conversion. v3.59 moves both banners onto this dedicated
    page so /servicios/ becomes the single landing for "we build for you" and
    "we license to you" offers, and the homepage keeps the focus on the
    course product with one slim banner pointing here.
    """
    template_name = 'landing/services.html'


class FranchiseView(TemplateView):
    """Public Franchise / White-Label sales page for B2B decision-makers."""
    template_name = 'landing/franchise.html'


class FranchiseContactView(View):
    """Public contact form for franchise prospects (v3.24).

    Replaces every `mailto:` CTA on /franquicia/. GET renders the form;
    POST validates, persists a `FranchiseInquiry` row, fires the admin
    notification email, and redirects to the thank-you page.

    Rate-limited to 5 submissions per IP per hour to deter spam.
    """
    template_name = 'landing/franchise_contact.html'

    def get(self, request):
        # Allow `?plan=lanzamiento|crecimiento|medida|no_seguro` from card CTAs
        # to pre-select the plan dropdown.
        plan = request.GET.get('plan', '').strip().lower()
        valid_plans = {choice for choice, _ in FranchiseInquiryForm.Meta.model.PLAN_CHOICES}
        initial = {}
        if plan in valid_plans:
            initial['plan_interest'] = plan
        form = FranchiseInquiryForm(initial=initial)
        return render(request, self.template_name, {
            'form': form,
            'preselected_plan': plan if plan in valid_plans else '',
        })

    def post(self, request):
        # Rate limit: 5 submissions per IP per hour
        is_limited, _ = is_rate_limited(request, 'franchise_inquiry', max_requests=5, window_seconds=3600)
        if is_limited:
            messages.error(
                request,
                'Demasiadas solicitudes desde tu conexión. Intenta de nuevo en una hora '
                'o escríbenos directo a admin@yocode.mx.',
            )
            return render(request, self.template_name, {
                'form': FranchiseInquiryForm(request.POST),
            }, status=429)

        form = FranchiseInquiryForm(request.POST)
        if not form.is_valid():
            return render(request, self.template_name, {'form': form}, status=400)

        inquiry = form.save(commit=False)
        inquiry.ip_address = _get_client_ip(request)
        inquiry.referrer = request.META.get('HTTP_REFERER', '')[:500]
        inquiry.save()

        # Fire admin notification email. Failure here must NOT block the
        # user's success flow — the row is already persisted and we can
        # follow up manually from the admin panel.
        from apps.notifications import email_service
        try:
            notification = email_service.send_franchise_inquiry_admin_email(inquiry)
            if notification and notification.sent:
                inquiry.admin_notified = True
                inquiry.save(update_fields=['admin_notified'])
        except Exception as exc:
            logger.exception(
                'Failed to send franchise inquiry admin email for inquiry %s: %s',
                inquiry.id, exc,
            )

        # v3.67: also send the prospect a confirmation receipt so they know
        # the submission landed. Failure must NOT block the success flow —
        # the admin alert + DB row are already in place, so we can recover
        # by resending manually if this fails.
        try:
            email_service.send_franchise_inquiry_confirmation_email(inquiry)
        except Exception as exc:
            logger.exception(
                'Failed to send franchise inquiry confirmation email for inquiry %s: %s',
                inquiry.id, exc,
            )

        return redirect('landing:franchise_contact_thanks')


class FranchiseContactThanksView(TemplateView):
    """Thank-you page shown after a successful franchise inquiry submission."""
    template_name = 'landing/franchise_contact_thanks.html'


# =============================================================================
# v3.53 — Contact form + MVP inquiry form
# -----------------------------------------------------------------------------
# Both mirror the v3.24 FranchiseContactView pattern: GET renders form, POST
# validates + persists + fires admin notification email + redirects to a
# thank-you page. Rate-limited per IP to deter spam.
# =============================================================================

class ContactView(View):
    """v3.53: public feedback / support form at /contacto/.

    Accessible to any visitor (no auth required). The admin gets one email
    per submission and the row stays in the DB for follow-up.
    """
    template_name = 'landing/contact.html'

    def get(self, request):
        form = ContactMessageForm()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        is_limited, _ = is_rate_limited(
            request, 'contact_message', max_requests=5, window_seconds=3600,
        )
        if is_limited:
            messages.error(
                request,
                'Demasiados mensajes desde tu conexión. Intenta de nuevo en '
                'una hora o escríbenos directo a admin@yocode.mx.',
            )
            return render(request, self.template_name, {
                'form': ContactMessageForm(request.POST),
            }, status=429)

        form = ContactMessageForm(request.POST)
        if not form.is_valid():
            return render(request, self.template_name, {'form': form}, status=400)

        message = form.save(commit=False)
        message.ip_address = _get_client_ip(request)
        message.referrer = request.META.get('HTTP_REFERER', '')[:500]
        message.save()

        # Fire admin notification email. Never block the user's success on a
        # mail failure — row is already persisted.
        try:
            from apps.notifications import email_service
            notification = email_service.send_contact_message_admin_email(message)
            if notification and notification.sent:
                message.admin_notified = True
                message.save(update_fields=['admin_notified'])
        except Exception as exc:
            logger.exception(
                'Failed to send contact message admin email for message %s: %s',
                message.id, exc,
            )

        return redirect('landing:contact_thanks')


class ContactThanksView(TemplateView):
    """Thank-you page shown after a successful contact submission."""
    template_name = 'landing/contact_thanks.html'


class MVPContactView(View):
    """v3.53: public form for startup founders requesting an MVP build.

    Mirrors FranchiseContactView exactly. Both forms get the same rate-limit
    treatment, the same admin-email pattern, and the same thank-you redirect.
    """
    template_name = 'landing/mvp_contact.html'

    def get(self, request):
        form = MVPInquiryForm()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        is_limited, _ = is_rate_limited(
            request, 'mvp_inquiry', max_requests=5, window_seconds=3600,
        )
        if is_limited:
            messages.error(
                request,
                'Demasiadas solicitudes desde tu conexión. Intenta de nuevo en '
                'una hora o escríbenos directo a admin@yocode.mx.',
            )
            return render(request, self.template_name, {
                'form': MVPInquiryForm(request.POST),
            }, status=429)

        form = MVPInquiryForm(request.POST)
        if not form.is_valid():
            return render(request, self.template_name, {'form': form}, status=400)

        inquiry = form.save(commit=False)
        inquiry.ip_address = _get_client_ip(request)
        inquiry.referrer = request.META.get('HTTP_REFERER', '')[:500]
        inquiry.save()

        from apps.notifications import email_service
        try:
            notification = email_service.send_mvp_inquiry_admin_email(inquiry)
            if notification and notification.sent:
                inquiry.admin_notified = True
                inquiry.save(update_fields=['admin_notified'])
        except Exception as exc:
            logger.exception(
                'Failed to send MVP inquiry admin email for inquiry %s: %s',
                inquiry.id, exc,
            )

        # v3.67: confirmation receipt to the prospect. Same try/except
        # discipline as the franchise path above: never let mail failure
        # block the success redirect.
        try:
            email_service.send_mvp_inquiry_confirmation_email(inquiry)
        except Exception as exc:
            logger.exception(
                'Failed to send MVP inquiry confirmation email for inquiry %s: %s',
                inquiry.id, exc,
            )

        return redirect('landing:mvp_contact_thanks')


class MVPLandingView(TemplateView):
    """v3.53: public MVP-build service landing page at /mvp/.

    Companion to /franquicia/. Sells the MVP-build service to startup
    founders; CTAs point at /mvp/contacto/.
    """
    template_name = 'landing/mvp.html'


class MVPContactThanksView(TemplateView):
    """Thank-you page shown after a successful MVP inquiry submission."""
    template_name = 'landing/mvp_contact_thanks.html'
