"""
Comprehensive tests for YoCode Content app.
Tests cover lessons, progress tracking, certificates, and views.
"""
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from django.utils import timezone
from .models import Lesson, LessonProgress, LessonResource, Certificate
from apps.accounts.models import UserProfile


class LessonModelTest(TestCase):
    """Tests for Lesson model."""

    def setUp(self):
        self.lesson = Lesson.objects.create(
            number=1,
            title='Introducción a la IA',
            subtitle='Aprende los fundamentos',
            description='Descripción de la lección',
            content='<h1>Contenido</h1>',
            lesson_type='foundation',
            status='published',
            estimated_duration=30
        )

    def test_lesson_creation(self):
        """Test that a lesson is created correctly."""
        self.assertEqual(self.lesson.number, 1)
        self.assertEqual(self.lesson.title, 'Introducción a la IA')
        self.assertTrue(self.lesson.is_published)

    def test_slug_auto_generation(self):
        """Test that slug is auto-generated."""
        self.assertIn('leccion-1', self.lesson.slug)

    def test_get_absolute_url(self):
        """Test get_absolute_url method."""
        url = self.lesson.get_absolute_url()
        self.assertIn('/curso/leccion/', url)

    def test_get_next_lesson(self):
        """Test getting next lesson in sequence."""
        lesson2 = Lesson.objects.create(
            number=2,
            title='Segunda Lección',
            subtitle='Continuación',
            description='Desc',
            content='Content',
            status='published'
        )
        next_lesson = self.lesson.get_next_lesson()
        self.assertEqual(next_lesson, lesson2)

    def test_get_previous_lesson(self):
        """Test getting previous lesson in sequence."""
        lesson2 = Lesson.objects.create(
            number=2,
            title='Segunda Lección',
            subtitle='Continuación',
            description='Desc',
            content='Content',
            status='published'
        )
        prev_lesson = lesson2.get_previous_lesson()
        self.assertEqual(prev_lesson, self.lesson)

    def test_no_next_lesson_for_last(self):
        """Test that last lesson has no next lesson."""
        next_lesson = self.lesson.get_next_lesson()
        self.assertIsNone(next_lesson)

    def test_save_defaults_order_to_number_when_unset(self):
        """v3.16: Lesson.save() must auto-fill order=number when order is unset
        so existing fixtures and ad-hoc Lesson.objects.create() calls don't
        regress (they would otherwise all share order=0 and break navigation).
        """
        l = Lesson.objects.create(
            number=42, title='X', subtitle='Y',
            description='d', content='c', status='published',
        )
        self.assertEqual(l.order, 42,
                         'Lesson.save() must default order to number when order is unset.')

    def test_get_next_lesson_uses_order_not_number(self):
        """v3.16: navigation now uses `order`, so a high-numbered lesson with a
        low `order` should appear before a lower-numbered lesson with a higher
        `order`. This mirrors the Git/GitHub flow (number=21, order=12 sits
        between number=11 and number=12)."""
        # Lesson 11-equivalent: order=11
        a = Lesson.objects.create(
            number=100, title='A', subtitle='', description='', content='',
            status='published', order=11,
        )
        # Big-number lesson inserted between 11 and 12: order=12
        b = Lesson.objects.create(
            number=200, title='B (inserted)', subtitle='', description='', content='',
            status='published', order=12,
        )
        # Lesson 12-equivalent: order=13
        c = Lesson.objects.create(
            number=101, title='C', subtitle='', description='', content='',
            status='published', order=13,
        )
        self.assertEqual(a.get_next_lesson(), b,
                         'A (order=11) should next-link to the inserted B (order=12).')
        self.assertEqual(b.get_next_lesson(), c,
                         'Inserted B (order=12) should next-link to C (order=13).')
        self.assertEqual(c.get_previous_lesson(), b,
                         'C (order=13) should previous-link to inserted B (order=12).')
        self.assertEqual(b.get_previous_lesson(), a,
                         'Inserted B (order=12) should previous-link to A (order=11).')


class LessonProgressTest(TestCase):
    """Tests for LessonProgress model."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser@example.com',
            email='testuser@example.com',
            password='testpass123'
        )
        self.lesson = Lesson.objects.create(
            number=1,
            title='Test Lesson',
            subtitle='Test',
            description='Test desc',
            content='Test content',
            status='published'
        )
        self.progress = LessonProgress.objects.create(
            user=self.user,
            lesson=self.lesson
        )

    def test_progress_creation(self):
        """Test progress record is created correctly."""
        self.assertEqual(self.progress.user, self.user)
        self.assertEqual(self.progress.lesson, self.lesson)
        self.assertFalse(self.progress.is_completed)

    def test_mark_complete(self):
        """Test marking lesson as complete."""
        self.progress.mark_complete()
        self.assertTrue(self.progress.is_completed)
        self.assertIsNotNone(self.progress.completed_at)

    def test_unique_user_lesson_combination(self):
        """Test that user-lesson combination is unique."""
        from django.db import IntegrityError
        with self.assertRaises(IntegrityError):
            LessonProgress.objects.create(
                user=self.user,
                lesson=self.lesson
            )


class CertificateModelTest(TestCase):
    """Tests for Certificate model."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='certuser@example.com',
            email='certuser@example.com',
            password='testpass123'
        )

    def test_certificate_creation(self):
        """Test certificate is created with auto-generated ID."""
        cert = Certificate.objects.create(
            user=self.user,
            full_name='Test User',
            lessons_completed=11
        )
        self.assertTrue(cert.certificate_id.startswith('YC-'))
        self.assertEqual(len(cert.certificate_id), 11)  # YC- + 8 hex chars

    def test_certificate_unique_id(self):
        """Test that each certificate has a unique ID."""
        cert1 = Certificate.objects.create(
            user=self.user,
            full_name='Test User 1',
            lessons_completed=11
        )
        cert2 = Certificate.objects.create(
            user=self.user,
            full_name='Test User 2',
            lessons_completed=11
        )
        self.assertNotEqual(cert1.certificate_id, cert2.certificate_id)

    def test_certificate_pdf_has_no_alpha_state_bleed(self):
        """v3.33 regression guard: the certificate PDF MUST NOT contain
        any `/ca` (non-stroking alpha) or `/CA` (stroking alpha) graphics
        state values. If a future change reintroduces a `Color(r, g, b, alpha)`
        anywhere in the certificate generator, that alpha gets written
        into the PDF graphics state and bleeds into subsequent operations
        — including the `c.drawImage` call for the YoCode logo, which
        then renders at ~4% opacity (the watermark-ghost bug seen in
        v3.31/v3.32). This test fails fast in CI before users see it.
        """
        import re
        from apps.content.certificate_generator import generate_certificate_pdf
        cert = Certificate.objects.create(
            user=self.user,
            full_name='Alpha Regression',
            lessons_completed=10,
        )
        pdf_bytes = generate_certificate_pdf(cert).getvalue()
        ca_values = re.findall(rb'/ca\s+([0-9.]+)', pdf_bytes)
        CA_values = re.findall(rb'/CA\s+([0-9.]+)', pdf_bytes)
        self.assertEqual(
            ca_values, [],
            'PDF must not set /ca alpha state — bleeds into the logo. '
            f'Got: {ca_values}',
        )
        self.assertEqual(
            CA_values, [],
            'PDF must not set /CA stroke alpha state. '
            f'Got: {CA_values}',
        )

    def test_certificate_black_logo_asset_exists(self):
        """v3.34 regression guard: the black version of the canonical
        brand logo (`yocodemx-black.png`) MUST be present in the static
        assets directory. It's derived from `yocodemx.png` by preserving
        the alpha channel and forcing every opaque pixel to pure black,
        and the certificate generator depends on it. If someone removes
        it during a refactor, this test fails before users see a
        fallback-text certificate.
        """
        import os
        from django.conf import settings
        path = os.path.join(
            settings.BASE_DIR, 'static', 'images', 'yocodemx-black.png',
        )
        self.assertTrue(
            os.path.exists(path),
            f'Missing canonical black logo at {path}. Regenerate from '
            'static/images/yocodemx.png by preserving alpha and forcing '
            'all opaque pixels to RGB (0, 0, 0).',
        )

    def test_certificate_pdf_logo_has_transparent_background(self):
        """v3.35 regression guard: the embedded logo image MUST be RGBA
        with a transparent background (NOT RGB composited against
        white). The v3.34 white-composite encoding rendered a visible
        white rectangle around the wordmark on the slate-50 certificate
        background, which the user reported as "unprofessional". This
        test fails fast if anyone reintroduces the white composite.
        """
        from apps.content.certificate_generator import generate_certificate_pdf
        try:
            from pypdf import PdfReader
        except ImportError:
            self.skipTest('pypdf not installed.')

        cert = Certificate.objects.create(
            user=self.user,
            full_name='Transparent Bg Check',
            lessons_completed=10,
        )
        pdf_bytes = generate_certificate_pdf(cert).getvalue()
        # Also assert the PDF declares an SMask (image alpha mask) —
        # that's the structural evidence that we kept the alpha channel.
        self.assertIn(
            b'/SMask', pdf_bytes,
            'PDF must declare an /SMask entry for the logo image. '
            'Missing /SMask means the logo was flattened to RGB and '
            'lost its transparency — the white-rectangle regression.',
        )

        import io
        reader = PdfReader(io.BytesIO(pdf_bytes))
        images = [img.image for page in reader.pages for img in page.images]
        self.assertGreaterEqual(len(images), 1)
        logo_img = images[0]
        self.assertEqual(
            logo_img.mode, 'RGBA',
            f'Logo image must be RGBA (transparency preserved). '
            f'Got {logo_img.mode} — the white background regression is back.',
        )
        # Corner pixel must be fully transparent
        px = logo_img.load()
        corner = px[5, 5]
        self.assertEqual(
            corner[3], 0,
            f'Corner pixel must be alpha=0 (fully transparent). Got {corner}.',
        )

    def test_certificate_pdf_logo_renders_solid_black(self):
        """v3.33 regression guard: confirm the YoCode wordmark image
        embedded in the PDF is genuinely solid-black (not a low-opacity
        ghost). v3.35 update: the image is now embedded as RGBA with
        a transparent background (preserves the slate-50 certificate
        background instead of painting a white rectangle around the
        logo). The 'solid-black' assertion is now made on the alpha-
        opaque pixels only; the background is allowed to be transparent
        OR pure white (we still accept the v3.34 RGB flat-on-white
        encoding so this test doesn't pin the rendering mode).
        """
        from apps.content.certificate_generator import generate_certificate_pdf
        try:
            from pypdf import PdfReader
        except ImportError:
            self.skipTest('pypdf not installed; skipping image extraction check.')

        cert = Certificate.objects.create(
            user=self.user,
            full_name='Logo Render Check',
            lessons_completed=10,
        )
        pdf_bytes = generate_certificate_pdf(cert).getvalue()
        import io
        reader = PdfReader(io.BytesIO(pdf_bytes))
        images = []
        for page in reader.pages:
            for img in page.images:
                images.append(img.image)
        self.assertGreaterEqual(
            len(images), 1,
            'Certificate PDF must embed the YoCode logo image.',
        )
        # The logo is the only image in the cert. Inspect it.
        logo_img = images[0]
        self.assertIn(
            logo_img.mode, ('RGB', 'RGBA'),
            f'Logo must be RGB or RGBA. Got {logo_img.mode}.',
        )
        w, h = logo_img.size
        px = logo_img.load()
        # Background pixel (top-left corner): pure white OR fully transparent.
        corner = px[5, 5]
        if logo_img.mode == 'RGBA':
            self.assertEqual(
                corner[3], 0,
                f'Logo corner must be fully transparent in RGBA mode '
                f'(v3.35: no white background rectangle). Got alpha={corner[3]}.',
            )
        else:
            self.assertEqual(
                corner, (255, 255, 255),
                'Logo corner must be pure white in RGB mode.',
            )
        # Count solid-black opaque pixels — should be substantial
        # coverage of the wordmark + brain. In RGBA mode that's pixels
        # with alpha=255 AND RGB=(0,0,0); in RGB mode it's just RGB=(0,0,0).
        if logo_img.mode == 'RGBA':
            black = sum(
                1 for p in logo_img.getdata()
                if p[3] == 255 and p[:3] == (0, 0, 0)
            )
        else:
            black = sum(1 for p in logo_img.getdata() if p == (0, 0, 0))
        total = w * h
        black_pct = black / total
        self.assertGreater(
            black_pct, 0.20,
            f'Logo must have substantial solid-black coverage (>20%). '
            f'Got {black_pct*100:.1f}% — the image is washed out.',
        )


class DashboardViewTest(TestCase):
    """Tests for Dashboard view."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='dashboard@example.com',
            email='dashboard@example.com',
            password='testpass123',
            first_name='Dashboard',
            last_name='User'
        )
        # Create profile with paid status
        UserProfile.objects.filter(user=self.user).update(has_paid=True)

        # Create some lessons
        for i in range(1, 4):
            Lesson.objects.create(
                number=i,
                title=f'Lección {i}',
                subtitle=f'Subtítulo {i}',
                description='Desc',
                content='Content',
                status='published'
            )

    def test_dashboard_requires_login(self):
        """Test that dashboard requires authentication."""
        response = self.client.get(reverse('content:dashboard'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('iniciar-sesion', response.url)

    def test_dashboard_requires_payment(self):
        """Test that dashboard requires paid user."""
        # Set user as unpaid
        UserProfile.objects.filter(user=self.user).update(has_paid=False)
        self.client.login(username='dashboard@example.com', password='testpass123')
        response = self.client.get(reverse('content:dashboard'))
        self.assertEqual(response.status_code, 302)

    def test_dashboard_loads_for_paid_user(self):
        """Test dashboard loads for paid user."""
        self.client.login(username='dashboard@example.com', password='testpass123')
        response = self.client.get(reverse('content:dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'content/dashboard.html')

    def test_dashboard_shows_lessons(self):
        """Test dashboard shows all lessons."""
        self.client.login(username='dashboard@example.com', password='testpass123')
        response = self.client.get(reverse('content:dashboard'))
        self.assertEqual(len(response.context['lessons']), 3)

    def test_dashboard_shows_progress(self):
        """Test dashboard shows progress correctly."""
        self.client.login(username='dashboard@example.com', password='testpass123')
        response = self.client.get(reverse('content:dashboard'))
        self.assertEqual(response.context['total_lessons'], 3)
        self.assertEqual(response.context['completed_lessons'], 0)

    def test_continue_button_uses_last_viewed_lesson_when_accessible(self):
        """v3.32: 'Continuar aprendiendo' points to the user's last
        viewed lesson when it's accessible (the canonical happy path)."""
        UserProfile.objects.filter(user=self.user).update(
            last_lesson_viewed=Lesson.objects.get(number=1),
        )
        self.client.login(username='dashboard@example.com', password='testpass123')
        r = self.client.get(reverse('content:dashboard'))
        self.assertEqual(r.context['last_lesson'].number, 1)

    def test_continue_button_skips_locked_last_viewed_lesson(self):
        """v3.32 regression guard: if `profile.last_lesson_viewed` was
        contaminated with a locked lesson (e.g., the user clicked a
        locked lesson before we fixed the dispatch ordering), the
        'Continuar aprendiendo' CTA must NOT send them back to it —
        otherwise they get stuck in a redirect loop. Instead the CTA
        should fall through to the first uncompleted accessible
        lesson."""
        # Lesson 3 is locked because lessons 1 and 2 are not completed.
        UserProfile.objects.filter(user=self.user).update(
            last_lesson_viewed=Lesson.objects.get(number=3),
        )
        self.client.login(username='dashboard@example.com', password='testpass123')
        r = self.client.get(reverse('content:dashboard'))
        # Must fall back to the first accessible uncompleted lesson (number=1)
        self.assertEqual(r.context['last_lesson'].number, 1)

    def test_continue_button_falls_back_to_lesson_one_for_brand_new_user(self):
        """A fresh user with no `last_lesson_viewed` still gets a working
        CTA pointing to lesson 1, so the dashboard never renders the
        button hidden."""
        UserProfile.objects.filter(user=self.user).update(last_lesson_viewed=None)
        self.client.login(username='dashboard@example.com', password='testpass123')
        r = self.client.get(reverse('content:dashboard'))
        self.assertIsNotNone(r.context['last_lesson'])
        self.assertEqual(r.context['last_lesson'].number, 1)


class LessonDetailViewTest(TestCase):
    """Tests for Lesson Detail view."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='lesson@example.com',
            email='lesson@example.com',
            password='testpass123'
        )
        UserProfile.objects.filter(user=self.user).update(has_paid=True)

        self.lesson = Lesson.objects.create(
            number=1,
            title='Test Lesson',
            subtitle='Test Subtitle',
            description='Test description',
            content='<h1>Test Content</h1>',
            status='published'
        )

    def test_lesson_detail_requires_login(self):
        """Test lesson detail requires authentication."""
        response = self.client.get(self.lesson.get_absolute_url())
        self.assertEqual(response.status_code, 302)

    def test_lesson_detail_loads(self):
        """Test lesson detail loads for paid user."""
        self.client.login(username='lesson@example.com', password='testpass123')
        response = self.client.get(self.lesson.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'content/lesson_detail.html')

    def test_lesson_detail_creates_progress(self):
        """Test viewing lesson creates progress record."""
        self.client.login(username='lesson@example.com', password='testpass123')
        self.client.get(self.lesson.get_absolute_url())

        progress = LessonProgress.objects.filter(
            user=self.user,
            lesson=self.lesson
        ).first()
        self.assertIsNotNone(progress)

    def test_unpublished_lesson_not_accessible(self):
        """Test that unpublished lessons are not accessible."""
        draft_lesson = Lesson.objects.create(
            number=2,
            title='Draft Lesson',
            subtitle='Draft',
            description='Draft desc',
            content='Draft content',
            status='draft'
        )
        self.client.login(username='lesson@example.com', password='testpass123')
        response = self.client.get(f'/curso/leccion/{draft_lesson.slug}/')
        self.assertEqual(response.status_code, 404)

    def test_locked_lesson_does_not_contaminate_last_lesson_viewed(self):
        """v3.32: navigating to a sequentially-locked lesson must NOT
        update `profile.last_lesson_viewed` — otherwise the dashboard's
        'Continuar aprendiendo' button would keep pointing at an
        inaccessible lesson, sending the user into a redirect loop.

        Scenario: lesson 1 is not completed, user clicks lesson 2.
        Expected: redirect to dashboard with warning, and
        `profile.last_lesson_viewed` is still None (or whatever it was
        before — definitely NOT lesson 2).
        """
        locked_lesson = Lesson.objects.create(
            number=2,
            title='Locked Lesson',
            subtitle='Locked',
            description='Locked desc',
            content='Locked content',
            status='published',
        )
        self.client.login(username='lesson@example.com', password='testpass123')
        # Before: last_lesson_viewed is None
        self.user.profile.refresh_from_db()
        self.assertIsNone(self.user.profile.last_lesson_viewed)

        # Navigate to the locked lesson
        r = self.client.get(locked_lesson.get_absolute_url(), follow=False)
        # Expect a redirect to dashboard (lock check fires)
        self.assertEqual(r.status_code, 302)
        self.assertIn('dashboard', r.url)

        # After: last_lesson_viewed must still be None (NOT contaminated
        # with the locked lesson). This is the regression guard.
        self.user.profile.refresh_from_db()
        self.assertIsNone(
            self.user.profile.last_lesson_viewed,
            'Locked lessons must not update last_lesson_viewed, or the '
            'dashboard CTA would loop back to them.',
        )


class MarkLessonCompleteViewTest(TestCase):
    """Tests for Mark Lesson Complete view."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='complete@example.com',
            email='complete@example.com',
            password='testpass123'
        )
        UserProfile.objects.filter(user=self.user).update(has_paid=True)

        self.lesson = Lesson.objects.create(
            number=1,
            title='Test Lesson',
            subtitle='Test',
            description='Desc',
            content='Content',
            status='published'
        )

    def test_mark_complete_requires_post(self):
        """Test mark complete only accepts POST."""
        self.client.login(username='complete@example.com', password='testpass123')
        response = self.client.get(
            reverse('content:mark_complete', kwargs={'lesson_id': self.lesson.id})
        )
        self.assertEqual(response.status_code, 405)

    def test_mark_complete_creates_progress(self):
        """Test marking lesson complete creates/updates progress."""
        self.client.login(username='complete@example.com', password='testpass123')
        response = self.client.post(
            reverse('content:mark_complete', kwargs={'lesson_id': self.lesson.id})
        )

        progress = LessonProgress.objects.get(user=self.user, lesson=self.lesson)
        self.assertTrue(progress.is_completed)

    def test_mark_complete_ajax_response(self):
        """Test AJAX response for mark complete."""
        self.client.login(username='complete@example.com', password='testpass123')
        response = self.client.post(
            reverse('content:mark_complete', kwargs={'lesson_id': self.lesson.id}),
            HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['content-type'], 'application/json')

        data = response.json()
        self.assertTrue(data['success'])
        self.assertTrue(data['is_completed'])


class CertificateViewTest(TestCase):
    """Tests for Certificate views."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='cert@example.com',
            email='cert@example.com',
            password='testpass123',
            first_name='Cert',
            last_name='User'
        )
        UserProfile.objects.filter(user=self.user).update(has_paid=True)

        # Create 11 lessons (10 + 1 bonus) and complete all
        for i in range(1, 12):
            lesson = Lesson.objects.create(
                number=i,
                title=f'Lección {i}',
                subtitle=f'Subtítulo {i}',
                description='Desc',
                content='Content',
                status='published'
            )
            progress = LessonProgress.objects.create(
                user=self.user,
                lesson=lesson
            )
            progress.mark_complete()

    def test_certificate_request_page_loads(self):
        """Test certificate request page loads."""
        self.client.login(username='cert@example.com', password='testpass123')
        response = self.client.get(reverse('content:certificate_request'))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['can_generate'])

    def test_certificate_requires_100_percent(self):
        """Test certificate requires 100% completion."""
        # Create user with incomplete progress
        incomplete_user = User.objects.create_user(
            username='incomplete@example.com',
            email='incomplete@example.com',
            password='testpass123'
        )
        UserProfile.objects.filter(user=incomplete_user).update(has_paid=True)

        self.client.login(username='incomplete@example.com', password='testpass123')
        response = self.client.get(reverse('content:certificate_request'))
        self.assertFalse(response.context['can_generate'])


class LessonDetailCertificateButtonRemovedTest(TestCase):
    """v3.16: 'Genera tu certificado' / 'Obtener Certificado' CTAs are gone
    from the lesson navigation. The certificate flow must be reachable only
    from the dashboard banner once the first 10 lessons are complete.
    """

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='nocert@example.com',
            email='nocert@example.com',
            password='testpass123',
        )
        UserProfile.objects.filter(user=self.user).update(has_paid=True)
        # One lesson; this will be the "last" lesson so the cert CTA branch fires
        self.lesson = Lesson.objects.create(
            number=1, title='Solo lesson', subtitle='S',
            description='d', content='<p>c</p>',
            status='published', estimated_duration=10,
        )
        self.client.login(username='nocert@example.com', password='testpass123')

    def test_lesson_detail_does_not_link_to_certificate(self):
        """The lesson page must not contain a `/certificado/` link anywhere."""
        response = self.client.get(self.lesson.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        body = response.content.decode('utf-8')
        cert_url = reverse('content:certificate_request')
        self.assertNotIn(
            f'href="{cert_url}"', body,
            'lesson_detail.html must not link to the certificate request page anymore.',
        )
        # Also verify the literal Spanish CTA strings are gone
        self.assertNotIn('Genera tu certificado', body)
        self.assertNotIn('Obtener Certificado', body)

    def test_mark_complete_redirects_to_dashboard_when_no_next_lesson(self):
        """Completing the last lesson redirects to the dashboard, not /certificado/.

        Backwards-incompatible behaviour change in v3.16: even when the user is
        certificate-eligible, the redirect target is the dashboard so the user
        sees the certificate banner in context with the rest of their progress.
        """
        # Mark this single lesson complete, which makes get_next_lesson() return None
        url = reverse('content:mark_complete', kwargs={'lesson_id': self.lesson.id})
        response = self.client.post(url, follow=False)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('content:dashboard'))


class CourseLessonOnlyCompletionTest(TestCase):
    """v3.17: 'Marcar como completada' only exists on course lessons (1..10).
    Reference lessons (11+) don't carry completion state, and the
    `mark_complete` endpoint must reject them with 403/redirect.

    Also: the 'Preguntar al Asistente' inline button is gone from every lesson,
    and the 'Al marcar la lección como completada...' hint is gone too.
    """

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='cls@example.com',
            email='cls@example.com',
            password='testpass123',
        )
        UserProfile.objects.filter(user=self.user).update(has_paid=True)
        # Course lesson (number=1, in the certificate-bearing range)
        self.course_lesson = Lesson.objects.create(
            number=1, title='Course one', subtitle='S',
            description='d', content='<p>c</p>',
            status='published', estimated_duration=10,
        )
        # Reference lesson (number=21, outside the certificate range)
        self.reference_lesson = Lesson.objects.create(
            number=21, title='Git y GitHub', subtitle='S',
            description='d', content='<p>c</p>',
            status='published', estimated_duration=20,
        )
        self.client.login(username='cls@example.com', password='testpass123')

    def test_course_lesson_renders_marcar_button(self):
        """Lessons 1..10 must keep the 'Marcar como completada' button."""
        r = self.client.get(self.course_lesson.get_absolute_url())
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Marcar como completada')

    def test_reference_lesson_does_not_render_marcar_button(self):
        """Lessons 11+ must NOT show the 'Marcar como completada' button."""
        r = self.client.get(self.reference_lesson.get_absolute_url())
        self.assertEqual(r.status_code, 200)
        # The CTA string must be gone (the explanatory comment is fine)
        body = r.content.decode('utf-8')
        # Strip Django comments {# ... #} are server-side and not in rendered HTML, so
        # any literal occurrence in the body is the actual CTA.
        self.assertNotIn(
            '>Marcar como completada<', body,
            'Reference lessons (11+) must not surface the completion button.',
        )

    def test_lesson_does_not_render_preguntar_al_asistente_inline_button(self):
        """The two inline 'Preguntar al Asistente' / 'Preguntar al Asistente IA'
        CTAs in the action section must be gone from every lesson.
        The floating AI widget (button with title='Preguntar al Asistente IA')
        is allowed to stay because it's the canonical entry point.
        """
        for lesson in (self.course_lesson, self.reference_lesson):
            r = self.client.get(lesson.get_absolute_url())
            body = r.content.decode('utf-8')
            self.assertNotIn(
                '>Preguntar al Asistente<', body,
                'Inline "Preguntar al Asistente" CTA must be removed.',
            )
            self.assertNotIn(
                '>\n                    Preguntar al Asistente IA\n                </a>',
                body,
                'Inline "Preguntar al Asistente IA" link CTA must be removed.',
            )

    def test_lesson_does_not_render_auto_redirect_hint(self):
        """The hint 'Al marcar la lección como completada, continuarás...' must
        be gone from every lesson — the new layout no longer needs it because
        only course lessons show the button and the redirect is implicit."""
        for lesson in (self.course_lesson, self.reference_lesson):
            r = self.client.get(lesson.get_absolute_url())
            body = r.content.decode('utf-8')
            self.assertNotIn('Al marcar la lección como completada', body)

    def test_mark_complete_post_for_reference_lesson_is_rejected(self):
        """POSTing to mark_complete for a reference lesson (11+) must NOT
        write a LessonProgress row and must return a non-success response.
        """
        url = reverse('content:mark_complete', kwargs={'lesson_id': self.reference_lesson.id})
        r = self.client.post(url, follow=False)
        # Either 403 (AJAX) or 302-redirect-to-lesson-page; in both cases the
        # progress row must not exist.
        self.assertIn(r.status_code, (302, 403))
        self.assertFalse(
            LessonProgress.objects.filter(
                user=self.user, lesson=self.reference_lesson, is_completed=True,
            ).exists(),
            'Reference lessons must not be marked complete by the endpoint.',
        )

    def test_mark_complete_post_ajax_for_reference_lesson_returns_403(self):
        """The AJAX variant must return JSON 403 with a Spanish message."""
        url = reverse('content:mark_complete', kwargs={'lesson_id': self.reference_lesson.id})
        r = self.client.post(url, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertEqual(r.status_code, 403)
        # JSON body should explain why
        import json
        payload = json.loads(r.content.decode('utf-8'))
        self.assertFalse(payload.get('success'))
        self.assertIn('completada', payload.get('error', '').lower())

    def test_mark_complete_post_for_course_lesson_still_works(self):
        """Sanity: the regression in this change must NOT have broken the
        normal completion path for course lessons (1..10)."""
        url = reverse('content:mark_complete', kwargs={'lesson_id': self.course_lesson.id})
        r = self.client.post(url, follow=False)
        self.assertEqual(r.status_code, 302)
        self.assertTrue(
            LessonProgress.objects.filter(
                user=self.user, lesson=self.course_lesson, is_completed=True,
            ).exists(),
            'Course lessons must still be markable as complete.',
        )

    def test_lesson_page_does_not_leak_django_template_comments(self):
        """v3.18 regression guard: Django's `{# ... #}` comment syntax is
        single-line only. A multi-line `{# ... \n ... #}` block is treated as
        literal text and shown to the user verbatim — which happened in v3.17
        on every lesson page (the 'Completion state varies by lesson type'
        comment leaked to production).

        This test catches that class of bug by asserting the rendered HTML
        contains no `{#` token, since legitimate single-line `{# ... #}`
        comments are stripped server-side and never reach the client.
        """
        for lesson in (self.course_lesson, self.reference_lesson):
            r = self.client.get(lesson.get_absolute_url())
            body = r.content.decode('utf-8')
            self.assertNotIn(
                '{#', body,
                f'Lesson {lesson.number} leaked a Django template comment to '
                f'the rendered HTML — likely a multi-line {{# ... #}} block.',
            )
            self.assertNotIn('#}', body)


class ProgressSummaryViewTest(TestCase):
    """Tests for Progress Summary view."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='progress@example.com',
            email='progress@example.com',
            password='testpass123'
        )
        UserProfile.objects.filter(user=self.user).update(has_paid=True)

        for i in range(1, 4):
            Lesson.objects.create(
                number=i,
                title=f'Lección {i}',
                subtitle=f'Subtítulo {i}',
                description='Desc',
                content='Content',
                status='published'
            )

    def test_progress_summary_loads(self):
        """Test progress summary page loads."""
        self.client.login(username='progress@example.com', password='testpass123')
        response = self.client.get(reverse('content:progress_summary'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'content/progress_summary.html')

    def test_progress_summary_shows_stats(self):
        """Test progress summary shows correct stats."""
        self.client.login(username='progress@example.com', password='testpass123')
        response = self.client.get(reverse('content:progress_summary'))
        self.assertEqual(response.context['total_lessons'], 3)


class FileUploadValidationTest(TestCase):
    """Tests for LessonResource file upload validation."""

    def setUp(self):
        self.lesson = Lesson.objects.create(
            number=99,
            title='Upload Test Lesson',
            subtitle='Test',
            description='Test',
            content='Test content',
            status='published'
        )

    def test_allowed_extension_passes(self):
        """Files with allowed extensions pass validation."""
        from .models import validate_resource_file_extension
        from unittest.mock import MagicMock

        for ext in ['.pdf', '.py', '.xlsx', '.csv', '.zip', '.png']:
            mock_file = MagicMock()
            mock_file.name = f'testfile{ext}'
            # Should not raise
            validate_resource_file_extension(mock_file)

    def test_disallowed_extension_rejected(self):
        """Files with dangerous extensions are rejected."""
        from .models import validate_resource_file_extension
        from django.core.exceptions import ValidationError
        from unittest.mock import MagicMock

        for ext in ['.exe', '.bat', '.sh', '.php', '.jsp', '.dll']:
            mock_file = MagicMock()
            mock_file.name = f'malicious{ext}'
            with self.assertRaises(ValidationError):
                validate_resource_file_extension(mock_file)

    def test_oversized_file_rejected(self):
        """Files exceeding 20 MB are rejected."""
        from .models import validate_resource_file_size
        from django.core.exceptions import ValidationError
        from unittest.mock import MagicMock

        mock_file = MagicMock()
        mock_file.size = 25 * 1024 * 1024  # 25 MB
        with self.assertRaises(ValidationError):
            validate_resource_file_size(mock_file)

    def test_normal_size_file_passes(self):
        """Files under 20 MB pass size validation."""
        from .models import validate_resource_file_size
        from unittest.mock import MagicMock

        mock_file = MagicMock()
        mock_file.size = 5 * 1024 * 1024  # 5 MB
        # Should not raise
        validate_resource_file_size(mock_file)

    def test_lesson_resource_has_validators(self):
        """LessonResource file field should have both validators configured."""
        from .models import LessonResource
        file_field = LessonResource._meta.get_field('file')
        validator_names = [v.__name__ for v in file_field.validators]
        self.assertIn('validate_resource_file_extension', validator_names)
        self.assertIn('validate_resource_file_size', validator_names)


# =============================================================================
# v3.41 — Lesson Guide PDF download
# =============================================================================
# A curated PDF guide ships per lesson. Lesson 1 is the only one shipped in
# v3.41; subsequent lessons drop in by adding an entry to _LESSON_GUIDE_CONTENT
# in apps/content/lesson_pdf.py. These tests pin: (a) the generator runs and
# emits valid-looking PDF bytes containing the lesson title; (b) the view
# requires login + paid status; (c) lessons without curated content 404
# rather than 500.

class LessonGuidePdfGeneratorTests(TestCase):
    """Unit tests for the lesson_pdf.render_lesson_guide_pdf generator."""

    def setUp(self):
        # Lesson 1 must exist with number=1 so the generator picks up the
        # curated content. Title etc. don't have to match production seed
        # data — the generator pulls its content from _LESSON_GUIDE_CONTENT.
        self.lesson = Lesson.objects.create(
            number=1,
            title='Introducción a los Asistentes de IA',
            subtitle='Aprende ChatGPT, Claude y Gemini',
            description='Desc',
            content='Body',
            lesson_type='foundation',
            status='published',
            estimated_duration=30,
        )

    def _extract_pdf_text(self, pdf_bytes):
        """Extract concatenated text from all pages via pypdf. Returns the
        full document text as a single string so substring assertions work
        regardless of which page a keyword landed on.

        ReportLab compresses text streams so raw-bytes substring search
        won't find words — we MUST decompress via a parser.
        """
        try:
            from pypdf import PdfReader
        except ImportError:
            self.skipTest('pypdf not installed; cannot decompress PDF text streams.')
        import io
        reader = PdfReader(io.BytesIO(pdf_bytes))
        return '\n'.join(page.extract_text() or '' for page in reader.pages)

    def test_generator_returns_pdf_bytes(self):
        """render_lesson_guide_pdf returns bytes that start with the PDF
        magic number (%PDF-) so PDF viewers can open the file, and the
        decompressed text contains the lesson title."""
        from .lesson_pdf import render_lesson_guide_pdf
        data = render_lesson_guide_pdf(self.lesson)
        self.assertIsInstance(data, bytes)
        self.assertTrue(data.startswith(b'%PDF-'),
                        'Generator must emit a real PDF, not HTML/text fallback.')
        text = self._extract_pdf_text(data)
        self.assertIn('Introducci', text)  # "Introducción"
        self.assertIn('Asistentes', text)

    def test_generator_embeds_three_assistants(self):
        """The PDF must name ChatGPT, Claude, and Gemini — these are the
        three assistants Lesson 1 introduces."""
        from .lesson_pdf import render_lesson_guide_pdf
        text = self._extract_pdf_text(render_lesson_guide_pdf(self.lesson))
        self.assertIn('ChatGPT', text)
        self.assertIn('Claude', text)
        self.assertIn('Gemini', text)

    def test_generator_embeds_three_steps_band(self):
        """The 'Tres pasos para construir con IA' recap from index.html
        must appear so the PDF reinforces the same builder message as the
        landing page."""
        from .lesson_pdf import render_lesson_guide_pdf
        text = self._extract_pdf_text(render_lesson_guide_pdf(self.lesson))
        self.assertIn('TRES PASOS', text.upper())

    def test_is_lesson_guide_available_only_for_curated_lessons(self):
        """v3.42: Lessons 1 + 2 are curated. Lesson 99 (placeholder for any
        future uncurated lesson) returns False so we never advertise a
        download that 404s.
        """
        from .lesson_pdf import is_lesson_guide_available
        lesson_2 = Lesson.objects.create(
            number=2,
            title='Configurar entorno',
            subtitle='Setup',
            description='Desc', content='Body',
            lesson_type='foundation', status='published',
            estimated_duration=20,
        )
        lesson_99 = Lesson.objects.create(
            number=99,
            title='Future lesson', subtitle='x',
            description='x', content='x',
            lesson_type='foundation', status='published',
            estimated_duration=10,
        )
        self.assertTrue(is_lesson_guide_available(self.lesson))
        self.assertTrue(is_lesson_guide_available(lesson_2))
        self.assertFalse(is_lesson_guide_available(lesson_99))
        self.assertFalse(is_lesson_guide_available(None))

    def test_generator_raises_keyerror_for_uncurated_lesson(self):
        """render_lesson_guide_pdf must NOT silently produce a blank PDF
        for a lesson without curated content — it must raise so the view
        can return 404. (The view pre-checks via is_lesson_guide_available,
        so this only fires if someone calls the generator directly.)"""
        from .lesson_pdf import render_lesson_guide_pdf
        lesson_99 = Lesson.objects.create(
            number=99,
            title='Future lesson', subtitle='x',
            description='x', content='x',
            lesson_type='foundation', status='published',
            estimated_duration=10,
        )
        with self.assertRaises(KeyError):
            render_lesson_guide_pdf(lesson_99)

    def test_lesson_2_generator_produces_python_install_content(self):
        """v3.42: Lesson 2's curated PDF must cover Python install, VS Code,
        the terminal, and the critical "Add Python to PATH" reminder."""
        from .lesson_pdf import render_lesson_guide_pdf
        lesson_2 = Lesson.objects.create(
            number=2,
            title='Configurar Entorno de Programación',
            subtitle='Subt', description='Desc', content='Body',
            lesson_type='foundation', status='published',
            estimated_duration=45,
        )
        data = render_lesson_guide_pdf(lesson_2)
        self.assertTrue(data.startswith(b'%PDF-'))
        text = self._extract_pdf_text(data)
        self.assertIn('Python', text)
        self.assertIn('Visual Studio Code', text)
        # The "Add Python to PATH" reminder is the single most important
        # step Lesson 2 teaches — must be in the PDF.
        self.assertIn('PATH', text)
        # Three-steps recap should appear here too (it's part of the shared
        # template structure, not lesson-specific copy).
        self.assertIn('TRES PASOS', text.upper())

    def test_lesson_3_generator_produces_prompt_engineering_content(self):
        """v3.43: Lesson 3 ships with content covering CEFC, the Input-Lógica-
        Output flow, and iteration with the IA. All three concepts must
        survive the PDF render."""
        from .lesson_pdf import render_lesson_guide_pdf
        lesson_3 = Lesson.objects.create(
            number=3,
            title='Tu Primer Script con IA',
            subtitle='Subt', description='Desc', content='Body',
            lesson_type='foundation', status='published',
            estimated_duration=45,
        )
        data = render_lesson_guide_pdf(lesson_3)
        self.assertTrue(data.startswith(b'%PDF-'))
        text = self._extract_pdf_text(data)
        self.assertIn('CEFC', text)
        self.assertIn('Contexto', text)
        self.assertIn('Especifica', text)
        self.assertIn('Formato', text)
        self.assertIn('Cierre', text)
        # The Quick Reference / Resumen visual card is part of v3.43
        # rendering. Its eyebrow appears in every lesson that ships a
        # quick_reference list (all v3.43 lessons do).
        self.assertIn('RESUMEN VISUAL', text.upper())

    def test_no_em_dashes_in_any_curated_lesson_content(self):
        """v3.43 brand convention: the em dash character (U+2014) is forbidden
        anywhere in the curated PDF content because Spanish uses it less than
        English and readers find it confusing. This test pins the rule across
        every lesson currently shipped + every lesson added in the future, so
        a future content edit that reintroduces an em dash fails fast in CI.
        """
        from .lesson_pdf import _LESSON_GUIDE_CONTENT
        for n, content in _LESSON_GUIDE_CONTENT.items():
            with self.subTest(lesson=n):
                # Stringify the entire dict to check every string value.
                blob = repr(content)
                self.assertNotIn(
                    '—', blob,
                    f"Lesson {n} curated content contains a U+2014 em dash. "
                    f"Replace with a colon, comma, period, or parenthetical "
                    f"per the v3.43 brand convention.",
                )

    def test_lessons_4_through_8_each_render_a_valid_pdf(self):
        """v3.44: Lessons 4-8 ship curated PDFs covering the rest of the
        Fundamentos + Práctica track (Entendiendo el Código, Depuración con
        IA, Excel, Reportes, Dashboards). Each one must render to valid PDF
        bytes and decompress to substantive text.

        v3.45: same shape extended to Lessons 9-13 in
        test_lessons_9_through_13_each_render_a_valid_pdf below.

        Uses a small set of *key* topic keywords per lesson rather than full
        body strings: this keeps the assertion meaningful (the curated
        content actually covers the topic) without coupling to specific
        wording that may be reworded later.
        """
        from .lesson_pdf import render_lesson_guide_pdf, _LESSON_GUIDE_CONTENT
        cases = {
            4: ['Variables', 'Comentarios', 'if', 'list', 'dict'],
            5: ['SyntaxError', 'NameError', 'TypeError', 'traceback', 'debugging'.upper()],
            6: ['pandas', 'read_excel', 'dropna', 'groupby', 'to_excel'],
            7: ['matplotlib', 'subplots', 'savefig', 'Barras', 'Pastel'],
            8: ['Streamlit', 'Plotly', 'metric', 'sidebar', 'dashboard'.upper()],
        }
        for number, keywords in cases.items():
            with self.subTest(lesson=number):
                # The lesson must be registered as curated and renderable.
                self.assertIn(number, _LESSON_GUIDE_CONTENT,
                              f'Lesson {number} missing from _LESSON_GUIDE_CONTENT')
                # Build a stub lesson with the same number; the renderer uses
                # number to look up the curated dict, not the model fields.
                Lesson.objects.filter(number=number).delete()
                stub = Lesson.objects.create(
                    number=number,
                    title=f'L{number}',
                    subtitle='Subt',
                    description='Desc',
                    content='Body',
                    lesson_type='foundation',
                    status='published',
                    estimated_duration=30,
                )
                data = render_lesson_guide_pdf(stub)
                self.assertTrue(data.startswith(b'%PDF-'))
                text_upper = self._extract_pdf_text(data).upper()
                for kw in keywords:
                    self.assertIn(
                        kw.upper(), text_upper,
                        f'Lesson {number} PDF missing keyword "{kw}"',
                    )
                stub.delete()

    def test_lessons_9_through_13_each_render_a_valid_pdf(self):
        """v3.45: Lessons 9-13 ship curated PDFs completing the certificate
        course (web scraping + final project) plus the bonus security lesson
        and the first two HTML-project lessons (recetario + invitaciones).

        Same pattern as test_lessons_4_through_8: each lesson is asserted
        to have curated content AND substantive topic coverage. The keyword
        sets are deliberately narrow (5 high-signal terms) so the test
        catches "lesson missing from dict" or "lesson written about the
        wrong topic" without being brittle to wording changes.
        """
        from .lesson_pdf import render_lesson_guide_pdf, _LESSON_GUIDE_CONTENT
        cases = {
            9: ['BeautifulSoup', 'requests', 'find_all', 'robots.txt', 'User-Agent'],
            10: ['cargar', 'limpiar', 'graficar', 'subplots', 'ReporteCorporativo'],
            11: ['Prohibidos', 'Sensibles', 'API', 'ficticio', 'Faker'],
            12: ['HTML', 'recetario', 'CSS', 'navegador', 'imprimir'],
            13: ['invitación', 'RSVP', 'WhatsApp', 'CSS', 'mobile'],
        }
        for number, keywords in cases.items():
            with self.subTest(lesson=number):
                self.assertIn(number, _LESSON_GUIDE_CONTENT,
                              f'Lesson {number} missing from _LESSON_GUIDE_CONTENT')
                Lesson.objects.filter(number=number).delete()
                stub = Lesson.objects.create(
                    number=number,
                    title=f'L{number}',
                    subtitle='Subt',
                    description='Desc',
                    content='Body',
                    lesson_type='foundation',
                    status='published',
                    estimated_duration=30,
                )
                data = render_lesson_guide_pdf(stub)
                self.assertTrue(data.startswith(b'%PDF-'))
                text_upper = self._extract_pdf_text(data).upper()
                for kw in keywords:
                    self.assertIn(
                        kw.upper(), text_upper,
                        f'Lesson {number} PDF missing keyword "{kw}"',
                    )
                stub.delete()

    def test_lessons_14_through_18_each_render_a_valid_pdf(self):
        """v3.46: Lessons 14-18 ship curated PDFs covering the rest of the
        HTML-projects track (portafolio, catálogo) and the first prompt-only
        Herramientas Reales (lista del súper, resumen de juntas, invitación
        digital).

        Same `subTest` pattern as v3.44 and v3.45: 5 high-signal topic
        keywords per lesson to verify substantive coverage without coupling
        to specific wording.
        """
        from .lesson_pdf import render_lesson_guide_pdf, _LESSON_GUIDE_CONTENT
        cases = {
            14: ['portafolio', 'hero', 'LinkedIn', 'GitHub Pages', 'Netlify'],
            15: ['catálogo', 'WhatsApp', 'wa.me', 'tarjeta'.upper(), 'mensaje'],
            16: ['menú', 'pasillo', 'súper'.upper(), 'WhatsApp', 'ingredientes'],
            17: ['junta', 'transcripción', 'decisiones', 'responsable', 'correo'],
            18: ['invitación', 'RSVP', 'Netlify', 'WhatsApp', 'brief'],
        }
        for number, keywords in cases.items():
            with self.subTest(lesson=number):
                self.assertIn(number, _LESSON_GUIDE_CONTENT,
                              f'Lesson {number} missing from _LESSON_GUIDE_CONTENT')
                Lesson.objects.filter(number=number).delete()
                stub = Lesson.objects.create(
                    number=number,
                    title=f'L{number}',
                    subtitle='Subt',
                    description='Desc',
                    content='Body',
                    lesson_type='foundation',
                    status='published',
                    estimated_duration=30,
                )
                data = render_lesson_guide_pdf(stub)
                self.assertTrue(data.startswith(b'%PDF-'))
                text_upper = self._extract_pdf_text(data).upper()
                for kw in keywords:
                    self.assertIn(
                        kw.upper(), text_upper,
                        f'Lesson {number} PDF missing keyword "{kw}"',
                    )
                stub.delete()

    def test_lessons_19_through_21_each_render_a_valid_pdf(self):
        """v3.47: Lessons 19-21 complete the curated lesson library (21/21,
        100%). Lesson 19 is the WhatsApp catálogo workflow with spreadsheet,
        Lesson 20 is the email-rewriting prompt workflow, Lesson 21 is the
        Git + GitHub Trabajo Profesional cap-stone.
        """
        from .lesson_pdf import render_lesson_guide_pdf, _LESSON_GUIDE_CONTENT
        cases = {
            19: ['catálogo', 'WhatsApp', 'Netlify Drop', 'fotos', 'wa.me'],
            20: ['borrador', 'tono', 'profesional', 'voz alta', 'firme'],
            21: ['Git', 'GitHub', 'commit', 'gitignore', 'branch'],
        }
        for number, keywords in cases.items():
            with self.subTest(lesson=number):
                self.assertIn(number, _LESSON_GUIDE_CONTENT,
                              f'Lesson {number} missing from _LESSON_GUIDE_CONTENT')
                Lesson.objects.filter(number=number).delete()
                stub = Lesson.objects.create(
                    number=number,
                    title=f'L{number}',
                    subtitle='Subt',
                    description='Desc',
                    content='Body',
                    lesson_type='foundation',
                    status='published',
                    estimated_duration=30,
                )
                data = render_lesson_guide_pdf(stub)
                self.assertTrue(data.startswith(b'%PDF-'))
                text_upper = self._extract_pdf_text(data).upper()
                for kw in keywords:
                    self.assertIn(
                        kw.upper(), text_upper,
                        f'Lesson {number} PDF missing keyword "{kw}"',
                    )
                stub.delete()

    def test_curated_lesson_library_covers_all_21_lessons(self):
        """v3.47: the lesson library is now complete. This test pins the
        invariant: _LESSON_GUIDE_CONTENT must contain entries for every
        lesson 1-21 of the YoCode curriculum. A future edit that
        accidentally drops a lesson would fail this assertion immediately.

        Note: not all 21 published Lesson rows in the database must be
        curated (some might be admin drafts or experiments), but the
        complete 1-21 series of CURATED entries must be present.
        """
        from .lesson_pdf import _LESSON_GUIDE_CONTENT
        expected = set(range(1, 22))  # 1 through 21 inclusive
        actual = set(_LESSON_GUIDE_CONTENT.keys())
        self.assertEqual(
            actual, expected,
            f'Curated lesson library missing entries for: {expected - actual} '
            f'(extra entries: {actual - expected}).',
        )

    def test_section_header_chips_appear_in_rendered_pdf(self):
        """v3.43: every section renders with a numbered brand chip on its
        left. We verify by checking the decompressed text contains every
        section number 1-4 (Lessons 1-3 all have 4 sections).

        Reuses self.lesson (lesson_1) created in setUp instead of creating
        another, so the test plays nicely with the UNIQUE(number) constraint.
        """
        from .lesson_pdf import render_lesson_guide_pdf
        text = self._extract_pdf_text(render_lesson_guide_pdf(self.lesson))
        # The section number chips render numerals 1-4 in addition to any
        # other numerals in the body — substring presence is the assertion
        # we can make from extracted text. The visual chip itself is a
        # vector circle drawing, not extractable text, so we rely on the
        # numeric labels inside the chips.
        for n in ['1', '2', '3', '4']:
            self.assertIn(n, text, f'Section number {n} not found in PDF text')


class LessonGuideDownloadViewTests(TestCase):
    """Integration tests for the LessonGuideDownloadView."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='guide@example.com',
            email='guide@example.com',
            password='testpass123',
            first_name='Guía',
        )
        UserProfile.objects.filter(user=self.user).update(has_paid=True)

        self.lesson_1 = Lesson.objects.create(
            number=1,
            title='Introducción a los Asistentes de IA',
            subtitle='Subt',
            description='Desc', content='Body',
            lesson_type='foundation', status='published',
            estimated_duration=30,
        )
        self.lesson_2 = Lesson.objects.create(
            number=2,
            title='Configurar entorno',
            subtitle='Subt',
            description='Desc', content='Body',
            lesson_type='foundation', status='published',
            estimated_duration=20,
        )

    def test_download_requires_login(self):
        """Anonymous users are redirected to login."""
        url = reverse('content:lesson_guide_download', kwargs={'slug': self.lesson_1.slug})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
        self.assertIn('iniciar-sesion', response.url)

    def test_download_requires_paid_status(self):
        """Unpaid users are redirected (cannot exfiltrate guide content)."""
        UserProfile.objects.filter(user=self.user).update(has_paid=False)
        self.client.login(username='guide@example.com', password='testpass123')
        url = reverse('content:lesson_guide_download', kwargs={'slug': self.lesson_1.slug})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)

    def test_download_blocks_free_trial_user(self):
        """v3.42: a user on the 7-day free trial (is_free_trial=True,
        has_paid=False) can experience lessons in-app but MUST NOT be able
        to download the PDF guides. The trial is for exploring; permanent
        downloadable artefacts are reserved for users who paid.
        """
        from django.utils import timezone
        from datetime import timedelta
        UserProfile.objects.filter(user=self.user).update(
            has_paid=False,
            is_free_trial=True,
            free_trial_started_at=timezone.now(),
            free_trial_ends_at=timezone.now() + timedelta(days=5),
        )
        self.client.login(username='guide@example.com', password='testpass123')
        url = reverse('content:lesson_guide_download', kwargs={'slug': self.lesson_1.slug})
        response = self.client.get(url)
        # Redirect (302) to checkout — they're an authenticated user without
        # has_paid=True, so the stricter PaidOnlyUserRequiredMixin redirects.
        self.assertEqual(response.status_code, 302)
        self.assertIn('checkout', response.url)

    def test_download_returns_pdf_for_paid_user_on_lesson_1(self):
        """v3.42: paid user gets the PDF with Content-Disposition: inline
        (NOT attachment) so the browser opens it in a new tab. The
        target=_blank link on the calling page provides the new tab."""
        self.client.login(username='guide@example.com', password='testpass123')
        url = reverse('content:lesson_guide_download', kwargs={'slug': self.lesson_1.slug})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/pdf')
        # v3.42: inline (open in tab) instead of attachment (force download).
        self.assertIn('inline', response['Content-Disposition'])
        self.assertNotIn('attachment', response['Content-Disposition'])
        # Filename mirrors zero-padded lesson number for clean alphabetical
        # sorting in the user's Downloads folder when they save from the
        # inline viewer.
        self.assertIn('Leccion_01', response['Content-Disposition'])
        self.assertTrue(response.content.startswith(b'%PDF-'))
        # Cache-Control prevents shared proxies from caching paid content.
        self.assertIn('private', response['Cache-Control'])

    def test_download_returns_pdf_for_paid_user_on_lesson_2(self):
        """v3.42: Lesson 2 now ships a curated PDF too. Paid user gets 200."""
        # Sequential lock-bypass: lesson 2 PDF can be downloaded even before
        # the lesson page itself is unlocked, because the view checks paid
        # status, not lesson-progress chain. (The card on the detail page
        # is still hidden until the user reaches Lesson 2.)
        self.client.login(username='guide@example.com', password='testpass123')
        url = reverse('content:lesson_guide_download', kwargs={'slug': self.lesson_2.slug})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/pdf')
        self.assertIn('Leccion_02', response['Content-Disposition'])
        self.assertIn('inline', response['Content-Disposition'])

    def test_download_404s_for_uncurated_lesson(self):
        """A lesson with no curated PDF → 404 (not 500, not blank PDF).
        Lesson 99 stands in for any future lesson without a guide entry."""
        Lesson.objects.create(
            number=99, title='Future', subtitle='x',
            description='x', content='x',
            lesson_type='foundation', status='published',
            estimated_duration=10, slug='leccion-99-future',
        )
        self.client.login(username='guide@example.com', password='testpass123')
        url = reverse('content:lesson_guide_download', kwargs={'slug': 'leccion-99-future'})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

    def test_lesson_1_detail_page_shows_download_card(self):
        """The lesson detail view exposes `lesson_guide_available` so the
        template can render the brand download card. Lesson 1 → True for a
        paid user; the card also includes the new position subtitle and
        contains no em dashes per v3.42 brand convention."""
        self.client.login(username='guide@example.com', password='testpass123')
        response = self.client.get(self.lesson_1.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['lesson_guide_available'])
        # Brand download card markers (pill + heading + button label)
        self.assertContains(response, 'Material descargable')
        self.assertContains(response, 'Descargar guía')
        # v3.42: target="_blank" so the PDF opens in a new tab.
        self.assertContains(response, 'target="_blank"')
        # v3.51: the "Lección N de 15" counter was REMOVED from the banner.
        # The lesson number is already in the lesson header above; the
        # counter inside the banner was clutter. Assert it's gone so a
        # future edit that brings it back fails CI.
        self.assertNotContains(response, 'Lección 1 de 15')
        # v3.42: em dashes are forbidden in the new card copy.
        # Pull just the download-card region from the response by isolating
        # the anchor with `lesson_guide_download` in its href.
        body = response.content.decode('utf-8')
        card_start = body.find('lesson_guide_download')
        # Search ~3KB of markup after the anchor — large enough to capture
        # the whole card, small enough to skip unrelated em dashes elsewhere
        # on the page (e.g., the AI reminder popup or other lessons).
        if card_start >= 0:
            card_section = body[card_start:card_start + 3000]
            self.assertNotIn('—', card_section,
                             'The download card copy must not contain em dashes.')

    def test_lesson_2_detail_page_shows_download_card(self):
        """v3.42: Lesson 2 now has a curated guide, so its detail page MUST
        render the same download card. Sequential locking requires Lesson 1
        to be complete first to reach the Lesson 2 page.

        v3.51: the "Lección N de 15" counter inside the banner was removed,
        so we no longer assert that string is present. The banner identity
        is now the "Material descargable" pill + "Descargar guía" button.
        """
        LessonProgress.objects.create(
            user=self.user, lesson=self.lesson_1, is_completed=True,
        )
        self.client.login(username='guide@example.com', password='testpass123')
        response = self.client.get(self.lesson_2.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['lesson_guide_available'])
        self.assertContains(response, 'Material descargable')
        self.assertContains(response, 'Descargar guía')
        self.assertNotContains(response, 'Lección 2 de 15')

    def test_lesson_detail_hides_card_for_free_trial_user(self):
        """v3.42: a 7-day trial user can read Lesson 1 in-app (their trial
        gates the lesson via `can_access_content`) but the download card
        is NEVER shown to them — they shouldn't even see the affordance
        because they cannot use it."""
        from django.utils import timezone
        from datetime import timedelta
        UserProfile.objects.filter(user=self.user).update(
            has_paid=False,
            is_free_trial=True,
            free_trial_started_at=timezone.now(),
            free_trial_ends_at=timezone.now() + timedelta(days=5),
        )
        self.client.login(username='guide@example.com', password='testpass123')
        response = self.client.get(self.lesson_1.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context['lesson_guide_available'])
        self.assertNotContains(response, 'Material descargable')


# --- Gemini lesson generator (v3.81) ---

from unittest.mock import patch as _patch  # noqa: E402
from django.test import override_settings as _override_settings  # noqa: E402


def _fake_lesson_gemini():
    data = {
        'title': 'Catálogo para WhatsApp con IA',
        'subtitle': 'Crea tu catálogo en una tarde.',
        'description': 'Aprende a armar un catálogo de productos para WhatsApp con IA.',
        'ai_context': 'La lección enseña a crear un catálogo para WhatsApp con IA, paso a paso.',
        'teaser': 'Hoy armas tu catálogo y lo mandas por WhatsApp.',
        'time_minutes': 35,
        'outcomes': ['Un catálogo listo para compartir', 'Un prompt reutilizable'],
        'steps': [
            {'heading': 'Abre la IA y describe tus productos', 'body': 'Dale la lista.',
             'prompt': 'Hazme un catálogo con estos productos: ...'},
            {'heading': 'Copia y ajusta el resultado', 'body': 'Pégalo y revísalo.',
             'tip': 'Sube fotos comprimidas con Squoosh.'},
            {'heading': 'Comparte por WhatsApp', 'body': 'Manda el enlace a tus clientes.'},
        ],
        'warning': 'No compartas datos bancarios con la IA.',
        'takeaway': 'Aprendiste a darle a la IA contexto, datos y formato de salida.',
    }
    return data, '{}', 'gemini-2.0-flash'


class LessonAIServiceTests(TestCase):
    def test_generate_with_mocked_gemini(self):
        from apps.content.lesson_ai_service import generate_lesson_draft
        with _patch('apps.content.lesson_ai_service._query_gemini', return_value=_fake_lesson_gemini()):
            draft = generate_lesson_draft({'topic': 'catálogo WhatsApp', 'track': 'herramientas_negocios'})
        self.assertFalse(draft['used_fallback'])
        self.assertEqual(draft['lesson_type'], 'practical')
        self.assertIn('prose prose-slate max-w-none', draft['content'])
        self.assertIn('Lo que aprendiste hoy', draft['content'])
        self.assertIn('Tiempo estimado: 35 minutos', draft['content'])
        # Track gradient applied (pequeños negocios = emerald).
        self.assertIn('from-emerald-600', draft['content'])

    @_override_settings(GEMINI_API_KEY='')
    def test_fallback_when_no_api_key(self):
        from apps.content.lesson_ai_service import generate_lesson_draft
        draft = generate_lesson_draft({'topic': 'automatizar Excel', 'track': 'herramientas_oficina'})
        self.assertEqual(draft['gemini_model'], 'fallback')
        self.assertTrue(draft['used_fallback'])
        self.assertIn('prose prose-slate', draft['content'])
        self.assertIn('Lo que aprendiste hoy', draft['content'])

    def test_generated_html_is_design_compliant(self):
        from apps.content.lesson_ai_service import generate_lesson_draft
        with _patch('apps.content.lesson_ai_service._query_gemini', return_value=_fake_lesson_gemini()):
            draft = generate_lesson_draft({'topic': 'x', 'track': 'herramientas_vida'})
        content = draft['content']
        # No stroke-width=2 (design rule §7.1), no em dashes.
        self.assertNotIn('stroke-width="2"', content)
        self.assertNotIn('—', content)
        # icon-glass on saturated containers + hero/takeaway present.
        self.assertIn('icon-glass', content)

    def test_em_dash_sanitized_in_generated_content(self):
        from apps.content.lesson_ai_service import generate_lesson_draft
        data, raw, model = _fake_lesson_gemini()
        data['title'] = 'Catálogo — con raya'
        data['takeaway'] = 'Aprendiste — algo'
        with _patch('apps.content.lesson_ai_service._query_gemini', return_value=(data, raw, model)):
            draft = generate_lesson_draft({'topic': 'x', 'track': 'herramientas_vida'})
        self.assertNotIn('—', draft['content'])
        self.assertNotIn('—', draft['title'])


class LessonGenerateViewTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(
            username='admin_lesson', email='adminl@yocode.mx', password='pass12345',
        )
        self.regular = User.objects.create_user(
            username='regular_lesson', email='userl@example.com', password='pass12345',
        )

    def test_requires_admin(self):
        resp = self.client.post(reverse('administration:lesson_generate_ai'),
                                data='{}', content_type='application/json')
        self.assertIn(resp.status_code, (302, 403))
        self.client.force_login(self.regular)
        resp = self.client.post(reverse('administration:lesson_generate_ai'),
                                data='{}', content_type='application/json')
        self.assertIn(resp.status_code, (302, 403))

    def test_topic_required(self):
        self.client.force_login(self.admin)
        resp = self.client.post(reverse('administration:lesson_generate_ai'),
                                data='{"topic": "  "}', content_type='application/json')
        self.assertEqual(resp.status_code, 400)

    @_override_settings(GEMINI_API_KEY='')
    def test_admin_generates_draft_fallback(self):
        self.client.force_login(self.admin)
        resp = self.client.post(
            reverse('administration:lesson_generate_ai'),
            data='{"topic": "crear una pagina web", "track": "herramientas_vida"}',
            content_type='application/json',
        )
        self.assertEqual(resp.status_code, 200)
        payload = resp.json()
        self.assertTrue(payload['success'])
        self.assertIn('prose prose-slate', payload['draft']['content'])
