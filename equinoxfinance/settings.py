import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

# Security
SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-here')
DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
# Parse ALLOWED_HOSTS from comma-separated string, stripping whitespace
ALLOWED_HOSTS = [
    host.strip()
    for host in os.getenv('ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')
    if host.strip()  # Filter out empty strings
]

# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.sites',  # Required for allauth

    # Third-party
    'ckeditor',

    # Django Allauth for Social Login
    'allauth',
    'allauth.account',
    'allauth.socialaccount',
    'allauth.socialaccount.providers.google',

    # Local apps
    'apps.accounts',
    'apps.core',
    'apps.landing',
    'apps.content',
    'apps.payments',
    'apps.administration',
    'apps.notifications',
    'apps.assistant',  # AI Assistant
    'apps.marketing',  # Gemini Marketing Engine (admin-only content studio)
]

# Site ID for django.contrib.sites (required for allauth)
SITE_ID = 1

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'allauth.account.middleware.AccountMiddleware',  # Required for allauth
    'apps.core.security_middleware.ContentSecurityPolicyMiddleware',  # CSP headers
]

# Authentication backends (required for allauth)
AUTHENTICATION_BACKENDS = [
    'django.contrib.auth.backends.ModelBackend',  # Default Django backend
    'allauth.account.auth_backends.AuthenticationBackend',  # Allauth backend
]

ROOT_URLCONF = 'equinoxfinance.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'apps.core.context_processors.global_context',
            ],
        },
    },
]

WSGI_APPLICATION = 'equinoxfinance.wsgi.application'

# =============================================================================
# DATABASE CONFIGURATION
# =============================================================================

# Check if running on PythonAnywhere (production)
ON_PYTHONANYWHERE = 'PYTHONANYWHERE_DOMAIN' in os.environ

if ON_PYTHONANYWHERE:
    # Production: PythonAnywhere PostgreSQL
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': os.getenv('DB_NAME'),
            'USER': os.getenv('DB_USER'),
            'PASSWORD': os.getenv('DB_PASSWORD'),
            'HOST': os.getenv('DB_HOST'),  # e.g., 'yourusername-1234.postgres.pythonanywhere-services.com'
            'PORT': os.getenv('DB_PORT', '10123'),  # PythonAnywhere uses non-standard port
            'OPTIONS': {
                'sslmode': 'require',
            },
        }
    }
else:
    # Development: SQLite or local PostgreSQL
    DATABASES = {
        'default': {
            'ENGINE': os.getenv('DB_ENGINE', 'django.db.backends.sqlite3'),
            'NAME': os.getenv('DB_NAME', BASE_DIR / 'db.sqlite3'),
            'USER': os.getenv('DB_USER', ''),
            'PASSWORD': os.getenv('DB_PASSWORD', ''),
            'HOST': os.getenv('DB_HOST', ''),
            'PORT': os.getenv('DB_PORT', ''),
        }
    }

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# Internationalization
LANGUAGE_CODE = 'es-mx'
TIME_ZONE = 'America/Mexico_City'
USE_I18N = True
USE_TZ = True

# Static files
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'

# Use whitenoise for static files
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

# Media files
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Authentication
LOGIN_URL = '/cuentas/iniciar-sesion/'
LOGIN_REDIRECT_URL = '/curso/dashboard/'
LOGOUT_REDIRECT_URL = '/'

# =============================================================================
# EMAIL CONFIGURATION
# Uses Gmail Workspace account: admin@yocode.mx
# =============================================================================
EMAIL_BACKEND = os.getenv('EMAIL_BACKEND', 'django.core.mail.backends.console.EmailBackend')
EMAIL_HOST = os.getenv('EMAIL_HOST', 'smtp.gmail.com')
EMAIL_PORT = int(os.getenv('EMAIL_PORT', 587))
EMAIL_USE_TLS = os.getenv('EMAIL_USE_TLS', 'True').lower() == 'true'
EMAIL_HOST_USER = os.getenv('EMAIL_HOST_USER', 'admin@yocode.mx')
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD', '')
DEFAULT_FROM_EMAIL = os.getenv('DEFAULT_FROM_EMAIL', 'Equinox Finance <admin@yocode.mx>')
ADMIN_EMAIL = os.getenv('ADMIN_EMAIL', 'admin@yocode.mx')

# =============================================================================
# STRIPE CONFIGURATION
# =============================================================================
STRIPE_PUBLIC_KEY = os.getenv('STRIPE_PUBLIC_KEY', '')
STRIPE_SECRET_KEY = os.getenv('STRIPE_SECRET_KEY', '')
STRIPE_WEBHOOK_SECRET = os.getenv('STRIPE_WEBHOOK_SECRET', '')

# Validate critical settings in production
if not DEBUG:
    if SECRET_KEY == 'your-secret-key-here':
        raise ValueError("SECRET_KEY must be set to a secure value in production. Update your .env file.")
    if not STRIPE_WEBHOOK_SECRET:
        import logging as _log
        _log.getLogger('settings').warning("STRIPE_WEBHOOK_SECRET is not set — webhooks will be rejected.")
    # v3.72: catch the silent free-trial-email bug in production. If EMAIL_BACKEND
    # is still the console backend (the dev default) when DEBUG=False, every
    # outgoing email (trial-expired, welcome, payment-reminder, etc.) silently
    # gets printed to stdout instead of being sent via SMTP, which is why the
    # admin never sees them in Gmail's "Sent" folder. Fail loud at startup so
    # the operator notices BEFORE users go without notifications.
    if 'console' in EMAIL_BACKEND.lower():
        raise ValueError(
            "EMAIL_BACKEND is set to the console backend in production. "
            "Outgoing emails will be printed to stdout instead of sent via SMTP. "
            "Set EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend in "
            "your production .env and provide valid EMAIL_HOST_USER / "
            "EMAIL_HOST_PASSWORD (Gmail App Password)."
        )
    if not EMAIL_HOST_PASSWORD:
        import logging as _log
        _log.getLogger('settings').warning(
            "EMAIL_HOST_PASSWORD is empty in production. SMTP auth will fail "
            "and no email will be delivered. Set a Gmail App Password in .env."
        )

# Centralized pricing (MXN - Mexican Pesos)
# Equinox Finance v1: the planned model is a recurring subscription with two
# tiers, Basico $299/mes and Pro $599/mes (see PRD_EquinoxFinance + the Stripe
# Subscriptions follow-up). Until subscription-mode Checkout lands, the inherited
# one-time Checkout is repriced to the Pro full-access amount below.
COURSE_PRICE_CENTS = int(os.getenv('COURSE_PRICE_CENTS', '59900'))  # $599.00 MXN in centavos
COURSE_PRICE_DISPLAY = os.getenv('COURSE_PRICE_DISPLAY', '$599')
COURSE_PRICE_AMOUNT = float(os.getenv('COURSE_PRICE_AMOUNT', '599.00'))
COURSE_CURRENCY = os.getenv('COURSE_CURRENCY', 'MXN')
COURSE_CURRENCY_LOWER = COURSE_CURRENCY.lower()

# Subscription tiers (Equinox Finance recurring model). Básico $299/mes and
# Pro $599/mes per P_Equinox.md and the Equinox Finance pricing decision.
SUBSCRIPTION_BASIC_DISPLAY = os.getenv('SUBSCRIPTION_BASIC_DISPLAY', '$299')
SUBSCRIPTION_BASIC_CENTS = int(os.getenv('SUBSCRIPTION_BASIC_CENTS', '29900'))
SUBSCRIPTION_PRO_DISPLAY = os.getenv('SUBSCRIPTION_PRO_DISPLAY', '$599')
SUBSCRIPTION_PRO_CENTS = int(os.getenv('SUBSCRIPTION_PRO_CENTS', '59900'))

# Stripe recurring Price IDs (create the two monthly Prices in the Stripe
# Dashboard, then set these in .env). When empty (e.g. local dev without
# Stripe keys), subscription Checkout creation fails gracefully and the view
# returns a generic error — no access is granted. The webhook remains the
# authoritative source for granting/revoking access.
STRIPE_PRICE_BASIC = os.getenv('STRIPE_PRICE_BASIC', '')
STRIPE_PRICE_PRO = os.getenv('STRIPE_PRICE_PRO', '')

# Map plan slug -> (price_id, display, plan label) for the subscription views.
SUBSCRIPTION_PLANS = {
    'basic': {
        'price_id': STRIPE_PRICE_BASIC,
        'display': SUBSCRIPTION_BASIC_DISPLAY,
        'cents': SUBSCRIPTION_BASIC_CENTS,
        'label': 'Básico',
    },
    'pro': {
        'price_id': STRIPE_PRICE_PRO,
        'display': SUBSCRIPTION_PRO_DISPLAY,
        'cents': SUBSCRIPTION_PRO_CENTS,
        'label': 'Pro',
    },
}

# =============================================================================
# GOOGLE GEMINI AI CONFIGURATION
# =============================================================================
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')
# Gemini image model ("Nano Banana"), used by the marketing image engine as a
# text-free hero/background generator (Tier 2 + Canva hero ingredient).
GEMINI_IMAGE_MODEL = os.getenv('GEMINI_IMAGE_MODEL', 'gemini-2.5-flash-image-preview')

# =============================================================================
# MARKETING IMAGE ENGINE (in-platform, free, self-hosted)
# =============================================================================
# The marketing image generator's primary tier renders an on-brand HTML/CSS
# template to PNG (WeasyPrint -> PDF -> PyMuPDF). It degrades safely to the
# Gemini "Nano Banana" image, then to the deterministic Pillow card, so it
# never hard-fails. Set this to '0' to skip the HTML tier (e.g. if WeasyPrint's
# system libraries are unavailable on a given host).
# NOTE: the Canva Connect integration was evaluated and DEPRECATED (Brand
# Template autofill requires a Canva Enterprise plan, ~$18k-50k/yr). See
# marketing_tool.md for the rationale; the in-platform engine replaces it.
MARKETING_HTML_IMAGE_ENABLED = os.getenv('MARKETING_HTML_IMAGE_ENABLED', '1') not in ('0', 'false', 'False')

# =============================================================================
# SITE CONFIGURATION
# =============================================================================
SITE_URL = os.getenv('SITE_URL', 'http://localhost:8000')
# v3.36: brand name updated platform-wide. Used as `{{ PROJECT_NAME }}`
# in templates and as a default site label in emails/page titles.
PROJECT_NAME = 'Equinox Finance'

# v3.74: project version surfaced in the public footer per bugs.md #2 for the
# operator's personal control ("which deploy is live right now?"). Bump this
# in lockstep with PRD_YoCode.md's top-level `**Version:**` line on every
# release. Read by apps.core.context_processors.global_context so every
# rendered template sees `{{ PROJECT_VERSION }}` without per-view plumbing.
PROJECT_VERSION = '1.0'

# CKEditor configuration
CKEDITOR_CONFIGS = {
    'default': {
        'toolbar': 'full',
        'height': 400,
        'width': '100%',
    },
}

# =============================================================================
# LOGGING CONFIGURATION
# =============================================================================
# Base logging config - console only (works everywhere)
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'INFO',
    },
}

# Add file handlers only in local development (not on PythonAnywhere)
if not ON_PYTHONANYWHERE:
    # Ensure logs directory exists for local development
    LOGS_DIR = BASE_DIR / 'logs'
    LOGS_DIR.mkdir(exist_ok=True)

    LOGGING['handlers']['file_debug'] = {
        'level': 'DEBUG',
        'class': 'logging.FileHandler',
        'filename': LOGS_DIR / 'debug.log',
        'formatter': 'verbose',
    }
    LOGGING['handlers']['file_error'] = {
        'level': 'ERROR',
        'class': 'logging.FileHandler',
        'filename': LOGS_DIR / 'error.log',
        'formatter': 'verbose',
    }
    LOGGING['root']['handlers'] = ['console', 'file_debug', 'file_error']

# =============================================================================
# SECURITY SETTINGS (PRODUCTION)
# =============================================================================
if not DEBUG:
    SECURE_BROWSER_XSS_FILTER = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    X_FRAME_OPTIONS = 'DENY'
    SECURE_REFERRER_POLICY = 'strict-origin-when-cross-origin'

    # Cookie security
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    CSRF_COOKIE_SECURE = True
    CSRF_COOKIE_HTTPONLY = True
    CSRF_COOKIE_SAMESITE = 'Lax'

    # HSTS - Force browsers to use HTTPS for 1 year
    SECURE_HSTS_SECONDS = 31536000  # 1 year
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True

    # PythonAnywhere handles SSL termination
    if ON_PYTHONANYWHERE:
        SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
        SECURE_SSL_REDIRECT = True

# =============================================================================
# CSRF SETTINGS FOR PYTHONANYWHERE
# =============================================================================
if ON_PYTHONANYWHERE:
    CSRF_TRUSTED_ORIGINS = [
        f"https://{host}" for host in ALLOWED_HOSTS if host != 'localhost'
    ]

# =============================================================================
# DJANGO ALLAUTH CONFIGURATION (Social Login)
# =============================================================================
# Account settings (using new format to avoid deprecation warnings)
ACCOUNT_LOGIN_METHODS = {'username', 'email'}  # Login with username or email
ACCOUNT_SIGNUP_FIELDS = ['email*', 'username*', 'password1*', 'password2*']  # Required fields
ACCOUNT_EMAIL_VERIFICATION = 'optional'  # 'mandatory', 'optional', or 'none'
ACCOUNT_SESSION_REMEMBER = True
ACCOUNT_UNIQUE_EMAIL = True
ACCOUNT_LOGIN_ON_EMAIL_CONFIRMATION = True

# Redirect URLs for allauth
ACCOUNT_LOGIN_REDIRECT_URL = LOGIN_REDIRECT_URL
ACCOUNT_LOGOUT_REDIRECT_URL = LOGOUT_REDIRECT_URL
ACCOUNT_SIGNUP_REDIRECT_URL = LOGIN_REDIRECT_URL

# Social account settings
SOCIALACCOUNT_AUTO_SIGNUP = True  # Auto-create account on first social login
SOCIALACCOUNT_EMAIL_REQUIRED = True
SOCIALACCOUNT_EMAIL_VERIFICATION = 'optional'
SOCIALACCOUNT_QUERY_EMAIL = True
SOCIALACCOUNT_LOGIN_ON_GET = True  # Allow GET for OAuth redirects (allauth uses state param + PKCE for CSRF protection)
SOCIALACCOUNT_STORE_TOKENS = False  # Don't store OAuth tokens (more secure)

# Social account adapters - connect social login to existing UserProfile
SOCIALACCOUNT_ADAPTER = 'apps.accounts.adapters.YoCodeSocialAccountAdapter'
ACCOUNT_ADAPTER = 'apps.accounts.adapters.YoCodeAccountAdapter'

# =============================================================================
# OAUTH PROVIDER CONFIGURATION
# =============================================================================
# Required environment variables for social login:
#   GOOGLE_CLIENT_ID     - From Google Cloud Console
#   GOOGLE_CLIENT_SECRET - From Google Cloud Console
#
# IMPORTANT: Error 401 "invalid_client" means credentials are missing or wrong!

# Read OAuth credentials from environment
GOOGLE_CLIENT_ID = os.getenv('GOOGLE_CLIENT_ID', '')
GOOGLE_CLIENT_SECRET = os.getenv('GOOGLE_CLIENT_SECRET', '')

# Log warning if OAuth credentials are missing (helps debug production issues)
import logging
_oauth_logger = logging.getLogger('oauth_config')

if not GOOGLE_CLIENT_ID or not GOOGLE_CLIENT_SECRET:
    _oauth_logger.warning(
        'Google OAuth credentials missing! '
        'Set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET in .env file. '
        'Google social login will not work.'
    )

SOCIALACCOUNT_PROVIDERS = {
    'google': {
        'APP': {
            'client_id': GOOGLE_CLIENT_ID,
            'secret': GOOGLE_CLIENT_SECRET,
            'key': '',
        },
        'SCOPE': [
            'openid',  # Required for OpenID Connect
            'profile',
            'email',
        ],
        'AUTH_PARAMS': {
            'access_type': 'online',
            'prompt': 'select_account',  # Always show account selector
        },
        'OAUTH_PKCE_ENABLED': True,  # More secure OAuth flow
        'VERIFIED_EMAIL': True,  # Google emails are verified
    },
}
