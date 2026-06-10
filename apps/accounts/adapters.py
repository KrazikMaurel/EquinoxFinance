"""
Custom Allauth Adapters for YoCode

These adapters handle social login integration with the existing
UserProfile model and ensure proper user setup after social signup.
"""

import logging

from allauth.account.adapter import DefaultAccountAdapter
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from django.contrib.auth.models import User

logger = logging.getLogger(__name__)


class YoCodeAccountAdapter(DefaultAccountAdapter):
    """
    Custom account adapter for YoCode.
    Handles standard email/password account operations.
    """

    def save_user(self, request, user, form, commit=True):
        """
        Save user and ensure UserProfile is created.
        The UserProfile is auto-created via signal, but we ensure
        any additional setup happens here.
        """
        user = super().save_user(request, user, form, commit=commit)
        return user

    def get_login_redirect_url(self, request):
        """
        Return the login redirect URL based on user state.
        """
        user = request.user
        if hasattr(user, 'profile') and user.profile.has_paid:
            return '/curso/dashboard/'
        return '/pagos/checkout/'


class YoCodeSocialAccountAdapter(DefaultSocialAccountAdapter):
    """
    Custom social account adapter for YoCode.
    Handles Google OAuth integration.
    """

    def pre_social_login(self, request, sociallogin):
        """
        Called before a social login is processed.
        If a user exists with the same email, connect the social account.
        """
        # If the social account is already connected, do nothing
        if sociallogin.is_existing:
            return

        # Check if a user with this email already exists
        email = sociallogin.account.extra_data.get('email')
        if email:
            try:
                existing_user = User.objects.get(email=email)
                # Connect the social account to the existing user
                sociallogin.connect(request, existing_user)
            except User.DoesNotExist:
                pass

    def save_user(self, request, sociallogin, form=None):
        """
        Save user from social login and ensure UserProfile is set up.
        """
        user = super().save_user(request, sociallogin, form)

        # Update user profile with social data if available
        if hasattr(user, 'profile'):
            # Get extra data from social account
            extra_data = sociallogin.account.extra_data

            # For Google, we might have name and picture
            if sociallogin.account.provider == 'google':
                # Update first/last name if not set
                if not user.first_name:
                    user.first_name = extra_data.get('given_name', '')
                if not user.last_name:
                    user.last_name = extra_data.get('family_name', '')
                user.save()

        # Send welcome email (non-blocking)
        try:
            from apps.notifications.email_service import send_welcome_email
            send_welcome_email(user)
        except Exception:
            logger.exception("Failed to send welcome email for social login user")

        # Send admin notification about new registration (non-blocking)
        try:
            from apps.notifications.email_service import send_admin_new_registration_email
            provider = sociallogin.account.provider.title() if sociallogin.account.provider else 'OAuth'
            send_admin_new_registration_email(user, registration_method=f'Google {provider}')
        except Exception:
            logger.exception("Failed to send admin registration email for social login user")

        return user

    def get_login_redirect_url(self, request):
        """
        Return the login redirect URL after social login.
        """
        user = request.user
        if hasattr(user, 'profile') and user.profile.has_paid:
            return '/curso/dashboard/'
        return '/pagos/checkout/'

    def is_auto_signup_allowed(self, request, sociallogin):
        """
        Allow auto-signup for social accounts.
        This means users can sign up directly without a separate form.
        """
        return True

    def populate_user(self, request, sociallogin, data):
        """
        Populate user data from social account.
        """
        user = super().populate_user(request, sociallogin, data)

        # Generate a username if not provided
        if not user.username:
            email = data.get('email', '')
            if email:
                # Use the part before @ as username
                base_username = email.split('@')[0]
                username = base_username
                counter = 1

                # Ensure unique username
                while User.objects.filter(username=username).exists():
                    username = f"{base_username}{counter}"
                    counter += 1

                user.username = username

        return user
