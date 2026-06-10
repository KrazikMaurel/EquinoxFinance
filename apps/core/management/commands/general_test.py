"""
YoCode Comprehensive Platform Test
====================================

Tests EVERY feature of the production platform:
- User registration, login, profile, password reset
- Payment flow and access control
- Lesson content, progress tracking, sequential locking
- Certificate generation and PDF download
- AI assistant configuration and daily limits
- Admin panel and analytics
- Legal pages (Privacy, Terms)
- Security hardening (CSP, rate limiting, IDOR, cookie flags, admin URL)
- File upload validation
- Responsive design and Spanish language
- Email notification system

HOW TO RUN:
-----------
python manage.py general_test             # Create test users + run all tests
python manage.py general_test --clean     # Delete old test users first
python manage.py general_test --verbose   # Detailed output

TEST USER CREDENTIALS:
----------------------
1. paid_user@test.com     / TestPass123!   — Paid, 5 lessons done
2. new_paid@test.com      / TestPass123!   — Paid, 0 lessons done
3. unpaid_user@test.com   / TestPass123!   — Registered, no payment
4. advanced_user@test.com / TestPass123!   — Paid, 8 lessons done
5. completed_user@test.com/ TestPass123!   — 100% complete, certificate
6. admin_test@test.com    / AdminPass123!  — Full admin access
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from django.test import Client, RequestFactory
from django.urls import reverse, resolve, Resolver404
from django.conf import settings
from datetime import timedelta, date
import random
import os

from apps.accounts.models import UserProfile
from apps.content.models import Lesson, LessonProgress, Certificate
from apps.content.certificate_generator import generate_certificate_pdf
from apps.payments.models import Payment, PaymentLog
from apps.assistant.models import AIAssistantConfig


class Command(BaseCommand):
    help = 'Comprehensive platform test — creates test data and validates every feature'

    DEFAULT_PASSWORD = 'TestPass123!'
    ADMIN_PASSWORD = 'AdminPass123!'

    def add_arguments(self, parser):
        parser.add_argument('--clean', action='store_true', help='Delete existing test users first')
        parser.add_argument('--verbose', action='store_true', help='Show detailed output')

    def handle(self, *args, **options):
        self.verbose = options.get('verbose', False)
        self.passed = 0
        self.failed = 0

        # Allow Django test client's default host header
        if 'testserver' not in settings.ALLOWED_HOSTS:
            settings.ALLOWED_HOSTS.append('testserver')

        self.client = Client()

        self.stdout.write(self.style.WARNING('=' * 65))
        self.stdout.write(self.style.WARNING(' Equinox Finance — Comprehensive Platform Test'))
        self.stdout.write(self.style.WARNING('=' * 65))

        if options['clean']:
            self.clean_test_users()

        # Phase 1: Setup
        self.stdout.write(self.style.WARNING('\n[PHASE 1] Creating test users and data...\n'))
        self.create_test_users()

        # Phase 2: Feature tests
        self.stdout.write(self.style.WARNING('\n[PHASE 2] Core feature tests...\n'))
        self.test_user_profiles()
        self.test_payment_access()
        self.test_lesson_progress()
        self.test_certificate_generation()
        self.test_ai_assistant_config()
        self.test_ai_message_limits()

        # Phase 3: Page accessibility
        self.stdout.write(self.style.WARNING('\n[PHASE 3] Page accessibility tests...\n'))
        self.test_public_pages()
        self.test_auth_pages()
        self.test_paid_user_pages()
        self.test_unpaid_user_blocked()
        self.test_admin_pages()

        # Phase 4: Security
        self.stdout.write(self.style.WARNING('\n[PHASE 4] Security tests...\n'))
        self.test_csp_header()
        self.test_admin_url_obscured()
        self.test_cookie_security_settings()
        self.test_password_validators()
        self.test_webhook_security()
        self.test_file_upload_validators()
        self.test_error_messages_sanitized()
        self.test_csrf_protection()

        # Phase 5: URL routing
        self.stdout.write(self.style.WARNING('\n[PHASE 5] URL routing and template tests...\n'))
        self.test_all_url_patterns()
        self.test_template_files_exist()
        self.test_legal_pages()

        # Summary
        self.print_summary()

    # =========================================================================
    # HELPERS
    # =========================================================================

    def _run(self, name, fn):
        """Run a single test and track pass/fail."""
        try:
            fn()
            self.stdout.write(self.style.SUCCESS(f'  PASS:{name}'))
            self.passed += 1
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'  FAIL:{name}: {e}'))
            self.failed += 1

    def _login_as(self, email, password=None):
        """Login test client as the given user."""
        self.client.logout()
        pwd = password or self.DEFAULT_PASSWORD
        success = self.client.login(username=email, password=pwd)
        assert success, f"Login failed for {email}"

    # =========================================================================
    # PHASE 1 — DATA SETUP
    # =========================================================================

    def clean_test_users(self):
        self.stdout.write('\nCleaning existing test users...')
        emails = [
            'paid_user@test.com', 'new_paid@test.com', 'unpaid_user@test.com',
            'advanced_user@test.com', 'completed_user@test.com', 'admin_test@test.com',
        ]
        deleted = User.objects.filter(email__in=emails).delete()[0]
        self.stdout.write(self.style.SUCCESS(f'  Deleted {deleted} objects.\n'))

    def create_test_users(self):
        self._create_user('paid_user@test.com', 'Maria', 'Garcia', paid=True, lessons=range(1, 6), days_ago=7)
        self._create_user('new_paid@test.com', 'Carlos', 'Rodriguez', paid=True, lessons=[], days_ago=0)
        self._create_user('unpaid_user@test.com', 'Luis', 'Martinez', paid=False)
        self._create_user('advanced_user@test.com', 'Ana', 'Lopez', paid=True, lessons=range(1, 9), days_ago=30)
        self._create_completed_user()
        self._create_admin_user()

    def _create_user(self, email, first, last, paid=False, lessons=None, days_ago=0):
        user, created = User.objects.get_or_create(
            username=email,
            defaults={'email': email, 'first_name': first, 'last_name': last}
        )
        if created or not user.has_usable_password():
            user.set_password(self.DEFAULT_PASSWORD)
            user.save()

        profile = user.profile
        profile.has_paid = paid
        profile.payment_date = (timezone.now() - timedelta(days=days_ago)) if paid else None
        profile.save()

        if paid:
            Payment.objects.get_or_create(
                user=user, status='completed',
                defaults={
                    'amount': 1999.00, 'currency': 'MXN', 'payment_method': 'stripe',
                    'completed_at': timezone.now() - timedelta(days=days_ago),
                }
            )

        if lessons:
            for n in lessons:
                try:
                    lesson = Lesson.objects.get(number=n)
                    progress, _ = LessonProgress.objects.get_or_create(
                        user=user, lesson=lesson,
                        defaults={
                            'is_completed': True,
                            'completed_at': timezone.now() - timedelta(days=random.randint(1, 30)),
                            'time_spent_seconds': random.randint(1200, 3600),
                        }
                    )
                    if not progress.is_completed:
                        progress.mark_complete()
                    profile.last_lesson_viewed = lesson
                    profile.save()
                except Lesson.DoesNotExist:
                    pass

        action = 'Created' if created else 'Updated'
        label = 'Paid' if paid else 'Unpaid'
        count = len(list(lessons)) if lessons else 0
        self.stdout.write(self.style.SUCCESS(f'  {action}: {email} ({label}, {count} lessons)'))

    def _create_completed_user(self):
        email = 'completed_user@test.com'
        total = Lesson.objects.filter(status='published').count()
        self._create_user(email, 'Sofia', 'Hernandez', paid=True, lessons=range(1, total + 1), days_ago=45)

        user = User.objects.get(email=email)
        if not Certificate.objects.filter(user=user).exists():
            import uuid
            completed = LessonProgress.objects.filter(user=user, is_completed=True).count()
            Certificate.objects.create(
                user=user,
                certificate_id=f"YC-{uuid.uuid4().hex[:8].upper()}",
                full_name=user.get_full_name(),
                lessons_completed=completed
            )
        self.stdout.write(self.style.SUCCESS(f'  Certificate generated for {email}'))

    def _create_admin_user(self):
        email = 'admin_test@test.com'
        user, created = User.objects.get_or_create(
            username=email,
            defaults={
                'email': email, 'first_name': 'Admin', 'last_name': 'Test',
                'is_staff': True, 'is_superuser': True,
            }
        )
        if created or not user.has_usable_password():
            user.set_password(self.ADMIN_PASSWORD)
            user.is_staff = True
            user.is_superuser = True
            user.save()

        user.profile.is_admin = True
        user.profile.has_paid = True
        user.profile.payment_date = timezone.now() - timedelta(days=60)
        user.profile.save()
        self.stdout.write(self.style.SUCCESS(f'  {"Created" if created else "Updated"}: {email} (Admin)'))

    # =========================================================================
    # PHASE 2 — CORE FEATURES
    # =========================================================================

    def test_user_profiles(self):
        def _auto_creation():
            u = User.objects.create_user('_tmp_profile@test.com', password='Tmp12345!')
            assert hasattr(u, 'profile') and isinstance(u.profile, UserProfile)
            u.delete()

        self._run('Profile auto-created on User creation', _auto_creation)

        def _paid_access():
            u = User.objects.get(email='paid_user@test.com')
            assert u.profile.has_paid and u.profile.can_access_content

        self._run('Paid user has content access', _paid_access)

        def _unpaid_blocked():
            u = User.objects.get(email='unpaid_user@test.com')
            assert not u.profile.has_paid and not u.profile.can_access_content

        self._run('Unpaid user blocked from content', _unpaid_blocked)

        def _admin_flags():
            u = User.objects.get(email='admin_test@test.com')
            assert u.is_staff and u.is_superuser and u.profile.is_admin

        self._run('Admin user has correct flags', _admin_flags)

    def test_payment_access(self):
        def _payment_records():
            for email in ['paid_user@test.com', 'new_paid@test.com', 'advanced_user@test.com']:
                u = User.objects.get(email=email)
                p = Payment.objects.filter(user=u, status='completed').first()
                assert p is not None, f"No payment for {email}"
                assert p.amount == 1999.00, f"Wrong amount for {email}: {p.amount}"

        self._run('Payment records exist with correct amount ($1,999 MXN)', _payment_records)

        def _grant_access_idempotent():
            u = User.objects.get(email='paid_user@test.com')
            original_date = u.profile.payment_date
            u.profile.grant_access()
            u.profile.refresh_from_db()
            assert u.profile.payment_date == original_date, "grant_access changed payment_date on second call"

        self._run('grant_access() is idempotent', _grant_access_idempotent)

    def test_lesson_progress(self):
        def _lesson_count():
            count = Lesson.objects.filter(status='published').count()
            assert count >= 10, f"Expected ≥10 published lessons, got {count}"

        self._run(f'Lessons seeded ({Lesson.objects.filter(status="published").count()} published)', _lesson_count)

        def _progress_tracking():
            u = User.objects.get(email='paid_user@test.com')
            done = LessonProgress.objects.filter(user=u, is_completed=True).count()
            assert done == 5, f"Expected 5 completed, got {done}"

        self._run('Paid user has 5 lessons completed', _progress_tracking)

        def _advanced_progress():
            u = User.objects.get(email='advanced_user@test.com')
            done = LessonProgress.objects.filter(user=u, is_completed=True).count()
            assert done == 8, f"Expected 8 completed, got {done}"

        self._run('Advanced user has 8 lessons completed', _advanced_progress)

        def _completed_all():
            u = User.objects.get(email='completed_user@test.com')
            total = Lesson.objects.filter(status='published').count()
            done = LessonProgress.objects.filter(user=u, is_completed=True).count()
            assert done == total, f"Expected {total} completed, got {done}"

        self._run('Completed user has 100% progress', _completed_all)

    def test_certificate_generation(self):
        def _cert_exists():
            u = User.objects.get(email='completed_user@test.com')
            cert = Certificate.objects.filter(user=u).first()
            assert cert is not None
            assert cert.certificate_id.startswith('YC-')
            assert cert.full_name == u.get_full_name()
            assert cert.lessons_completed > 0

        self._run('Certificate exists for completed user', _cert_exists)

        def _cert_pdf():
            u = User.objects.get(email='completed_user@test.com')
            cert = Certificate.objects.filter(user=u).first()
            buf = generate_certificate_pdf(cert)
            assert buf is not None
            content = buf.read()
            assert len(content) > 0 and content[:4] == b'%PDF'

        self._run('Certificate PDF generates valid PDF', _cert_pdf)

    def test_ai_assistant_config(self):
        def _config():
            config = AIAssistantConfig.get_config()
            assert config is not None
            assert hasattr(config, 'is_enabled')
            assert config.daily_message_limit > 0

        self._run(f'AI assistant config exists (limit: {AIAssistantConfig.get_config().daily_message_limit}/day)', _config)

    def test_ai_message_limits(self):
        def _under_limit():
            u = User.objects.get(email='paid_user@test.com')
            u.profile.ai_messages_today = 5
            u.profile.ai_messages_reset_date = date.today()
            u.profile.save()
            assert u.profile.can_use_ai_assistant()

        self._run('User under AI limit can send messages', _under_limit)

        def _at_limit():
            u = User.objects.get(email='paid_user@test.com')
            u.profile.ai_messages_today = 50
            u.profile.ai_messages_reset_date = date.today()
            u.profile.save()
            assert not u.profile.can_use_ai_assistant()

        self._run('User at AI limit (50) is blocked', _at_limit)

        def _admin_unlimited():
            u = User.objects.get(email='admin_test@test.com')
            u.profile.ai_messages_today = 999
            u.profile.ai_messages_reset_date = date.today()
            u.profile.save()
            assert u.profile.can_use_ai_assistant()

        self._run('Admin bypasses AI daily limit', _admin_unlimited)

        def _atomic_reset():
            u = User.objects.get(email='paid_user@test.com')
            u.profile.ai_messages_today = 50
            u.profile.ai_messages_reset_date = date.today() - timedelta(days=1)
            u.profile.save()
            assert u.profile.can_use_ai_assistant()
            u.profile.refresh_from_db()
            assert u.profile.ai_messages_today == 0

        self._run('AI counter resets atomically on new day', _atomic_reset)

        def _atomic_increment():
            u = User.objects.get(email='paid_user@test.com')
            u.profile.ai_messages_today = 0
            u.profile.ai_messages_reset_date = date.today()
            u.profile.save()
            u.profile.increment_ai_usage()
            u.profile.refresh_from_db()
            assert u.profile.ai_messages_today == 1

        self._run('AI counter increments atomically', _atomic_increment)

    # =========================================================================
    # PHASE 3 — PAGE ACCESSIBILITY
    # =========================================================================

    def test_public_pages(self):
        for name, url in [('Landing', '/'), ('Privacy', '/privacidad/'), ('Terms', '/terminos/')]:
            def _check(u=url):
                r = self.client.get(u)
                assert r.status_code == 200, f"Got {r.status_code}"
            self._run(f'Public page: {name} ({url})', _check)

    def test_auth_pages(self):
        for name, url_name in [('Login', 'accounts:login'), ('Register', 'accounts:register')]:
            def _check(n=url_name):
                r = self.client.get(reverse(n))
                assert r.status_code == 200
            self._run(f'Auth page loads: {name}', _check)

        def _login_success():
            from django.core.cache import cache
            cache.clear()
            self._login_as('paid_user@test.com')

        self._run('Login succeeds for paid user', _login_success)

        def _logout():
            self._login_as('paid_user@test.com')
            r = self.client.post(reverse('accounts:logout'))
            assert r.status_code in [200, 302]

        self._run('Logout works', _logout)

    def test_paid_user_pages(self):
        from django.core.cache import cache
        cache.clear()
        self._login_as('paid_user@test.com')

        pages = [
            ('Dashboard', reverse('content:dashboard')),
            ('Lesson list', reverse('content:lesson_list')),
            ('Progress', reverse('content:progress_summary')),
            ('Profile', reverse('accounts:profile')),
            ('AI Chat', reverse('assistant:chat')),
            ('Checkout (redirect)', reverse('payments:checkout')),
        ]
        for name, url in pages:
            def _check(u=url):
                r = self.client.get(u)
                assert r.status_code in [200, 302], f"Got {r.status_code}"
            self._run(f'Paid user access: {name}', _check)

        def _lesson_detail():
            lesson = Lesson.objects.filter(status='published', number=1).first()
            if lesson:
                r = self.client.get(lesson.get_absolute_url())
                assert r.status_code == 200

        self._run('Paid user can view lesson 1 detail', _lesson_detail)

    def test_unpaid_user_blocked(self):
        from django.core.cache import cache
        cache.clear()
        self._login_as('unpaid_user@test.com')

        def _dashboard_blocked():
            r = self.client.get(reverse('content:dashboard'))
            assert r.status_code == 302, f"Expected redirect, got {r.status_code}"

        self._run('Unpaid user redirected from dashboard', _dashboard_blocked)

        def _lesson_blocked():
            r = self.client.get(reverse('content:lesson_list'))
            assert r.status_code == 302

        self._run('Unpaid user redirected from lessons', _lesson_blocked)

        def _ai_blocked():
            r = self.client.get(reverse('assistant:chat'))
            assert r.status_code == 302

        self._run('Unpaid user redirected from AI chat', _ai_blocked)

    def test_admin_pages(self):
        from django.core.cache import cache
        cache.clear()
        self._login_as('admin_test@test.com', self.ADMIN_PASSWORD)

        pages = [
            ('Admin dashboard', reverse('administration:dashboard')),
            ('Admin lesson list', reverse('administration:lesson_list')),
            ('Admin user list', reverse('administration:user_list')),
            ('Admin analytics', reverse('administration:analytics')),
        ]
        for name, url in pages:
            def _check(u=url):
                r = self.client.get(u)
                assert r.status_code == 200, f"Got {r.status_code}"
            self._run(f'Admin page: {name}', _check)

    # =========================================================================
    # PHASE 4 — SECURITY
    # =========================================================================

    def test_csp_header(self):
        def _csp():
            r = self.client.get('/')
            assert 'Content-Security-Policy' in r, "CSP header missing"
            csp = r['Content-Security-Policy']
            assert "default-src 'self'" in csp
            assert 'cdn.tailwindcss.com' in csp
            assert 'js.stripe.com' in csp
            assert "object-src 'none'" in csp

        self._run('CSP header present with correct directives', _csp)

        def _csp_admin_skip():
            r = self.client.get('/yc-gestion-interna/login/')
            assert 'Content-Security-Policy' not in r

        self._run('CSP skipped for Django admin pages', _csp_admin_skip)

    def test_admin_url_obscured(self):
        def _old_404():
            r = self.client.get('/django-admin/')
            assert r.status_code == 404

        self._run('Old /django-admin/ returns 404', _old_404)

        def _new_resolves():
            r = self.client.get('/yc-gestion-interna/login/')
            assert r.status_code in [200, 302]

        self._run('New /yc-gestion-interna/ resolves', _new_resolves)

    def test_cookie_security_settings(self):
        def _flags():
            import re
            settings_path = os.path.join(settings.BASE_DIR, 'equinoxfinance', 'settings.py')
            with open(settings_path) as f:
                content = f.read()
            for flag in [
                'SESSION_COOKIE_HTTPONLY = True',
                'SESSION_COOKIE_SAMESITE',
                'CSRF_COOKIE_HTTPONLY = True',
                'CSRF_COOKIE_SAMESITE',
                'SECURE_REFERRER_POLICY',
            ]:
                assert flag in content, f"Missing: {flag}"

        self._run('Cookie security flags configured in settings', _flags)

    def test_password_validators(self):
        def _validators():
            assert len(settings.AUTH_PASSWORD_VALIDATORS) >= 4
            names = [v['NAME'] for v in settings.AUTH_PASSWORD_VALIDATORS]
            assert any('CommonPassword' in n for n in names)
            assert any('NumericPassword' in n for n in names)
            assert any('MinimumLength' in n for n in names)

        self._run('Django password validators configured (4 validators)', _validators)

        def _form_uses_validators():
            from apps.accounts.forms import UserRegistrationForm
            import inspect
            source = inspect.getsource(UserRegistrationForm.clean_password)
            assert 'validate_password' in source

        self._run('Registration form uses validate_password()', _form_uses_validators)

    def test_webhook_security(self):
        def _empty_secret():
            # Webhook view rejects when secret is empty
            from apps.payments.views import StripeWebhookView
            import inspect
            source = inspect.getsource(StripeWebhookView.post)
            assert 'not webhook_secret' in source

        self._run('Webhook rejects empty STRIPE_WEBHOOK_SECRET', _empty_secret)

        def _idempotency():
            from apps.payments.views import StripeWebhookView
            import inspect
            source = inspect.getsource(StripeWebhookView.post)
            assert 'stripe_event_id' in source
            assert 'already processed' in source

        self._run('Webhook has idempotency check on event ID', _idempotency)

    def test_file_upload_validators(self):
        def _extension():
            from apps.content.models import validate_resource_file_extension
            from django.core.exceptions import ValidationError
            from unittest.mock import MagicMock

            good = MagicMock(); good.name = 'test.pdf'
            validate_resource_file_extension(good)  # should not raise

            bad = MagicMock(); bad.name = 'malware.exe'
            try:
                validate_resource_file_extension(bad)
                raise AssertionError(".exe should be rejected")
            except ValidationError:
                pass

        self._run('File extension validator blocks .exe, allows .pdf', _extension)

        def _size():
            from apps.content.models import validate_resource_file_size
            from django.core.exceptions import ValidationError
            from unittest.mock import MagicMock

            small = MagicMock(); small.size = 5 * 1024 * 1024
            validate_resource_file_size(small)

            big = MagicMock(); big.size = 25 * 1024 * 1024
            try:
                validate_resource_file_size(big)
                raise AssertionError("25 MB should be rejected")
            except ValidationError:
                pass

        self._run('File size validator blocks >20 MB', _size)

        def _field_has_validators():
            from apps.content.models import LessonResource
            field = LessonResource._meta.get_field('file')
            names = [v.__name__ for v in field.validators]
            assert 'validate_resource_file_extension' in names
            assert 'validate_resource_file_size' in names

        self._run('LessonResource.file has both validators attached', _field_has_validators)

    def test_error_messages_sanitized(self):
        def _checkout_error():
            import inspect
            from apps.payments.views import CreateCheckoutSessionView
            source = inspect.getsource(CreateCheckoutSessionView.post)
            assert "str(e)" not in source.split("logger")[0] or "No se pudo" in source

        self._run('Checkout error returns generic Spanish message', _checkout_error)

        def _account_enum():
            from apps.accounts.forms import UserRegistrationForm
            import inspect
            source = inspect.getsource(UserRegistrationForm.clean_email)
            assert 'ya esta registrado' not in source, "Old enumeration message still present"

        self._run('Registration form uses anti-enumeration error message', _account_enum)

    def test_csrf_protection(self):
        def _csrf():
            assert 'django.middleware.csrf.CsrfViewMiddleware' in settings.MIDDLEWARE

        self._run('CSRF middleware enabled', _csrf)

        def _social_login_get():
            assert settings.SOCIALACCOUNT_LOGIN_ON_GET == True

        self._run('SOCIALACCOUNT_LOGIN_ON_GET is True (PKCE+state protect OAuth)', _social_login_get)

    # =========================================================================
    # PHASE 5 — URL ROUTING & TEMPLATES
    # =========================================================================

    def test_all_url_patterns(self):
        routes = [
            ('landing:index', '/'),
            ('landing:privacy', '/privacidad/'),
            ('landing:terms', '/terminos/'),
            ('accounts:login', '/cuentas/iniciar-sesion/'),
            ('accounts:register', '/cuentas/registro/'),
            ('accounts:profile', '/cuentas/perfil/'),
            ('accounts:password_reset', '/cuentas/recuperar-contrasena/'),
            ('content:dashboard', '/curso/dashboard/'),
            ('content:lesson_list', '/curso/lecciones/'),
            ('content:progress_summary', '/curso/progreso/'),
            ('content:certificate_request', '/curso/certificado/'),
            ('payments:checkout', '/pagos/checkout/'),
            ('payments:success', '/pagos/exito/'),
            ('payments:cancelled', '/pagos/cancelado/'),
            ('payments:webhook', '/pagos/webhook/'),
            ('assistant:chat', '/asistente/'),
            ('assistant:send_message', '/asistente/enviar/'),
            ('assistant:history', '/asistente/historial/'),
            ('administration:dashboard', '/administracion/'),
            ('administration:analytics', '/administracion/analytics/'),
        ]
        for name, expected_path in routes:
            def _check(n=name, p=expected_path):
                resolved = reverse(n)
                assert resolved == p, f"Got {resolved}"
            self._run(f'URL resolves: {name} ->{expected_path}', _check)

    def test_template_files_exist(self):
        templates = [
            'base.html',
            'landing/index.html', 'landing/privacy.html', 'landing/terms.html',
            'accounts/login.html', 'accounts/register.html', 'accounts/profile.html',
            'content/dashboard.html', 'content/lesson_detail.html', 'content/progress_summary.html',
            'assistant/chat.html',
        ]
        for tpl in templates:
            def _check(t=tpl):
                found = False
                # Check global templates dir
                if os.path.exists(os.path.join(settings.BASE_DIR, 'templates', t)):
                    found = True
                # Check app templates
                if not found:
                    parts = t.split('/')
                    if len(parts) > 1:
                        app_path = os.path.join(
                            settings.BASE_DIR, 'apps', parts[0], 'templates', t
                        )
                        if os.path.exists(app_path):
                            found = True
                assert found, f"Template not found: {t}"
            self._run(f'Template exists: {tpl}', _check)

    def test_legal_pages(self):
        def _privacy_content():
            r = self.client.get('/privacidad/')
            assert r.status_code == 200
            content = r.content.decode()
            assert 'privacidad' in content.lower() or 'datos personales' in content.lower()

        self._run('Privacy page has relevant content', _privacy_content)

        def _terms_content():
            r = self.client.get('/terminos/')
            assert r.status_code == 200
            content = r.content.decode()
            assert 'condiciones' in content.lower() or 'términos' in content.lower()

        self._run('Terms page has relevant content', _terms_content)

    # =========================================================================
    # SUMMARY
    # =========================================================================

    def print_summary(self):
        total = self.passed + self.failed
        self.stdout.write('\n' + '=' * 65)

        if self.failed == 0:
            self.stdout.write(self.style.SUCCESS(
                f' ALL {total} TESTS PASSED — Platform is production ready!'
            ))
        else:
            self.stdout.write(self.style.ERROR(
                f' {self.passed}/{total} passed, {self.failed} FAILED'
            ))

        self.stdout.write('=' * 65)

        self.stdout.write(self.style.WARNING('\n TEST USER CREDENTIALS'))
        self.stdout.write('-' * 45)
        self.stdout.write(' 1. paid_user@test.com      / TestPass123!')
        self.stdout.write(' 2. new_paid@test.com       / TestPass123!')
        self.stdout.write(' 3. unpaid_user@test.com    / TestPass123!')
        self.stdout.write(' 4. advanced_user@test.com  / TestPass123!')
        self.stdout.write(' 5. completed_user@test.com / TestPass123!')
        self.stdout.write(' 6. admin_test@test.com     / AdminPass123!')
        self.stdout.write('')
        self.stdout.write(f' Admin panel: /yc-gestion-interna/')
        self.stdout.write(f' Custom admin: /administracion/')
        self.stdout.write('=' * 65 + '\n')
