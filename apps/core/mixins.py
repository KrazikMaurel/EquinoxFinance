"""
Custom mixins for access control throughout YoCode.
"""
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import redirect
from django.contrib import messages


class YoCodeLoginRequiredMixin(LoginRequiredMixin):
    """Enhanced login required mixin with custom redirect."""
    login_url = '/cuentas/iniciar-sesion/'
    redirect_field_name = 'next'


class AdminRequiredMixin(UserPassesTestMixin):
    """Mixin requiring user to be admin or superuser."""

    def test_func(self):
        user = self.request.user
        if not user.is_authenticated:
            return False

        # Django superusers always have admin access
        if user.is_superuser:
            return True

        # Staff users have admin access
        if user.is_staff:
            return True

        # Check profile.is_admin
        if hasattr(user, 'profile'):
            return user.profile.is_admin

        return False

    def handle_no_permission(self):
        if not self.request.user.is_authenticated:
            messages.info(self.request, 'Por favor inicia sesión para continuar.')
            return redirect('accounts:login')
        messages.error(self.request, 'Se requiere acceso de administrador.')
        return redirect('content:dashboard')


class PaidUserRequiredMixin(UserPassesTestMixin):
    """Mixin requiring user to have paid for course access."""

    def test_func(self):
        user = self.request.user
        if not user.is_authenticated:
            return False

        # Django superusers always have access
        if user.is_superuser:
            return True

        # Staff users have access
        if user.is_staff:
            return True

        # Check profile.can_access_content
        if hasattr(user, 'profile'):
            # v3.48: opportunistic trial-expiration. If the user's trial
            # JUST passed its end date but no cron has run yet, send the
            # email + flip the flags right here. This guarantees the
            # "tu acceso de prueba ha terminado" email fires as soon as
            # the user attempts to access content after expiration, even
            # if `expire_free_trials` hasn't run. The method is internally
            # idempotent so calling it on every request is safe.
            user.profile.expire_trial_if_due()
            return user.profile.can_access_content

        return False

    def handle_no_permission(self):
        if not self.request.user.is_authenticated:
            messages.info(self.request, 'Por favor inicia sesión para continuar.')
            return redirect('accounts:login')
        messages.warning(
            self.request,
            'Necesitas completar tu pago para acceder al contenido del curso.'
        )
        return redirect('payments:checkout')


class PaidOnlyUserRequiredMixin(UserPassesTestMixin):
    """v3.42: stricter access gate than `PaidUserRequiredMixin`.

    Grants access ONLY to users who have actually paid the course fee
    (`profile.has_paid=True`). 7-day free-trial / free-pass users are
    explicitly excluded, even while their trial is active.

    Use this for downloadable artefacts (PDFs, code bundles, certificates)
    where we don't want trial users to walk away with permanent material.
    The trial is for *experiencing* the platform; paid status unlocks
    everything that lives outside the auth session.

    Superusers and Django staff still pass (admin debugging).
    """

    def test_func(self):
        user = self.request.user
        if not user.is_authenticated:
            return False

        # Django superusers + staff always have access (admin debugging).
        if user.is_superuser or user.is_staff:
            return True

        if hasattr(user, 'profile'):
            # `has_paid` is set ONLY by `grant_access()` on a real Stripe
            # payment (see apps/payments/views.py + webhooks.py). It is
            # NOT flipped on by `grant_free_trial()`, so trial users
            # naturally fail this test.
            return bool(user.profile.has_paid)

        return False

    def handle_no_permission(self):
        if not self.request.user.is_authenticated:
            messages.info(self.request, 'Por favor inicia sesión para continuar.')
            return redirect('accounts:login')
        messages.warning(
            self.request,
            'Los materiales descargables están reservados para usuarios con acceso completo. '
            'Completa tu pago para descargarlos.'
        )
        return redirect('payments:checkout')


class SuperuserRequiredMixin(UserPassesTestMixin):
    """Mixin requiring user to be Django superuser."""

    def test_func(self):
        return (
            self.request.user.is_authenticated and
            self.request.user.is_superuser
        )

    def handle_no_permission(self):
        if not self.request.user.is_authenticated:
            messages.info(self.request, 'Por favor inicia sesión para continuar.')
            return redirect('accounts:login')
        messages.error(self.request, 'Acceso denegado. Se requiere superusuario.')
        return redirect('landing:index')
