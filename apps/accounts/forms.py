"""
Account forms for registration and authentication.
"""
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm, SetPasswordForm, PasswordResetForm
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password

try:  # Django ships this private helper; guard in case it ever moves.
    from django.contrib.auth.forms import _unicode_ci_compare
except Exception:  # pragma: no cover - defensive fallback
    def _unicode_ci_compare(s1, s2):
        return (s1 or '').casefold() == (s2 or '').casefold()


class UserRegistrationForm(forms.ModelForm):
    """User registration form."""

    email = forms.EmailField(
        label='Correo electronico',
        widget=forms.EmailInput(attrs={
            'class': 'w-full px-4 py-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-brand-500 focus:border-brand-500',
            'placeholder': 'tu-correo@email.com'
        })
    )

    first_name = forms.CharField(
        label='Nombre',
        max_length=30,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-brand-500 focus:border-brand-500',
            'placeholder': 'Tu nombre'
        })
    )

    last_name = forms.CharField(
        label='Apellido',
        max_length=30,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-brand-500 focus:border-brand-500',
            'placeholder': 'Tu apellido'
        })
    )

    password = forms.CharField(
        label='Contrasena',
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-brand-500 focus:border-brand-500',
            'placeholder': 'Mínimo 8 caracteres'
        })
    )

    password_confirm = forms.CharField(
        label='Confirmar contrasena',
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-brand-500 focus:border-brand-500',
            'placeholder': 'Repite tu contraseña'
        })
    )

    class Meta:
        model = User
        fields = ['email', 'first_name', 'last_name']

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError(
                'No se pudo completar el registro con este correo. '
                'Si ya tienes cuenta, intenta iniciar sesión.'
            )
        return email

    def clean_password(self):
        password = self.cleaned_data.get('password')
        # Use Django's full password validation (length, common passwords, similarity, numeric)
        validate_password(password, user=self.instance)
        return password

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        password_confirm = cleaned_data.get('password_confirm')

        if password and password_confirm and password != password_confirm:
            raise forms.ValidationError('Las contraseñas no coinciden.')

        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data['email']  # Use email as username
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user


class UserLoginForm(AuthenticationForm):
    """
    Custom login form that accepts either username or email.
    This allows both regular users (who use email as username) and
    superusers (who may have a different username) to log in.
    """

    username = forms.CharField(
        label='Usuario o Correo electronico',
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-brand-500 focus:border-brand-500',
            'placeholder': 'tu@email.com',
            'autofocus': True
        })
    )

    password = forms.CharField(
        label='Contrasena',
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-brand-500 focus:border-brand-500',
            'placeholder': 'Tu contraseña'
        })
    )

    error_messages = {
        'invalid_login': 'Usuario/correo electronico o contraseña incorrectos.',
        'inactive': 'Esta cuenta esta desactivada.',
    }

    def clean(self):
        username = self.cleaned_data.get('username')
        password = self.cleaned_data.get('password')

        if username and password:
            # First, try to authenticate with the given username
            self.user_cache = authenticate(
                self.request,
                username=username,
                password=password
            )

            # If that fails and the input looks like an email, try to find
            # the user by email and authenticate with their username
            if self.user_cache is None and '@' in username:
                try:
                    user = User.objects.get(email=username)
                    self.user_cache = authenticate(
                        self.request,
                        username=user.username,
                        password=password
                    )
                except User.DoesNotExist:
                    pass

            if self.user_cache is None:
                raise self.get_invalid_login_error()
            else:
                self.confirm_login_allowed(self.user_cache)

        return self.cleaned_data


class CustomSetPasswordForm(SetPasswordForm):
    """
    Custom set password form with Tailwind CSS styling.
    Used for password reset confirmation.
    """

    new_password1 = forms.CharField(
        label='Nueva contraseña',
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-3 pr-12 border border-slate-300 rounded-xl focus:ring-2 focus:ring-brand-500 focus:border-brand-500 transition-colors',
            'placeholder': 'Mínimo 8 caracteres',
            'autocomplete': 'new-password',
            'id': 'id_new_password1'
        }),
        strip=False,
    )

    new_password2 = forms.CharField(
        label='Confirmar contraseña',
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-3 pr-12 border border-slate-300 rounded-xl focus:ring-2 focus:ring-brand-500 focus:border-brand-500 transition-colors',
            'placeholder': 'Repite tu nueva contraseña',
            'autocomplete': 'new-password',
            'id': 'id_new_password2'
        }),
        strip=False,
    )

    def clean_new_password1(self):
        password = self.cleaned_data.get('new_password1')
        if password:
            validate_password(password, user=self.user)
        return password


class CustomPasswordResetForm(PasswordResetForm):
    """Password-reset request form that ALSO emails accounts which do not yet
    have a usable password (e.g. users created via Google sign-in).

    Django's default `PasswordResetForm.get_users()` filters out any user where
    `has_usable_password()` is False. Social-login (Google) accounts have an
    unusable password, so they requested a reset, saw the "te enviamos un correo"
    confirmation, but never actually received an email. This override drops that
    filter so those users can SET a password through the reset link and then sign
    in with email + password. Inactive accounts are still excluded.
    """

    def get_users(self, email):
        email_field_name = User.get_email_field_name()
        active_users = User._default_manager.filter(**{
            f'{email_field_name}__iexact': email,
            'is_active': True,
        })
        return (
            u for u in active_users
            if _unicode_ci_compare(email, getattr(u, email_field_name))
        )
