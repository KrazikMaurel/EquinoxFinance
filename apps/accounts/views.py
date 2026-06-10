"""
Account/Authentication views.
"""
from urllib.parse import urlparse, parse_qs

from django.shortcuts import render, redirect
from django.views import View
from django.views.generic import TemplateView
from django.contrib.auth import login, logout
from django.contrib.auth.views import LoginView, LogoutView, PasswordResetView
from django.contrib.auth.models import User
from django.contrib import messages
from django.urls import reverse_lazy
from django.conf import settings

from apps.core.mixins import YoCodeLoginRequiredMixin
from apps.core.rate_limit import RateLimitMixin
from apps.notifications.email_service import send_welcome_email, send_admin_new_registration_email
from .forms import UserRegistrationForm, UserLoginForm, CustomPasswordResetForm


class RegisterView(RateLimitMixin, View):
    """User registration view with rate limiting (5 attempts per minute)."""
    template_name = 'accounts/register.html'
    rate_limit_group = 'register'
    rate_limit_max = 5
    rate_limit_window = 60

    def get(self, request):
        if request.user.is_authenticated:
            return redirect('content:dashboard')
        form = UserRegistrationForm()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()

            # Log in the user (specify backend since multiple auth backends are configured)
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')

            # Send welcome email (non-blocking, failure does not affect registration)
            try:
                send_welcome_email(user)
            except Exception:
                pass

            # Send admin notification about new registration
            try:
                send_admin_new_registration_email(user, registration_method='Email/Contraseña')
            except Exception:
                pass

            messages.success(
                request,
                f'Bienvenido a Equinox Finance, {user.first_name}! Tu cuenta ha sido creada.'
            )
            return redirect('payments:checkout')

        return render(request, self.template_name, {'form': form})


class CustomLoginView(RateLimitMixin, LoginView):
    """Custom login view with rate limiting (10 attempts per minute)."""
    template_name = 'accounts/login.html'
    authentication_form = UserLoginForm
    redirect_authenticated_user = True
    rate_limit_group = 'login'
    rate_limit_max = 10
    rate_limit_window = 60

    def get_success_url(self):
        user = self.request.user

        # Superusers and staff always go to dashboard
        if user.is_superuser or user.is_staff:
            return reverse_lazy('content:dashboard')

        # Check if user has paid via profile
        if hasattr(user, 'profile'):
            if user.profile.can_access_content:
                return reverse_lazy('content:dashboard')

        return reverse_lazy('payments:checkout')

    def form_valid(self, form):
        messages.success(self.request, 'List@ para transformar tu futuro.')
        return super().form_valid(form)


class CustomLogoutView(LogoutView):
    """Custom logout view."""
    next_page = reverse_lazy('landing:index')

    def dispatch(self, request, *args, **kwargs):
        # Check if logout was due to inactivity
        # The reason can come from GET params or from the 'next' URL in POST data
        reason = request.GET.get('reason') or request.POST.get('reason')

        # Also check if reason is embedded in the 'next' parameter
        if not reason:
            next_url = request.POST.get('next') or request.GET.get('next', '')
            if next_url and 'reason=inactivity' in next_url:
                reason = 'inactivity'

        if reason == 'inactivity':
            messages.warning(request, 'Tu sesión ha expirado por inactividad. Por favor, inicia sesión nuevamente.')
        else:
            messages.info(request, 'Excelente trabajo, vuelve pronto.')
        return super().dispatch(request, *args, **kwargs)


class ProfileView(YoCodeLoginRequiredMixin, TemplateView):
    """User profile view.

    Per the v2.91 / v3.01 contract: course progress is scoped to the first
    CERTIFICATE_LESSON_COUNT lessons (the certificate-bearing course).
    Operational + extras lessons live outside this stat — they don't gate
    the certificate so they don't count here either.

    v3.73: also serves as the inline "contact admin" form per bugs.md. POSTs
    to this same URL are interpreted as a ContactMessageForm submission, the
    message gets persisted via the existing landing.models.ContactMessage row
    (so the admin sees it in /administracion/mensajes/ alongside public-form
    messages) and the existing email_service.send_contact_message_admin_email
    fires the admin alert. Rate-limited per IP just like the public form.
    """
    template_name = 'accounts/profile.html'
    http_method_names = ['get', 'post']

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        # Course progress (1..CERTIFICATE_LESSON_COUNT only)
        from apps.content.models import LessonProgress, Lesson
        from apps.content.views import CERTIFICATE_LESSON_COUNT

        completed_lessons = LessonProgress.objects.filter(
            user=user,
            is_completed=True,
            lesson__number__lte=CERTIFICATE_LESSON_COUNT,
            lesson__status='published',
        ).count()
        total_lessons = Lesson.objects.filter(
            status='published',
            number__lte=CERTIFICATE_LESSON_COUNT,
        ).count()

        from django.conf import settings
        context.update({
            'completed_lessons': completed_lessons,
            'total_lessons': total_lessons,
            'progress_percentage': (completed_lessons / total_lessons * 100) if total_lessons > 0 else 0,
            'certificate_lesson_count': CERTIFICATE_LESSON_COUNT,
            'subscription_basic_display': settings.SUBSCRIPTION_BASIC_DISPLAY,
            'subscription_pro_display': settings.SUBSCRIPTION_PRO_DISPLAY,
            'course_currency': settings.COURSE_CURRENCY,
        })

        # v3.73: contact-admin form. Use the pre-bound form passed in via
        # POST handler if there were validation errors, otherwise initialize
        # with the logged-in user's name + email pre-filled.
        from apps.landing.forms import ContactMessageForm
        context.setdefault('contact_form', kwargs.get('contact_form') or ContactMessageForm(initial={
            'full_name': user.get_full_name() or user.username,
            'email': user.email,
        }))
        return context

    def post(self, request, *args, **kwargs):
        """v3.73: handle the inline 'Contactar al admin' form submission.

        Persists a ContactMessage row (so the admin Mensajes list shows it),
        fires the admin notification email, then redirects back to the
        profile (Post-Redirect-Get) so reloads don't resubmit.
        """
        import logging
        from apps.core.rate_limit import is_rate_limited, _get_client_ip
        from apps.landing.forms import ContactMessageForm

        logger = logging.getLogger(__name__)

        # Same rate-limit budget as the public /contacto/ form so a logged-in
        # user can't bypass it by hammering the profile endpoint.
        is_limited, _info = is_rate_limited(
            request, 'contact_message', max_requests=5, window_seconds=3600,
        )
        if is_limited:
            messages.error(
                request,
                'Has enviado varios mensajes en poco tiempo. Intenta de nuevo '
                'en una hora o escríbenos directo a admin@yocode.mx.',
            )
            return redirect('accounts:profile')

        form = ContactMessageForm(request.POST)
        if not form.is_valid():
            # Re-render the profile with the bound form so errors surface
            # under each field.
            messages.error(
                request,
                'Por favor revisa los campos marcados en el formulario de contacto.',
            )
            context = self.get_context_data(contact_form=form, **kwargs)
            return self.render_to_response(context)

        contact_message = form.save(commit=False)
        contact_message.ip_address = _get_client_ip(request)
        # Tag the referrer so the admin can distinguish profile-form messages
        # from public /contacto/ messages at a glance.
        contact_message.referrer = (
            f'profile-form · user_id={request.user.id} · '
            f'{request.META.get("HTTP_REFERER", "")}'
        )[:500]
        contact_message.save()

        # Fire admin notification. Never block the user's success on a mail
        # failure — the row is already persisted and the admin can still see
        # it in /administracion/mensajes/.
        try:
            from apps.notifications import email_service
            notification = email_service.send_contact_message_admin_email(contact_message)
            if notification and notification.sent:
                contact_message.admin_notified = True
                contact_message.save(update_fields=['admin_notified'])
        except Exception as exc:
            logger.exception(
                'Failed to send profile-form admin alert for message %s: %s',
                contact_message.id, exc,
            )

        messages.success(
            request,
            '¡Mensaje enviado! Te respondemos a la brevedad por correo.',
        )
        return redirect('accounts:profile')


class CustomPasswordResetView(RateLimitMixin, PasswordResetView):
    """
    Custom password reset view that uses SITE_URL from settings
    instead of Django Sites framework domain.
    Rate limited to 3 attempts per minute to prevent email flooding.
    """
    template_name = 'accounts/password_reset.html'
    # v3.85: include Google/social accounts (no usable password) so they can set
    # a password through the reset link instead of silently getting no email.
    form_class = CustomPasswordResetForm
    rate_limit_group = 'password_reset'
    rate_limit_max = 3
    rate_limit_window = 60
    # v3.53: password-reset email upgraded to HTML following email_design.md.
    # `email_template_name` is the plain-text fallback (renamed to .txt);
    # `html_email_template_name` is the new HTML version that extends
    # `notifications/emails/base_email.html`. Django sends both with the
    # HTML version as the multipart alternative.
    email_template_name = 'accounts/email/password_reset_email.txt'
    html_email_template_name = 'accounts/email/password_reset_email.html'
    subject_template_name = 'accounts/email/password_reset_subject.txt'
    success_url = '/cuentas/recuperar-contrasena/enviado/'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return context

    def form_valid(self, form):
        # Get domain and protocol from SITE_URL setting
        site_url = getattr(settings, 'SITE_URL', 'http://localhost:8000')
        parsed = urlparse(site_url)

        # Override the send_mail method context
        opts = {
            'use_https': parsed.scheme == 'https',
            'domain_override': parsed.netloc,
            'from_email': getattr(settings, 'DEFAULT_FROM_EMAIL', None),
            'email_template_name': self.email_template_name,
            'subject_template_name': self.subject_template_name,
            'request': self.request,
            'html_email_template_name': self.html_email_template_name,
            'extra_email_context': self.extra_email_context,
        }
        form.save(**opts)
        return super(PasswordResetView, self).form_valid(form)
