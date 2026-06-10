"""
Tests for YoCode administration panel.
Covers: dashboard and analytics revenue consistency.
"""
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone

from apps.payments.models import Payment


class AdminRevenueConsistencyTests(TestCase):
    """
    Verify that the 'Ingresos Totales' figure on the dashboard
    matches the 'Ingresos Totales' figure on the analytics page.
    """

    def setUp(self):
        # Create admin user
        self.admin = User.objects.create_superuser(
            username='admin',
            email='admin@yocode.mx',
            password='adminpass123',
        )
        self.client = Client()
        self.client.login(username='admin', password='adminpass123')

        # Create test payments
        self.payer = User.objects.create_user(
            username='payer',
            email='payer@example.com',
            password='testpass123',
        )

    def test_revenue_matches_with_completed_at(self):
        """Revenue matches when payments have completed_at set."""
        Payment.objects.create(
            user=self.payer,
            amount=Decimal('1999.00'),
            currency='MXN',
            status='completed',
            completed_at=timezone.now(),
            stripe_payment_intent_id='pi_test_1',
        )
        Payment.objects.create(
            user=self.payer,
            amount=Decimal('1999.00'),
            currency='MXN',
            status='completed',
            completed_at=timezone.now(),
            stripe_payment_intent_id='pi_test_2',
        )

        dashboard_resp = self.client.get(reverse('administration:dashboard'))
        analytics_resp = self.client.get(reverse('administration:analytics'))

        self.assertEqual(dashboard_resp.status_code, 200)
        self.assertEqual(analytics_resp.status_code, 200)

        dashboard_revenue = float(dashboard_resp.context['total_revenue'])
        analytics_revenue = float(analytics_resp.context['total_revenue_all'])

        self.assertEqual(dashboard_revenue, analytics_revenue)
        self.assertEqual(dashboard_revenue, 3998.00)

    def test_revenue_matches_with_null_completed_at(self):
        """Revenue matches even when completed_at is NULL (fallback to created_at)."""
        # Payment with completed_at = NULL but status = completed
        Payment.objects.create(
            user=self.payer,
            amount=Decimal('1999.00'),
            currency='MXN',
            status='completed',
            completed_at=None,
            stripe_payment_intent_id='pi_test_null',
        )

        dashboard_resp = self.client.get(reverse('administration:dashboard'))
        analytics_resp = self.client.get(reverse('administration:analytics'))

        dashboard_revenue = float(dashboard_resp.context['total_revenue'])
        analytics_revenue = float(analytics_resp.context['total_revenue_all'])

        self.assertEqual(dashboard_revenue, analytics_revenue)
        self.assertEqual(dashboard_revenue, 1999.00)

    def test_revenue_matches_no_payments(self):
        """Both pages show 0 when there are no completed payments."""
        dashboard_resp = self.client.get(reverse('administration:dashboard'))
        analytics_resp = self.client.get(reverse('administration:analytics'))

        dashboard_revenue = float(dashboard_resp.context['total_revenue'])
        analytics_revenue = float(analytics_resp.context['total_revenue_all'])

        self.assertEqual(dashboard_revenue, 0)
        self.assertEqual(analytics_revenue, 0)

    def test_payment_count_matches(self):
        """Total payment count matches between dashboard and analytics."""
        for i in range(3):
            Payment.objects.create(
                user=self.payer,
                amount=Decimal('1999.00'),
                currency='MXN',
                status='completed',
                completed_at=timezone.now(),
                stripe_payment_intent_id=f'pi_count_{i}',
            )

        analytics_resp = self.client.get(reverse('administration:analytics'))
        total_payments = analytics_resp.context['total_payments_all']

        self.assertEqual(total_payments, 3)

    def test_pending_payments_excluded(self):
        """Only completed payments are counted in revenue."""
        Payment.objects.create(
            user=self.payer,
            amount=Decimal('1999.00'),
            currency='MXN',
            status='completed',
            completed_at=timezone.now(),
            stripe_payment_intent_id='pi_completed',
        )
        Payment.objects.create(
            user=self.payer,
            amount=Decimal('1999.00'),
            currency='MXN',
            status='pending',
            stripe_payment_intent_id='pi_pending',
        )

        dashboard_resp = self.client.get(reverse('administration:dashboard'))
        analytics_resp = self.client.get(reverse('administration:analytics'))

        dashboard_revenue = float(dashboard_resp.context['total_revenue'])
        analytics_revenue = float(analytics_resp.context['total_revenue_all'])

        self.assertEqual(dashboard_revenue, 1999.00)
        self.assertEqual(analytics_revenue, 1999.00)


class AdminCommunicationTests(TestCase):
    """v3.13 contract: the admin Communication panel renders, exposes the right
    audience counts, validates template keys, and refuses access to non-admins."""

    def setUp(self):
        self.admin = User.objects.create_superuser(
            username='admin@test.com', email='admin@test.com', password='adminpass',
        )
        self.regular = User.objects.create_user(
            username='user@test.com', email='user@test.com', password='userpass',
        )
        self.client = Client()

    def test_communication_page_loads_for_admin(self):
        self.client.login(username='admin@test.com', password='adminpass')
        r = self.client.get(reverse('administration:communication'))
        self.assertEqual(r.status_code, 200)
        self.assertTemplateUsed(r, 'administration/communication.html')
        # v3.29: page now has exactly two templates — lesson_published
        # (Section 1) and admin_broadcast (Section 2). The previous
        # new_lessons / free_pass_expiring / free_trial_expired entries
        # were removed because trial expiry is now fully automated and
        # there's no need for a free-pass UI.
        self.assertIn('templates', r.context)
        keys = {t['key'] for t in r.context['templates']}
        self.assertSetEqual(keys, {'lesson_published', 'admin_broadcast'})
        # Audience counts buckets — kept all six cohorts so the audience
        # picker works for any combination, even though the UI only
        # surfaces 5 cards now.
        self.assertIn('audience_counts', r.context)
        for key in ('all', 'paid', 'unpaid', 'free_pass',
                    'free_trial_active', 'free_trial_expired'):
            self.assertIn(key, r.context['audience_counts'])

    def test_communication_page_forbidden_for_regular_user(self):
        self.client.login(username='user@test.com', password='userpass')
        r = self.client.get(reverse('administration:communication'))
        self.assertNotEqual(r.status_code, 200,
                            'Regular users must not be able to load the comms page.')

    def test_communication_send_invalid_template_redirects_with_error(self):
        self.client.login(username='admin@test.com', password='adminpass')
        r = self.client.post(
            reverse('administration:communication_send'),
            {'template_key': 'definitely-not-a-real-template', 'audience': 'all'},
            follow=True,
        )
        self.assertEqual(r.status_code, 200)
        # Should be redirected back to the comms page; one of the message strings
        # should mention that the template is invalid.
        msgs = [m.message for m in r.context['messages']]
        self.assertTrue(any('Plantilla no válida' in m for m in msgs),
                        f'Expected an "invalid template" error message, got: {msgs}')

    def test_communication_send_missing_required_field_redirects_with_error(self):
        """admin_broadcast template requires `subject` + `body_html`."""
        self.client.login(username='admin@test.com', password='adminpass')
        r = self.client.post(
            reverse('administration:communication_send'),
            {'template_key': 'admin_broadcast', 'audience': 'all'},  # subject + body missing
            follow=True,
        )
        self.assertEqual(r.status_code, 200)
        msgs = [m.message for m in r.context['messages']]
        self.assertTrue(any('obligatorio' in m for m in msgs),
                        f'Expected a required-field error, got: {msgs}')


class AdminLessonPublishedAnnouncementTests(TestCase):
    """v3.15 contract: the one-click 'lesson published' announcement flow.

    The admin only picks a published lesson; the email subject/title/body are
    auto-built from the Lesson model. Audience is locked to ALL active users
    (admins included) so the admin gets a copy as confirmation.
    """

    def setUp(self):
        from apps.content.models import Lesson
        self.Lesson = Lesson

        self.admin = User.objects.create_superuser(
            username='admin@test.com', email='admin@test.com', password='adminpass',
        )
        self.regular = User.objects.create_user(
            username='user@test.com', email='user@test.com', password='userpass',
        )
        self.published_lesson = Lesson.objects.create(
            number=99, title='Lección de prueba publicada',
            subtitle='Subtítulo descriptivo de prueba',
            description='Body de prueba ' * 5,
            content='<p>contenido</p>',
            ai_context='ctx',
            lesson_type='foundation',
            status='published',
            estimated_duration=20,
            order=99,
            published_at=timezone.now(),
        )
        self.draft_lesson = Lesson.objects.create(
            number=98, title='Lección en borrador',
            subtitle='No debe aparecer',
            description='Body draft',
            content='<p>x</p>',
            ai_context='ctx',
            lesson_type='foundation',
            status='draft',
            estimated_duration=20,
            order=98,
        )
        self.client = Client()

    def test_lesson_published_template_in_registry(self):
        """The lesson-picker template must be exposed to the page context.

        v3.30: the picker now lists DRAFT (Borrador) lessons, not already-
        published ones. Selecting a draft + sending the form publishes the
        lesson AND dispatches the announcement in one action.
        """
        self.client.login(username='admin@test.com', password='adminpass')
        r = self.client.get(reverse('administration:communication'))
        self.assertEqual(r.status_code, 200)
        keys = {t['key'] for t in r.context['templates']}
        self.assertIn('lesson_published', keys,
                      'lesson_published template must be registered.')
        # And the lesson picker source data must be exposed too.
        self.assertIn('published_lessons', r.context)
        ids = {l.id for l in r.context['published_lessons']}
        self.assertIn(self.draft_lesson.id, ids,
                      'Draft (Borrador) lessons MUST appear in the picker.')
        self.assertNotIn(self.published_lesson.id, ids,
                         'Already-published lessons must NOT appear in the picker.')

    def test_lesson_published_send_publishes_draft_and_dispatches_email(self):
        """v3.30: picking a Borrador lesson publishes it AND notifies every
        active user (admin included) in a single action."""
        from django.core import mail
        from apps.content.models import Lesson
        self.client.login(username='admin@test.com', password='adminpass')
        r = self.client.post(
            reverse('administration:communication_send'),
            {
                'template_key': 'lesson_published',
                'lesson_id': str(self.draft_lesson.id),
                # audience field is intentionally omitted; the template locks it to 'all'
            },
            follow=True,
        )
        self.assertEqual(r.status_code, 200)
        # The draft lesson must be flipped to published.
        refreshed = Lesson.objects.get(id=self.draft_lesson.id)
        self.assertEqual(
            refreshed.status, 'published',
            'Submitting the announcement must publish the draft lesson.',
        )
        self.assertIsNotNone(refreshed.published_at,
                             'Published lesson must have a published_at timestamp.')
        # Both the admin and the regular user should be in `to`
        recipients = {addr for m in mail.outbox for addr in m.to}
        self.assertIn('admin@test.com', recipients,
                      'Admin must receive a copy of the announcement.')
        self.assertIn('user@test.com', recipients,
                      'Regular users must receive the announcement.')
        # The subject must reflect the lesson metadata
        subjects = [m.subject for m in mail.outbox]
        self.assertTrue(
            any(self.draft_lesson.title in s and 'Lección 98' in s for s in subjects),
            f'Expected an auto-built subject mentioning the lesson, got: {subjects}',
        )

    def test_lesson_published_send_with_already_published_lesson_id_errors(self):
        """v3.30: lessons already in `published` status are NOT valid picks —
        the picker is for Borrador only."""
        self.client.login(username='admin@test.com', password='adminpass')
        r = self.client.post(
            reverse('administration:communication_send'),
            {
                'template_key': 'lesson_published',
                'lesson_id': str(self.published_lesson.id),
            },
            follow=True,
        )
        self.assertEqual(r.status_code, 200)
        msgs = [m.message for m in r.context['messages']]
        self.assertTrue(
            any('borrador' in m.lower() or 'no existe' in m.lower() for m in msgs),
            f'Expected an error pointing back to draft lessons, got: {msgs}',
        )

    def test_lesson_published_send_with_invalid_lesson_id_errors(self):
        """Garbage lesson_id values must be rejected without sending anything."""
        from django.core import mail
        self.client.login(username='admin@test.com', password='adminpass')
        r = self.client.post(
            reverse('administration:communication_send'),
            {'template_key': 'lesson_published', 'lesson_id': 'definitely-not-an-int'},
            follow=True,
        )
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(mail.outbox), 0, 'No email should have been sent.')

    def test_lesson_published_send_writes_audit_log_with_lesson_id(self):
        """Audit log row must record which lesson was announced."""
        from apps.administration.models import AdminAuditLog
        self.client.login(username='admin@test.com', password='adminpass')
        self.client.post(
            reverse('administration:communication_send'),
            {
                'template_key': 'lesson_published',
                'lesson_id': str(self.draft_lesson.id),
            },
        )
        log = AdminAuditLog.objects.filter(
            admin_user=self.admin, action='sent_broadcast',
        ).order_by('-timestamp').first()
        self.assertIsNotNone(log, 'Expected an AdminAuditLog row for the broadcast.')
        self.assertIn(f'lesson_id={self.draft_lesson.id}', log.details)
        self.assertIn('lesson_number=98', log.details)

    def test_lesson_picker_drops_lesson_after_publish_on_announce(self):
        """v3.30: after the announce action runs (which publishes the lesson),
        the lesson must disappear from the Borrador picker the next time the
        page is loaded — because it's no longer a draft."""
        self.client.login(username='admin@test.com', password='adminpass')

        # Before announcing: the draft lesson IS in the picker
        r = self.client.get(reverse('administration:communication'))
        ids = {l.id for l in r.context['published_lessons']}
        self.assertIn(self.draft_lesson.id, ids)

        # Announce it (this also publishes it)
        self.client.post(
            reverse('administration:communication_send'),
            {
                'template_key': 'lesson_published',
                'lesson_id': str(self.draft_lesson.id),
            },
        )

        # After announcing: the lesson must be filtered OUT (it's now published)
        r = self.client.get(reverse('administration:communication'))
        ids_after = {l.id for l in r.context['published_lessons']}
        self.assertNotIn(
            self.draft_lesson.id, ids_after,
            'A just-announced lesson must NOT reappear in the Borrador picker.',
        )


class SeedLessonsPublishedTests(TestCase):
    """Equinox Finance smoke-test contract: seed_lessons publishes its lesson(s)
    immediately so the dashboard and AI assistant can see them. The full
    3-course / 15-lesson sequential-navigation contract is reintroduced in the
    production build (see multilesson_prompt.md)."""

    def test_seeded_lesson_is_published_after_seed(self):
        from django.core.management import call_command
        from apps.content.models import Lesson
        call_command('seed_lessons')
        lesson_1 = Lesson.objects.filter(number=1).first()
        self.assertIsNotNone(lesson_1, 'Lesson 1 must be created by seed_lessons.')
        self.assertEqual(
            lesson_1.status, 'published',
            'The seeded lesson must be PUBLISHED so paid users can see it.',
        )
        self.assertIsNotNone(
            lesson_1.published_at,
            'A published lesson must have a published_at timestamp.',
        )

    def test_seed_configures_finance_assistant(self):
        """seed_lessons also specializes the singleton AI assistant for the
        finance vertical (acts as a financial consultant)."""
        from django.core.management import call_command
        from apps.assistant.models import AIAssistantConfig
        call_command('seed_lessons')
        config = AIAssistantConfig.get_config()
        self.assertIn('Equinox Finance IA', config.system_prompt)
        self.assertEqual(config.model_name, 'gemini-2.0-flash')


class AdminFranchiseInquiryViewsTest(TestCase):
    """v3.26: tests for the new "Solicitudes" admin tab.

    - List view shows all FranchiseInquiry rows + filters work.
    - Detail view shows the lead's full data + the proposal generation form.
    - Generate-proposal POST creates a FranchiseProposal row (uses the
      fallback path since GEMINI_API_KEY is not set in the test env).
    - PDF view returns a real PDF download.
    - Non-admins are blocked from every endpoint.
    """

    def setUp(self):
        self.client = Client()
        self.admin = User.objects.create_superuser(
            username='admin@franchise.test', email='admin@franchise.test', password='adminpass',
        )
        self.regular = User.objects.create_user(
            username='user@franchise.test', email='user@franchise.test', password='userpass',
        )
        from apps.landing.models import FranchiseInquiry
        self.inquiry = FranchiseInquiry.objects.create(
            full_name='María López',
            email='maria@uni-ejemplo.mx',
            organization='Universidad Ejemplo',
            organization_type='universidad',
            plan_interest='crecimiento',
            timeline='1_3_meses',
            message='Queremos lanzar un diplomado de IA para 2,000 alumnos de medicina.',
        )

    def test_admin_franchise_list_loads_for_admin(self):
        self.client.login(username='admin@franchise.test', password='adminpass')
        r = self.client.get(reverse('administration:franchise_list'))
        self.assertEqual(r.status_code, 200)
        self.assertTemplateUsed(r, 'administration/franchise_list.html')
        self.assertContains(r, 'María López')
        self.assertContains(r, 'Universidad Ejemplo')

    def test_admin_franchise_list_blocks_regular_user(self):
        self.client.login(username='user@franchise.test', password='userpass')
        r = self.client.get(reverse('administration:franchise_list'))
        self.assertNotEqual(r.status_code, 200,
                            'Non-admins must not access the franchise list.')

    def test_admin_franchise_detail_loads_with_inquiry_data(self):
        self.client.login(username='admin@franchise.test', password='adminpass')
        r = self.client.get(reverse('administration:franchise_detail', kwargs={'pk': self.inquiry.pk}))
        self.assertEqual(r.status_code, 200)
        self.assertTemplateUsed(r, 'administration/franchise_detail.html')
        self.assertContains(r, 'María López')
        self.assertContains(r, 'Universidad Ejemplo')
        self.assertContains(r, 'maria@uni-ejemplo.mx')
        # Generate-proposal form visible
        self.assertContains(r, 'Generar propuesta con IA')

    def test_generate_proposal_creates_franchise_proposal_row(self):
        """POST to generate-proposal creates a row. The model name is
        either 'fallback' (when GEMINI_API_KEY is missing) or the actual
        Gemini model name (when configured). Either is acceptable."""
        from apps.landing.models import FranchiseProposal
        self.assertEqual(FranchiseProposal.objects.count(), 0)

        self.client.login(username='admin@franchise.test', password='adminpass')
        r = self.client.post(
            reverse('administration:franchise_generate_proposal', kwargs={'pk': self.inquiry.pk}),
            follow=False,
        )
        # Should redirect back to detail page
        self.assertEqual(r.status_code, 302)
        self.assertEqual(FranchiseProposal.objects.count(), 1)

        proposal = FranchiseProposal.objects.first()
        self.assertEqual(proposal.inquiry, self.inquiry)
        self.assertTrue(proposal.title)
        self.assertTrue(proposal.executive_summary)
        # Either fallback or a real Gemini model name is acceptable
        self.assertTrue(proposal.gemini_model,
                        'Gemini model name (or "fallback") must be recorded.')
        # Recommended plan is one of the canonical choices
        self.assertIn(proposal.recommended_plan, ('lanzamiento', 'crecimiento', 'medida'))

    def test_generate_proposal_blocks_regular_user(self):
        """Non-admins POSTing to generate-proposal must not actually create
        a FranchiseProposal row (UserPassesTestMixin redirects them to
        login, so we assert on the data effect rather than the HTTP status)."""
        from apps.landing.models import FranchiseProposal
        self.client.login(username='user@franchise.test', password='userpass')
        self.client.post(
            reverse('administration:franchise_generate_proposal', kwargs={'pk': self.inquiry.pk}),
        )
        self.assertEqual(
            FranchiseProposal.objects.count(), 0,
            'Non-admins must not be able to generate proposals.',
        )

    def test_proposal_pdf_download_returns_pdf(self):
        """Downloading a generated proposal returns a real PDF."""
        from apps.landing.models import FranchiseProposal
        from apps.landing.proposal_service import generate_proposal_for_inquiry

        proposal = generate_proposal_for_inquiry(self.inquiry, generated_by=self.admin)

        self.client.login(username='admin@franchise.test', password='adminpass')
        r = self.client.get(reverse('administration:franchise_proposal_pdf', kwargs={'pk': proposal.pk}))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r['Content-Type'], 'application/pdf')
        # Filename includes the lead's slug
        self.assertIn('maria-lopez', r['Content-Disposition'].lower())
        # First bytes are the PDF magic header
        self.assertTrue(r.content.startswith(b'%PDF-'),
                        'Response body must be a valid PDF document.')
        # PDF has more than just the header (proposal content is rendered)
        self.assertGreater(len(r.content), 2000,
                           'PDF must contain rendered proposal content.')

    def test_proposal_pdf_blocks_regular_user(self):
        from apps.landing.proposal_service import generate_proposal_for_inquiry
        proposal = generate_proposal_for_inquiry(self.inquiry, generated_by=self.admin)
        self.client.login(username='user@franchise.test', password='userpass')
        r = self.client.get(reverse('administration:franchise_proposal_pdf', kwargs={'pk': proposal.pk}))
        self.assertNotEqual(r.status_code, 200,
                            'Non-admins must not be able to download proposal PDFs.')

    def test_proposal_pdf_follows_v51_design_spec(self):
        """v3.51: the proposal PDF must use the shared design system
        documented in pdf_desing.md. Asserts the key markers that appear
        in the rendered text only when the new visual elements are in
        play: 'RESUMEN EJECUTIVO' card, 'MUY IMPORTANTE' callout chip
        on the price disclaimer, and the '¿LISTOS PARA EMPEZAR?' eyebrow
        on the accent-orange CTA band.

        Uses pypdf to decompress the text streams; raw-bytes substring
        search would not work because ReportLab Flate-encodes them.
        """
        from apps.landing.proposal_service import generate_proposal_for_inquiry
        from apps.landing.proposal_pdf import render_proposal_pdf
        try:
            from pypdf import PdfReader
        except ImportError:
            self.skipTest('pypdf not installed; cannot decompress PDF text.')

        proposal = generate_proposal_for_inquiry(self.inquiry, generated_by=self.admin)
        pdf_bytes = render_proposal_pdf(proposal)
        self.assertTrue(pdf_bytes.startswith(b'%PDF-'))

        import io as _io
        reader = PdfReader(_io.BytesIO(pdf_bytes))
        text = '\n'.join((p.extract_text() or '') for p in reader.pages)

        # v3.51 design markers
        self.assertIn('PROPUESTA PERSONALIZADA', text,
                      'Eyebrow above the H1 missing.')
        self.assertIn('RESUMEN EJECUTIVO', text,
                      'New executive-summary card eyebrow missing.')
        self.assertIn('Plan recomendado', text,
                      'Section header "Plan recomendado" missing.')
        self.assertIn('Alcance del proyecto', text,
                      'Section header "Alcance" missing.')
        self.assertIn('Cronograma estimado', text,
                      'Section header "Cronograma" missing.')
        self.assertIn('Inversión', text,
                      'Section header "Inversión" missing.')
        self.assertIn('MUY IMPORTANTE', text,
                      'Price-disclaimer callout label missing.')
        self.assertIn('LISTOS PARA EMPEZAR', text,
                      'Accent-orange CTA band eyebrow missing.')

        # Brand convention: no em dashes anywhere in the rendered text.
        self.assertNotIn('—', text,
                         'Proposal PDF must not contain em dashes (U+2014).')

    def test_proposal_pdf_header_uses_proposal_specific_tagline(self):
        """v3.51: the per-page header chrome uses the proposal-specific
        tagline (NOT the lesson-PDF tagline). Catches a regression where
        a future edit accidentally swaps `_proposal_chrome` for the
        lesson chrome.
        """
        from apps.landing.proposal_service import generate_proposal_for_inquiry
        from apps.landing.proposal_pdf import render_proposal_pdf
        try:
            from pypdf import PdfReader
        except ImportError:
            self.skipTest('pypdf not installed; cannot decompress PDF text.')

        proposal = generate_proposal_for_inquiry(self.inquiry, generated_by=self.admin)
        pdf_bytes = render_proposal_pdf(proposal)

        import io as _io
        reader = PdfReader(_io.BytesIO(pdf_bytes))
        text = '\n'.join((p.extract_text() or '') for p in reader.pages)

        # Proposal-specific tagline + footer text.
        self.assertIn('Para empresas y socios', text,
                      'Proposal header tagline must say "Para empresas y socios".')
        # NOT the lesson-PDF tagline.
        self.assertNotIn('Guía de la lección', text,
                         'Proposal must not use the lesson-PDF header tagline.')
        self.assertNotIn('Construye lo que sea con IA', text,
                         'Proposal must not use the lesson-PDF footer text.')

    def test_franchise_list_filter_by_plan(self):
        """The plan filter narrows the queryset to the selected tier."""
        from apps.landing.models import FranchiseInquiry
        FranchiseInquiry.objects.create(
            full_name='Other Person', email='other@x.com', plan_interest='lanzamiento',
        )
        self.client.login(username='admin@franchise.test', password='adminpass')
        r = self.client.get(reverse('administration:franchise_list') + '?plan=crecimiento')
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'María López')
        self.assertNotContains(r, 'Other Person')

    def test_solicitudes_tab_in_admin_nav(self):
        """The new Solicitudes tab links to franchise_list and surfaces in
        the canonical sticky admin nav strip on every existing admin page."""
        self.client.login(username='admin@franchise.test', password='adminpass')
        # Dashboard, lessons, users, analytics, communication should all link to it
        for url_name in ('dashboard', 'lesson_list', 'user_list', 'analytics', 'communication'):
            r = self.client.get(reverse(f'administration:{url_name}'))
            self.assertEqual(r.status_code, 200)
            content = r.content.decode()
            self.assertIn(
                reverse('administration:franchise_list'), content,
                f'Page {url_name} must link to the Solicitudes tab.',
            )

    # =========================================================================
    # v3.29: Send proposal directly from the platform with PDF attached.
    # =========================================================================
    def test_send_proposal_preview_loads_for_admin(self):
        """GET on the send-proposal route renders the preview screen with the
        recipient, subject, and attachment filename clearly shown so the admin
        can confirm before sending."""
        from apps.landing.proposal_service import generate_proposal_for_inquiry
        proposal = generate_proposal_for_inquiry(self.inquiry, generated_by=self.admin)

        self.client.login(username='admin@franchise.test', password='adminpass')
        r = self.client.get(reverse(
            'administration:franchise_send_proposal',
            kwargs={'pk': self.inquiry.pk, 'proposal_pk': proposal.pk},
        ))
        self.assertEqual(r.status_code, 200)
        self.assertTemplateUsed(r, 'administration/franchise_send_proposal.html')
        self.assertContains(r, 'maria@uni-ejemplo.mx')
        self.assertContains(r, 'maria-lopez')  # filename slug visible
        self.assertContains(r, 'Confirmar y enviar')

    def test_send_proposal_post_dispatches_email_and_marks_handled(self):
        """POST on the send-proposal route emails the inquiry, attaches the
        PDF, marks the inquiry as handled, and writes a notification record."""
        from django.core import mail
        from apps.landing.proposal_service import generate_proposal_for_inquiry
        from apps.notifications.models import EmailNotification

        proposal = generate_proposal_for_inquiry(self.inquiry, generated_by=self.admin)
        self.assertFalse(self.inquiry.handled)

        self.client.login(username='admin@franchise.test', password='adminpass')
        r = self.client.post(
            reverse(
                'administration:franchise_send_proposal',
                kwargs={'pk': self.inquiry.pk, 'proposal_pk': proposal.pk},
            ),
            data={'custom_message': 'Hola María, gracias por tu confianza.'},
            follow=False,
        )
        self.assertEqual(r.status_code, 302)

        # Inquiry got auto-marked as handled
        self.inquiry.refresh_from_db()
        self.assertTrue(self.inquiry.handled,
                        'Sending the proposal must mark the inquiry as handled.')

        # Notification logged + email actually queued
        self.assertEqual(EmailNotification.objects.filter(
            notification_type='franchise_proposal_sent',
            recipient_email='maria@uni-ejemplo.mx',
            sent=True,
        ).count(), 1)

        self.assertEqual(len(mail.outbox), 1)
        msg = mail.outbox[0]
        self.assertEqual(msg.to, ['maria@uni-ejemplo.mx'])
        self.assertIn('Equinox Finance', msg.subject)
        # PDF attached as application/pdf. The email also carries an inline
        # MIMEPart (the cid:logo brand image), so filter to plain attachments.
        plain_attachments = [
            a for a in msg.attachments if isinstance(a, tuple)
        ]
        self.assertEqual(len(plain_attachments), 1)
        filename, content, mimetype = plain_attachments[0]
        self.assertTrue(filename.endswith('.pdf'))
        self.assertEqual(mimetype, 'application/pdf')
        self.assertTrue(content.startswith(b'%PDF-'))

    def test_send_proposal_blocks_regular_user(self):
        """Non-admins must not be able to send proposals or trigger emails."""
        from django.core import mail
        from apps.landing.proposal_service import generate_proposal_for_inquiry
        proposal = generate_proposal_for_inquiry(self.inquiry, generated_by=self.admin)

        self.client.login(username='user@franchise.test', password='userpass')
        self.client.post(reverse(
            'administration:franchise_send_proposal',
            kwargs={'pk': self.inquiry.pk, 'proposal_pk': proposal.pk},
        ))
        self.assertEqual(len(mail.outbox), 0,
                         'Non-admins must not be able to send proposal emails.')
        self.inquiry.refresh_from_db()
        self.assertFalse(self.inquiry.handled,
                         'Failed sends must not mark the inquiry as handled.')
