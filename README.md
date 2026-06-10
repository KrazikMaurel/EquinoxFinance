# YoCode - Plataforma de Aprendizaje de Automatizacion con IA

**Version:** 2.66
**Status:** Production Ready - All Tests Passing (211 unit tests + 88 integration checks)
**Last Updated:** March 19, 2026
**Language:** Spanish (Mexico)
**Production Host:** PythonAnywhere Pro

---

## Overview

YoCode es una plataforma de aprendizaje en espanol disenada para ensenar a profesionales no tecnicos a automatizar su trabajo usando inteligencia artificial. La plataforma ofrece 10 lecciones estructuradas + 1 leccion bonus que llevan al usuario desde principiante total hasta crear soluciones corporativas reales, todo con un modelo de pago unico de **$1,999 MXN** con acceso de por vida.

### Key Features

- **11 Lessons (10 + 1 Bonus)**: From Python basics to corporate automation and AI safety
- **AI Assistant**: Google Gemini-powered chat assistant embedded in lessons (50 msgs/day per user)
- **Certificate Generation**: PDF certificates upon 100% course completion
- **Stripe Payments**: Secure one-time payment processing in MXN (Mexican Pesos)
- **Social Login**: Google OAuth support via django-allauth
- **Mobile-First Design**: Tailwind CSS responsive layouts for all devices
- **Email Notifications**: Welcome emails, payment reminders, engagement reminders, invite drip campaigns, admin alerts
- **Legal Compliance**: LFPDPPP (Mexico privacy law) and PROFECO compliant
- **Custom Admin Panel**: Analytics dashboard, lesson management, user management
- **Security Hardened**: CSP headers, rate limiting, IDOR protection, atomic operations, file upload validation

---

## Technology Stack

| Component | Technology |
|-----------|------------|
| Backend | Python 3.13+, Django 5.x |
| Frontend | HTML5, Tailwind CSS 3.x, JavaScript |
| Database | PostgreSQL 14+ (production) / SQLite (development) |
| Payments | Stripe Checkout Sessions ($1,999 MXN) |
| AI Assistant | Google Gemini via google-genai SDK |
| Authentication | Django + django-allauth (Google OAuth) |
| PDF Generation | ReportLab |
| Static Files | WhiteNoise |
| Production Host | PythonAnywhere Pro |

---

## Project Structure

```
yocode/
├── apps/
│   ├── accounts/        # User auth, profiles, password reset
│   ├── administration/  # Custom admin panel & analytics
│   ├── assistant/       # AI chat with Gemini
│   ├── content/         # Lessons, progress, certificates
│   ├── core/            # Shared utilities, mixins, rate limiting, CSP middleware
│   ├── landing/         # Landing page, legal pages
│   ├── notifications/   # Email notifications & drip campaigns
│   └── payments/        # Stripe integration
├── templates/           # Base templates (base.html, 404, 500)
├── static/              # Frontend assets
├── staticfiles/         # Collected static (production)
├── manage.py
├── requirements.txt
└── yocode/
    ├── settings.py      # Django configuration + centralized pricing
    ├── urls.py
    └── wsgi.py
```

---

## Quick Start (Development)

### 1. Clone and Setup

```bash
cd yocode

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt
```

### 2. Environment Configuration

Create a `.env` file in the project root:

```env
# Development Settings
DEBUG=True
SECRET_KEY=your-development-secret-key

# Database (SQLite for development)
DB_ENGINE=django.db.backends.sqlite3
DB_NAME=db.sqlite3

# Stripe (Test Keys)
STRIPE_PUBLIC_KEY=pk_test_xxxxx
STRIPE_SECRET_KEY=sk_test_xxxxx
STRIPE_WEBHOOK_SECRET=whsec_xxxxx

# Google Gemini AI
GEMINI_API_KEY=your-gemini-api-key
```

### 3. Initialize Database

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_lessons
```

### 4. Run Development Server

```bash
python manage.py runserver
```

Visit `http://127.0.0.1:8000/` to see the landing page.

---

## Testing

### Run Unit Tests

```bash
python manage.py test
```

211 tests across all apps (accounts, content, landing, payments, assistant, notifications, core, administration).

### Run Comprehensive Platform Test

```bash
python manage.py general_test --clean
```

Runs 88 automated checks covering every feature: user profiles, payments, lessons, certificates, AI limits, page accessibility, security (CSP, rate limiting, file uploads, CSRF, admin URL), URL routing, and templates.

### Test User Credentials

| Email | Password | Description |
|-------|----------|-------------|
| paid_user@test.com | TestPass123! | Paid, 5 lessons completed |
| new_paid@test.com | TestPass123! | Paid, no progress |
| unpaid_user@test.com | TestPass123! | No payment, no access |
| advanced_user@test.com | TestPass123! | Paid, 8 lessons completed |
| completed_user@test.com | TestPass123! | Course complete, certificate |
| admin_test@test.com | AdminPass123! | Full admin access |

---

## Production Deployment (PythonAnywhere)

### 1. Upload Project

Upload files via Git or zip to PythonAnywhere.

### 2. Create Virtual Environment

```bash
mkvirtualenv yocode --python=python3.13
pip install -r requirements.txt
```

### 3. Production Environment Variables

Create `.env` with production values:

```env
# Production Settings (REQUIRED)
DEBUG=False
SECRET_KEY=your-secure-production-key
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
SITE_URL=https://yourdomain.com

# PostgreSQL Database
DB_NAME=yourusername$yocode
DB_USER=yourusername
DB_PASSWORD=your-database-password
DB_HOST=yourusername-1234.postgres.pythonanywhere-services.com
DB_PORT=10123

# Stripe (Live Keys - MXN)
STRIPE_PUBLIC_KEY=pk_live_xxxxx
STRIPE_SECRET_KEY=sk_live_xxxxx
STRIPE_WEBHOOK_SECRET=whsec_xxxxx

# Google Gemini AI
GEMINI_API_KEY=your-gemini-api-key

# Email (SMTP)
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=YoCode <noreply@yourdomain.com>

# Social Login
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
```

### 4. Initialize Production Database

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_lessons
python manage.py collectstatic --noinput
```

### 5. Configure WSGI

Edit `/var/www/yourusername_pythonanywhere_com_wsgi.py`:

```python
import os
import sys

path = '/home/yourusername/yocode'
if path not in sys.path:
    sys.path.append(path)

os.environ['DJANGO_SETTINGS_MODULE'] = 'yocode.settings'

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

### 6. Configure Static Files

In PythonAnywhere Web tab:
- URL: `/static/`
- Directory: `/home/yourusername/yocode/staticfiles/`

### 7. Setup Stripe Webhook

1. Go to Stripe Dashboard > Developers > Webhooks
2. Add endpoint: `https://yourdomain.com/pagos/webhook/`
3. Select events: `checkout.session.completed`, `payment_intent.succeeded`
4. Copy webhook secret to `.env`

See `stripe_settings.md` for the complete Stripe configuration guide.

---

## URL Reference

| Page | URL | Access |
|------|-----|--------|
| Landing | `/` | Public |
| Register | `/cuentas/registro/` | Public |
| Login | `/cuentas/iniciar-sesion/` | Public |
| Privacy | `/privacidad/` | Public |
| Terms | `/terminos/` | Public |
| Checkout | `/pagos/checkout/` | Authenticated |
| Dashboard | `/curso/dashboard/` | Paid Users |
| Lessons | `/curso/leccion/<slug>/` | Paid Users |
| Progress | `/curso/progreso/` | Paid Users |
| Profile | `/cuentas/perfil/` | Authenticated |
| AI Chat | `/asistente/` | Paid Users |
| Certificate | `/curso/certificado/` | Completed Course |
| Django Admin | `/yc-gestion-interna/` | Staff |
| Custom Admin | `/administracion/` | Admin |

---

## Security Features (v2.64-2.66)

| Feature | Details |
|---------|---------|
| **IDOR Protection** | Payment session ownership verified before granting access |
| **Rate Limiting** | Login (10/min), Register (5/min), Password Reset (3/min), Checkout (5/min), AI Chat (15/min) |
| **CSP Header** | Content-Security-Policy restricting scripts, connections, frames, objects |
| **Cookie Security** | HttpOnly, Secure, SameSite=Lax on all session/CSRF cookies |
| **Password Validation** | Django's 4 validators (length, common, numeric, similarity) |
| **Webhook Security** | Stripe signature verification + idempotency + empty secret rejection |
| **File Upload Validation** | Extension whitelist + 20 MB size limit on LessonResource |
| **Admin URL Obscured** | Non-guessable admin path prevents automated scanning |
| **Atomic Operations** | grant_access(), AI counter increment/reset use DB-level atomic updates |
| **Anti-Enumeration** | Registration error does not reveal if email is already registered |
| **HSTS** | 1 year with subdomains and preload |
| **DEBUG=False Default** | App defaults to production mode; crashes if SECRET_KEY is placeholder |

---

## Pricing Configuration

All pricing is centralized in `yocode/settings.py`:

```python
COURSE_PRICE_CENTS = 199900      # $1,999.00 MXN in centavos
COURSE_PRICE_DISPLAY = '$1,999'  # Display format
COURSE_PRICE_AMOUNT = 1999.00    # Numeric amount
COURSE_CURRENCY = 'MXN'          # Currency code
```

To change pricing, update these values in `settings.py` or override via `.env` environment variables. All views and templates read from these settings automatically.

---

## Legal Compliance

### Mexico Requirements
- **LFPDPPP**: Privacy Notice at `/privacidad/`
- **PROFECO**: 7-day refund policy in Terms at `/terminos/`
- **ARCO Rights**: Data access/rectification/cancellation/opposition

### Before Launch
Update placeholders in legal pages:
- Company name and RFC
- Physical address
- Contact email
- Last update date

---

## Documentation

| File | Description |
|------|-------------|
| `PRD_YoCode_v2.md` | Full specifications and changelog |
| `stripe_settings.md` | Stripe configuration and production setup guide |
| `design_rules.md` | UI/UX design system and Tailwind patterns |
| `Brand.md` | Brand overview for investors and partners |
| `bugs.md` | Bug tracking and enhancement log |

---

## License

Proprietary - All Rights Reserved
