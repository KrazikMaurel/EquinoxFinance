"""
Global context processors for YoCode templates.
"""
from django.conf import settings


def global_context(request):
    """
    Add global variables to all templates.
    """
    context = {
        'PROJECT_NAME': getattr(settings, 'PROJECT_NAME', 'Equinox Finance'),
        'PROJECT_VERSION': getattr(settings, 'PROJECT_VERSION', ''),
        'SITE_URL': getattr(settings, 'SITE_URL', ''),
        'DEBUG': settings.DEBUG,
        'STRIPE_PUBLIC_KEY': getattr(settings, 'STRIPE_PUBLIC_KEY', ''),
    }

    # Add user-specific context if authenticated
    if request.user.is_authenticated:
        user = request.user

        # Superusers and staff always have full access
        if user.is_superuser or user.is_staff:
            context.update({
                'user_has_paid': True,
                'user_is_admin': True,
                'can_access_content': True,
            })
        else:
            # Regular users - check profile
            try:
                profile = user.profile
                context.update({
                    'user_has_paid': profile.has_paid,
                    'user_is_admin': profile.is_admin,
                    'can_access_content': profile.can_access_content,
                })
            except AttributeError:
                context.update({
                    'user_has_paid': False,
                    'user_is_admin': False,
                    'can_access_content': False,
                })
    else:
        context.update({
            'user_has_paid': False,
            'user_is_admin': False,
            'can_access_content': False,
        })

    return context
