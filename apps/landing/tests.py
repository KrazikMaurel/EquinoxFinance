"""
Comprehensive tests for YoCode Landing app.
Tests cover the main landing page and public pages.
"""
from django.test import TestCase, Client
from django.urls import reverse


class LandingPageTest(TestCase):
    """Tests for Landing page."""

    def setUp(self):
        self.client = Client()

    def test_landing_page_loads(self):
        """Test landing page loads successfully."""
        response = self.client.get(reverse('landing:index'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'landing/index.html')

    def test_landing_page_contains_key_elements(self):
        """Test landing page contains key elements."""
        response = self.client.get(reverse('landing:index'))
        content = response.content.decode()

        # Check for key content
        self.assertIn('Equinox Finance', content)
        self.assertIn('$599', content)

    def test_landing_page_has_cta_buttons(self):
        """Test landing page has call-to-action buttons."""
        response = self.client.get(reverse('landing:index'))
        content = response.content.decode()

        # Check for registration/checkout links
        self.assertIn('registro', content.lower())

    def test_landing_page_seo_meta(self):
        """Test landing page has SEO meta tags."""
        response = self.client.get(reverse('landing:index'))
        content = response.content.decode()

        # Check for basic SEO elements
        self.assertIn('<title>', content)


class PublicPagesTest(TestCase):
    """Tests for other public pages."""

    def setUp(self):
        self.client = Client()

    def test_404_page(self):
        """Test 404 page returns correct status."""
        response = self.client.get('/nonexistent-page-that-does-not-exist/')
        self.assertEqual(response.status_code, 404)


class NavigationTest(TestCase):
    """Tests for navigation from landing page."""

    def setUp(self):
        self.client = Client()

    def test_login_link_works(self):
        """Test login page is accessible from landing."""
        response = self.client.get(reverse('accounts:login'))
        self.assertEqual(response.status_code, 200)

    def test_register_link_works(self):
        """Test register page is accessible from landing."""
        response = self.client.get(reverse('accounts:register'))
        self.assertEqual(response.status_code, 200)


class ResponsiveDesignTest(TestCase):
    """Tests for responsive design headers."""

    def setUp(self):
        self.client = Client()

    def test_mobile_viewport_meta(self):
        """Test page has mobile viewport meta tag."""
        response = self.client.get(reverse('landing:index'))
        content = response.content.decode()
        self.assertIn('viewport', content)

    def test_landing_has_tailwind_classes(self):
        """Test landing page uses Tailwind responsive classes."""
        response = self.client.get(reverse('landing:index'))
        content = response.content.decode()

        # Check for responsive classes
        self.assertIn('md:', content)
        self.assertIn('lg:', content)


class PublicPageURLReverseTest(TestCase):
    """
    Catches the kind of regression where a template references a URL name
    that has been renamed or removed. Failure mode: index.html renders
    NoReverseMatch at runtime even though `urlpatterns` itself is importable.
    """

    def setUp(self):
        self.client = Client()

    def test_all_landing_url_names_reverse(self):
        """Every named URL in the landing app must reverse without error."""
        for name in ('index', 'privacy', 'terms', 'faq', 'franchise'):
            with self.subTest(name=name):
                self.assertTrue(reverse(f'landing:{name}'))

    def test_index_renders_without_template_reverse_error(self):
        """
        Index uses {% url 'landing:services' %} in the combined services CTA
        banner (v3.59 — the franchise banner itself moved to /servicios/).
        If the services URL name disappears, this 200 assertion fails because
        Django raises NoReverseMatch at template-render time.
        """
        response = self.client.get(reverse('landing:index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '/servicios/')

    def test_franchise_page_loads(self):
        """Franchise sales page is public and reachable.

        v3.72: hero eyebrow pill removed entirely per bugs.md request.
        We now only assert that the page renders with the correct template
        and contains the H1 wording ("plataforma de aprendizaje") that
        anchors the pitch.
        """
        response = self.client.get(reverse('landing:franchise'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'landing/franchise.html')
        self.assertContains(response, 'plataforma de aprendizaje')

    def test_faq_page_loads(self):
        """FAQ standalone page is public and reachable."""
        response = self.client.get(reverse('landing:faq'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'landing/faq.html')

    def test_index_franchise_cta_link_reverses(self):
        """
        v3.59 update: index no longer links directly to /franquicia/. Both
        the franchise and MVP banners moved to /servicios/, and the homepage
        carries a single combined CTA pointing there. Verify that /servicios/
        in turn renders the franchise banner with its URL reverse intact.
        """
        response = self.client.get(reverse('landing:index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '/servicios/')

        services = self.client.get(reverse('landing:services'))
        self.assertEqual(services.status_code, 200)
        self.assertContains(services, '/franquicia/')

    def test_no_unrendered_template_syntax_leaks(self):
        """
        Catch Jinja2-style multi-line {# ... #} comments accidentally used in
        Django templates (Django only supports single-line {# ... #}). When the
        engine cannot parse them, the markers render as literal text and break
        the visual design. Also guards against unescaped {% %} or {{ }} tags.
        """
        for name in ('index', 'privacy', 'terms', 'faq', 'franchise'):
            with self.subTest(name=name):
                response = self.client.get(reverse(f'landing:{name}'))
                content = response.content.decode()
                self.assertNotIn('{#', content, f'Leaked template comment in landing:{name}')
                self.assertNotIn('#}', content, f'Leaked template comment in landing:{name}')
                self.assertNotIn('{% ', content, f'Leaked template tag in landing:{name}')
                self.assertNotIn('{{ ', content, f'Leaked template variable in landing:{name}')

    def test_franchise_page_has_no_em_dashes(self):
        """
        The franchise page targets B2B decision-makers. Em dashes (U+2014)
        were flagged by the founders as visually distracting in this context;
        replace with colons, periods or commas. This test prevents drift.
        """
        response = self.client.get(reverse('landing:franchise'))
        content = response.content.decode()
        self.assertNotIn(
            '—', content,
            'Em dash (—) found in franchise page. Use ":", "." or "," instead.'
        )

    def test_franchise_page_avoids_banned_words(self):
        """Vocabulary contract for the franchise page:
        - 'cohorte' / 'cohortes' is not understood in Mexico (founders feedback,
          v3.19); use 'generaciones' instead.
        - 'embebido' is too technical for B2B decision-makers (v3.19); use
          'dentro de' or similar everyday Spanish.
        - 'LMS con dashboard' is jargon (v3.19); use a plain Spanish equivalent.
        - 'dueñas' as a verb is broken Spanish (v3.20); use 'es tuyo/tuya' or
          'tener' instead. The English calque "you own ..." was the source.
        These checks guard against drift if anyone copy-pastes back old text.
        """
        response = self.client.get(reverse('landing:franchise'))
        content = response.content.decode().lower()
        for banned in ('cohorte', 'embebido', 'lms con dashboard', 'dueñas'):
            self.assertNotIn(
                banned, content,
                f'Word/phrase "{banned}" must not appear on the franchise page.',
            )

    def test_franchise_page_has_setup_plus_monthly_pricing(self):
        """Pricing contract for the franchise page (v3.20+).

        v3.23 changes:
        - Back to 3 tiers (Plan Distribuidor dropped, 'Master Franchise'
          retired). The 3 canonical tiers are now 'Lanzamiento',
          'Crecimiento', and 'Plan a la Medida' (the article 'la' was
          added per the founder's exact instruction).
        - The section is meeting-driven: every CTA points to "Agendar
          reunión" rather than self-serve "Solicitar oferta".
        """
        response = self.client.get(reverse('landing:franchise'))
        content = response.content.decode()
        # The pricing structure must surface (case-insensitive on the labels
        # so we don't break on capitalization edits).
        lower = content.lower()
        self.assertIn('setup', lower,
                      'Pricing must include the "setup" label.')
        self.assertIn('USD/mes', content,
                      'At least one tier must show a "USD/mes" recurring fee.')
        # All 3 tier names must be present (v3.23).
        for tier in ('Lanzamiento', 'Crecimiento', 'Plan a la Medida'):
            self.assertIn(tier, content, f'Tier "{tier}" must remain on the page.')
        # v3.23: the meeting-first CTA must dominate the section.
        self.assertIn('Agendar reunión', content,
                      'Section must drive prospects to "Agendar reunión".')

    def test_franchise_page_pitches_ai_agent_learning_platform(self):
        """v3.18 positioning contract: the franchise page must pitch YoCode as
        an AI-agent-powered learning platform infrastructure (not a pre-made
        course people can rebrand).

        v3.23: tier list back to 3 entries; 'Plan a Medida' renamed to
        'Plan a la Medida' (with the article 'la').
        """
        response = self.client.get(reverse('landing:franchise'))
        content = response.content.decode()

        # AI agent is the core pitch
        self.assertIn('Agente IA', content)
        # Content customization is core to the new positioning
        self.assertIn('Tu contenido', content)
        # Pricing tiers (v3.23: 3 tiers now)
        self.assertIn('Lanzamiento', content)
        self.assertIn('Crecimiento', content)
        self.assertIn('Plan a la Medida', content)
        # The five customer audience cards must all appear
        self.assertIn('Universidades', content)
        self.assertIn('Empresas', content)
        self.assertIn('Asociaciones profesionales', content)
        self.assertIn('Capacitadores', content)
        self.assertIn('ONGs', content)

    def test_franchise_page_drives_meeting(self):
        """v3.73: franchise page must still drive prospects to a discovery call.

        The prior v3.24 contract pinned two disclosures: (a) "Hosting y dominio
        los contratas tú" + (b) the "¿No estás seguro qué plan te conviene?"
        30-min meeting band. The founders removed both blocks manually in this
        release (the hosting note now lives in the FAQ at /preguntas-frecuentes/
        #faq-licencia and the undecided-prospect funnel goes through the
        regular "Agendar reunión" CTAs on each tier card). What remains
        load-bearing is the "Agendar reunión" CTA itself, which all 3 tier
        cards still carry. This test enforces that.
        """
        response = self.client.get(reverse('landing:franchise'))
        content = response.content.decode()
        self.assertIn('Agendar reunión', content,
                      'Page must keep a meeting-first CTA on the pricing tiers.')

    def test_franchise_page_replaces_mailto_with_contact_form(self):
        """v3.24 contract: every page-specific CTA on /franquicia/ must point
        to the new contact form at /franquicia/contacto/, not a mailto:
        link. The base.html sitewide footer keeps its contact mailto
        (visible on every page) so we accept that. We assert the franchise
        page contains AT MOST 1 mailto: link (the sitewide base.html one)
        and contains the contact form URL.
        """
        franchise_content = self.client.get(reverse('landing:franchise')).content.decode()
        franchise_mailto_count = franchise_content.count('mailto:')

        # At most 1 mailto: (the sitewide base.html footer) is allowed.
        # The v3.24 cleanup removed every page-specific mailto CTA.
        self.assertLessEqual(
            franchise_mailto_count, 1,
            f'/franquicia/ has {franchise_mailto_count} mailto: links; expected at most 1 '
            '(the sitewide base.html footer link). Page-specific CTAs must point to '
            'the contact form instead.',
        )

        # The contact form URL must be reachable from the page
        contact_url = reverse('landing:franchise_contact')
        self.assertIn(contact_url, franchise_content,
                      'Page must link to the franchise contact form.')

    def test_franchise_page_plan_a_la_medida_has_no_fixed_price(self):
        """v3.24 contract: the Plan a la Medida card no longer shows a fixed
        setup price (was 'Desde $9,999 USD' in v3.23). Every Plan a la
        Medida quote is bespoke, so the card surfaces "Cotización a la
        medida" instead of a hard number.
        """
        response = self.client.get(reverse('landing:franchise'))
        content = response.content.decode()
        self.assertIn('Plan a la Medida', content)
        self.assertIn('Cotización a la medida', content,
                      'Plan a la Medida card must show "Cotización a la medida" instead of a fixed price.')
        # The old fixed setup price for this tier must not appear
        self.assertNotIn('Desde $9,999', content,
                         'The old "Desde $9,999" anchor must be removed from Plan a la Medida.')


class FranchiseContactFormTest(TestCase):
    """v3.24: tests for the new B2B contact form at /franquicia/contacto/.

    The form replaces every mailto: CTA on /franquicia/. Submissions are
    persisted as FranchiseInquiry rows and trigger an email to ADMIN_EMAIL.
    """

    def setUp(self):
        self.client = Client()
        self.contact_url = reverse('landing:franchise_contact')
        self.thanks_url = reverse('landing:franchise_contact_thanks')

    def test_contact_form_page_loads_with_form(self):
        """GET /franquicia/contacto/ renders the form."""
        r = self.client.get(self.contact_url)
        self.assertEqual(r.status_code, 200)
        self.assertTemplateUsed(r, 'landing/franchise_contact.html')
        self.assertIn('form', r.context)
        # Form has all the required + optional fields
        for fname in ('full_name', 'email', 'organization', 'phone',
                      'plan_interest', 'organization_type', 'timeline', 'message'):
            self.assertIn(fname, r.context['form'].fields)

    def test_contact_form_prefills_plan_from_query_string(self):
        """Visiting ?plan=lanzamiento prefills the plan_interest field."""
        r = self.client.get(self.contact_url + '?plan=lanzamiento')
        self.assertEqual(r.status_code, 200)
        form = r.context['form']
        self.assertEqual(form.initial.get('plan_interest'), 'lanzamiento')

    def test_contact_form_ignores_unknown_plan_query_string(self):
        """Garbage ?plan=... values must NOT inject into the form."""
        r = self.client.get(self.contact_url + '?plan=hackerrabbit')
        self.assertEqual(r.status_code, 200)
        form = r.context['form']
        self.assertNotEqual(form.initial.get('plan_interest'), 'hackerrabbit')

    def test_contact_form_post_creates_inquiry_and_redirects_to_thanks(self):
        """A valid POST persists a FranchiseInquiry row and redirects to /gracias/."""
        from apps.landing.models import FranchiseInquiry
        self.assertEqual(FranchiseInquiry.objects.count(), 0)

        r = self.client.post(self.contact_url, {
            'full_name': 'María López',
            'email': 'maria@ejemplo.com',
            'organization': 'Universidad Ejemplo',
            'phone': '+52 55 1234 5678',
            'plan_interest': 'crecimiento',
            'organization_type': 'universidad',
            'timeline': '1_3_meses',
            'message': 'Queremos lanzar un diplomado de IA para 2,000 alumnos.',
        }, follow=False)

        self.assertEqual(r.status_code, 302)
        self.assertEqual(r.url, self.thanks_url)
        self.assertEqual(FranchiseInquiry.objects.count(), 1)

        inquiry = FranchiseInquiry.objects.first()
        self.assertEqual(inquiry.full_name, 'María López')
        self.assertEqual(inquiry.email, 'maria@ejemplo.com')
        self.assertEqual(inquiry.organization, 'Universidad Ejemplo')
        self.assertEqual(inquiry.plan_interest, 'crecimiento')
        self.assertEqual(inquiry.organization_type, 'universidad')

    def test_contact_form_post_sends_admin_notification_email(self):
        """A successful submission triggers two emails per v3.67:
        (a) admin alert to settings.ADMIN_EMAIL,
        (b) confirmation receipt to the prospect's own email.
        """
        from django.conf import settings
        from django.core import mail

        self.client.post(self.contact_url, {
            'full_name': 'Juan Pérez',
            'email': 'juan@ejemplo.com',
            'plan_interest': 'lanzamiento',
        })
        # v3.67: now two emails go out — admin alert + customer confirmation
        self.assertEqual(len(mail.outbox), 2)
        admin_email = next(m for m in mail.outbox if m.to == [settings.ADMIN_EMAIL])
        customer_email = next(m for m in mail.outbox if m.to == ['juan@ejemplo.com'])
        # Admin: subject mentions the lead's name + plan for fast inbox triage
        self.assertIn('Juan Pérez', admin_email.subject)
        self.assertIn('Lanzamiento', admin_email.subject)
        # Customer: subject confirms the submission was received
        self.assertIn('Recibimos', customer_email.subject)
        self.assertIn('licencia', customer_email.subject.lower())

    def test_contact_form_post_minimal_required_fields(self):
        """Only full_name + email are required; everything else is optional."""
        from apps.landing.models import FranchiseInquiry

        r = self.client.post(self.contact_url, {
            'full_name': 'Solo Nombre',
            'email': 'solo@ejemplo.com',
            # Plan defaults to 'no_seguro'
            'plan_interest': 'no_seguro',
        })
        self.assertEqual(r.status_code, 302)
        self.assertEqual(FranchiseInquiry.objects.count(), 1)

    def test_contact_form_post_missing_required_field_returns_400(self):
        """POST without full_name returns 400 and re-renders the form with errors."""
        from apps.landing.models import FranchiseInquiry
        r = self.client.post(self.contact_url, {
            'email': 'missing-name@ejemplo.com',
        })
        self.assertEqual(r.status_code, 400)
        self.assertEqual(FranchiseInquiry.objects.count(), 0)
        self.assertTrue(r.context['form'].errors)

    def test_contact_form_post_invalid_email_returns_400(self):
        """POST with a malformed email returns 400."""
        from apps.landing.models import FranchiseInquiry
        r = self.client.post(self.contact_url, {
            'full_name': 'Bad Email',
            'email': 'not-an-email',
        })
        self.assertEqual(r.status_code, 400)
        self.assertEqual(FranchiseInquiry.objects.count(), 0)

    def test_thanks_page_loads(self):
        """The /franquicia/contacto/gracias/ page renders directly (idempotent)."""
        r = self.client.get(self.thanks_url)
        self.assertEqual(r.status_code, 200)
        self.assertTemplateUsed(r, 'landing/franchise_contact_thanks.html')
        self.assertIn('48 horas', r.content.decode(),
                      'Thanks page must reaffirm the 48-hour response promise.')


# =============================================================================
# v3.53 — Contact form + MVP inquiry tests
# =============================================================================

class ContactFormTest(TestCase):
    """v3.53: public /contacto/ form for any visitor (no auth required)."""

    def setUp(self):
        from django.test import Client
        self.client = Client()

    def test_contact_form_loads(self):
        r = self.client.get(reverse('landing:contact'))
        self.assertEqual(r.status_code, 200)
        self.assertTemplateUsed(r, 'landing/contact.html')
        self.assertContains(r, 'En qu')  # "¿En qué te podemos ayudar?"

    def test_contact_form_submission_creates_message_and_sends_admin_email(self):
        from django.core import mail
        from apps.landing.models import ContactMessage
        r = self.client.post(reverse('landing:contact'), {
            'full_name': 'Ana López',
            'email': 'ana@example.com',
            'subject': 'bug',
            'message': 'El asistente de IA no responde en la lección 5.',
        })
        self.assertEqual(r.status_code, 302)
        self.assertRedirects(r, reverse('landing:contact_thanks'))
        # Row persisted
        msg = ContactMessage.objects.get(email='ana@example.com')
        self.assertEqual(msg.full_name, 'Ana López')
        self.assertEqual(msg.subject, 'bug')
        # Admin notified
        self.assertTrue(msg.admin_notified)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('Ana López', mail.outbox[0].subject)
        self.assertIn('Reporte de error', mail.outbox[0].subject)

    def test_contact_form_validation_errors(self):
        r = self.client.post(reverse('landing:contact'), {'full_name': '', 'email': 'not-an-email', 'message': ''})
        self.assertEqual(r.status_code, 400)
        from apps.landing.models import ContactMessage
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_contact_thanks_page_loads(self):
        r = self.client.get(reverse('landing:contact_thanks'))
        self.assertEqual(r.status_code, 200)
        self.assertTemplateUsed(r, 'landing/contact_thanks.html')


class MVPInquiryTest(TestCase):
    """v3.53: public /mvp/ + /mvp/contacto/ for startup founders."""

    def setUp(self):
        from django.test import Client
        self.client = Client()

    def test_mvp_landing_page_loads(self):
        r = self.client.get(reverse('landing:mvp'))
        self.assertEqual(r.status_code, 200)
        self.assertTemplateUsed(r, 'landing/mvp.html')
        self.assertContains(r, 'Lanza el')  # hero H1 partial (v3.55 refresh)
        self.assertContains(r, 'semanas')   # any of the per-tier timelines (3-4, 5-7, 10+)

    def test_mvp_contact_form_loads(self):
        r = self.client.get(reverse('landing:mvp_contact'))
        self.assertEqual(r.status_code, 200)
        self.assertTemplateUsed(r, 'landing/mvp_contact.html')

    def test_mvp_contact_submission_creates_inquiry_and_sends_admin_email(self):
        """v3.67: a successful MVP-contact submission now triggers TWO emails:
        admin alert + customer confirmation. Same pattern as the franchise
        funnel."""
        from django.conf import settings
        from django.core import mail
        from apps.landing.models import MVPInquiry
        r = self.client.post(reverse('landing:mvp_contact'), {
            'full_name': 'Carlos Founder',
            'email': 'carlos@startup.com',
            'company': 'PetSitter MX',
            'phone': '+52 55 1234 5678',
            'stage': 'validating',
            'budget': '5k_10k',
            'timeline': '1_3_meses',
            'idea_summary': 'Una app para conectar dueños de mascotas con cuidadores certificados.',
        })
        self.assertEqual(r.status_code, 302)
        self.assertRedirects(r, reverse('landing:mvp_contact_thanks'))
        inquiry = MVPInquiry.objects.get(email='carlos@startup.com')
        self.assertEqual(inquiry.full_name, 'Carlos Founder')
        self.assertEqual(inquiry.stage, 'validating')
        self.assertTrue(inquiry.admin_notified)
        # v3.67: admin alert + customer confirmation = 2 outbox entries
        self.assertEqual(len(mail.outbox), 2)
        admin_email = next(m for m in mail.outbox if m.to == [settings.ADMIN_EMAIL])
        customer_email = next(m for m in mail.outbox if m.to == ['carlos@startup.com'])
        self.assertIn('Carlos Founder', admin_email.subject)
        self.assertIn('Prototipo', admin_email.subject)
        self.assertIn('Recibimos', customer_email.subject)
        self.assertIn('Prototipo', customer_email.subject)

    def test_mvp_contact_validation_errors(self):
        r = self.client.post(reverse('landing:mvp_contact'), {'full_name': '', 'email': 'bad'})
        self.assertEqual(r.status_code, 400)

    def test_mvp_contact_thanks_page_loads(self):
        r = self.client.get(reverse('landing:mvp_contact_thanks'))
        self.assertEqual(r.status_code, 200)

    def test_index_no_longer_carries_full_mvp_or_franchise_banners(self):
        """v3.59: the full MVP + Franchise banners that lived back-to-back on
        the homepage have been moved to /servicios/. Index now carries a single
        gradient-free combined CTA pointing there. Pin this regression so the
        homepage doesn't grow back into a two-banner stack."""
        r = self.client.get(reverse('landing:index'))
        self.assertEqual(r.status_code, 200)
        body = r.content.decode()
        self.assertNotIn('id="mvp-construccion"', body,
                         'Full MVP banner must NOT live on index — it moved to /servicios/')
        self.assertNotIn('id="licencia"', body,
                         'Full Franchise banner must NOT live on index — it moved to /servicios/')

    def test_index_has_combined_services_cta_pointing_to_services_page(self):
        """v3.59 (test updated v3.60 after the homepage simplification pass).

        The combined services CTA banner must live on the homepage with:
          - the `#servicios-cta` anchor section
          - the headline `¿Necesitas más que aprender?`
          - the primary CTA `Conoce los dos servicios`
          - a link to the standalone `/servicios/` page

        v3.60 removed the redundant eyebrow pill, so we no longer assert
        the "Servicios para empresas y founders" string on index.
        """
        r = self.client.get(reverse('landing:index'))
        self.assertEqual(r.status_code, 200)
        body = r.content.decode()
        self.assertIn('id="servicios-cta"', body,
                      'New combined services CTA section missing from index.html')
        self.assertIn('¿Necesitas más que aprender?', body)
        self.assertIn('Conoce los dos servicios', body)
        self.assertIn(reverse('landing:services'), body)

    def test_index_combined_cta_has_no_bg_gradient_classes(self):
        """v3.59: bugs.md explicitly forbade `bg-gradient-to-*` in the new
        combined banner. Pin this so a future refresh can't reintroduce them."""
        r = self.client.get(reverse('landing:index'))
        body = r.content.decode()
        start = body.find('id="servicios-cta"')
        end = body.find('</section>', start)
        self.assertGreater(start, 0, 'services-cta section missing')
        self.assertGreater(end, start, 'services-cta section never closes')
        cta_block = body[start:end]
        # `bg-clip-text` would still show up via inherited base-template content;
        # we only care about backgrounds inside the cta-block.
        self.assertNotIn('bg-gradient-to-', cta_block,
                         'The combined services CTA must stay gradient-free per bugs.md.')


class ServicesPageTest(TestCase):
    """v3.59: combined B2B services hub at /servicios/."""

    def setUp(self):
        from django.test import Client
        self.client = Client()

    def test_services_page_loads(self):
        r = self.client.get(reverse('landing:services'))
        self.assertEqual(r.status_code, 200)
        self.assertTemplateUsed(r, 'landing/services.html')

    def test_services_page_hosts_both_mvp_and_franchise_banners(self):
        """v3.59 (test updated v3.60 after the /servicios/ simplification pass).

        Each service is now rendered as a single elegant card (not the
        original 5-col grid). Anchor IDs are preserved so deep-links like
        /servicios/#mvp-construccion still work.
        """
        r = self.client.get(reverse('landing:services'))
        self.assertEqual(r.status_code, 200)
        body = r.content.decode()
        self.assertIn('id="mvp-construccion"', body)
        self.assertIn('id="licencia"', body)
        # Headline copy for both services (v3.60 wording).
        self.assertIn('Digitaliza tu negocio', body)
        self.assertIn('Para empresas y socios', body)
        # MVP card appears BEFORE franchise card (preserves original order).
        self.assertLess(body.find('id="mvp-construccion"'),
                        body.find('id="licencia"'))

    def test_services_page_links_to_both_subpages(self):
        r = self.client.get(reverse('landing:services'))
        body = r.content.decode()
        self.assertIn(reverse('landing:mvp'), body)
        self.assertIn(reverse('landing:franchise'), body)
        # Back-to-home pill per design_rules.md §31.1
        self.assertIn(reverse('landing:index'), body)

    def test_services_page_has_no_em_dashes(self):
        """design_rules.md §33 / pdf_desing.md §8."""
        r = self.client.get(reverse('landing:services'))
        self.assertNotIn('—', r.content.decode())

    def test_services_hero_strip_v3_60(self):
        """v3.60: bugs.md requested the hero eyebrow pill and the two
        inline anchor buttons removed from /servicios/. Pin those removals
        so a future refresh can't bring them back."""
        r = self.client.get(reverse('landing:services'))
        body = r.content.decode()
        # The hero block (before the first content section) must NOT contain
        # the v3.59 eyebrow chip text or the two anchor-button labels.
        hero_end = body.find('id="mvp-construccion"')
        self.assertGreater(hero_end, 0)
        hero = body[:hero_end]
        # The eyebrow chip would have had this exact label.
        self.assertNotIn(
            '<span class="inline-flex items-center gap-2 bg-brand-500/15 text-brand-200',
            hero,
            'v3.59 eyebrow pill must be removed from /servicios/ hero.',
        )
        # The two anchor buttons (v3.59) had these literal labels.
        self.assertNotIn('Construir mi MVP', hero,
                         'v3.59 "Construir mi MVP" anchor button must be removed.')
        self.assertNotIn('Licenciar la plataforma', hero,
                         'v3.59 "Licenciar la plataforma" anchor button must be removed.')


class MVPLandingV3_60Test(TestCase):
    """v3.60: regression guards for the /mvp/ hero + 'Somos un equipo' cards."""

    def setUp(self):
        from django.test import Client
        self.client = Client()

    def test_mvp_hero_no_longer_carries_founders_pill_or_48h_line(self):
        r = self.client.get(reverse('landing:mvp'))
        body = r.content.decode()
        self.assertNotIn('PARA FOUNDERS Y EMPRENDEDORES', body)
        # The literal 48h trust line from v3.55-v3.59. Other "48 horas"
        # mentions elsewhere on the page (e.g. about the proposal) stay.
        self.assertNotIn('Recibe una propuesta a la medida</strong> en menos de 48',
                         body)

    def test_mvp_team_cards_carry_v3_60_visual_anchors(self):
        """Each of the 3 'Somos un equipo' cards now has its own colour
        story (brand / accent / emerald). Pin the new visual contract."""
        r = self.client.get(reverse('landing:mvp'))
        body = r.content.decode()
        # New card headers (v3.60 wording).
        self.assertIn('Velocidad de IA, calidad de expertos', body)
        self.assertIn('Listo para el mundo real', body)
        self.assertIn('Inversión clara desde el día uno', body)
        # Each card now has a numbered chip top-right ("01", "02", "03").
        for n in ('01', '02', '03'):
            self.assertIn(f'>{n}<', body)


class PreciooCerradoAuditTest(TestCase):
    """v3.60 bug #2: enforce that 'precio cerrado' wording is not used on
    the franchise or MVP funnels. The phrase reads as cold and B2B-y; we
    standardised on 'inversión clara'."""

    def setUp(self):
        from django.test import Client
        self.client = Client()

    def test_franchise_landing_does_not_say_precio_cerrado(self):
        r = self.client.get(reverse('landing:franchise'))
        self.assertNotIn('precio cerrado', r.content.decode().lower())

    def test_mvp_landing_does_not_say_precio_cerrado(self):
        r = self.client.get(reverse('landing:mvp'))
        self.assertNotIn('precio cerrado', r.content.decode().lower())

    def test_mvp_contact_does_not_say_precio_cerrado(self):
        r = self.client.get(reverse('landing:mvp_contact'))
        self.assertNotIn('precio cerrado', r.content.decode().lower())


class LegalPagesFranchiseMVPCoverageTest(TestCase):
    """v3.60 bug #3: privacy + terms + FAQ must cover all three offerings
    (course / MVP-build / franchise). The mobile surface is the primary
    sales surface, so the new content must be present on every viewport."""

    def setUp(self):
        from django.test import Client
        self.client = Client()

    def test_privacy_mentions_mvp_inquiry_handling(self):
        r = self.client.get(reverse('landing:privacy'))
        body = r.content.decode()
        self.assertIn('Servicio de construcción de Prototipo', body)
        self.assertIn('/mvp/contacto/', body)

    def test_terms_has_dedicated_mvp_section(self):
        r = self.client.get(reverse('landing:terms'))
        body = r.content.decode()
        # The new §7 covers Prototipo-build; renumbered §8 covers IP.
        self.assertIn('7. Servicio de Construcción de Prototipo', body)
        self.assertIn('8. Propiedad Intelectual', body)
        self.assertIn('9. Modificaciones a los Términos', body)
        self.assertIn('10. Contacto', body)

    def test_faq_has_dedicated_mvp_and_franchise_sections(self):
        r = self.client.get(reverse('landing:faq'))
        body = r.content.decode()
        self.assertIn('id="faq-mvp"', body)
        self.assertIn('id="faq-licencia"', body)
        # Verify at least one Prototipo and one franchise Q&A landed.
        self.assertIn('¿Qué es exactamente el servicio de Prototipo?', body)
        self.assertIn('¿Quién puede tomar la Licencia?', body)


class MVPProposalTest(TestCase):
    """v3.54: AI-generated MVP proposal flow (service + PDF + email)."""

    def setUp(self):
        from apps.landing.models import MVPInquiry
        self.inquiry = MVPInquiry.objects.create(
            full_name='Carlos Founder',
            email='carlos@startup.com',
            company='NanoCRM',
            phone='5551234567',
            stage='idea',
            budget='lt_5k',
            timeline='asap',
            idea_summary='Quiero construir un mini CRM para vendedores ambulantes en CDMX.',
        )

    def test_fallback_proposal_data_picks_validacion_for_low_budget(self):
        from apps.landing.mvp_proposal_service import _build_fallback_proposal_data
        data = _build_fallback_proposal_data(self.inquiry)
        self.assertEqual(data['recommended_plan'], 'validacion')
        self.assertGreaterEqual(len(data['scope_items']), 4)
        self.assertGreaterEqual(len(data['next_steps']), 3)
        self.assertNotIn('—', data['executive_summary'])  # pdf_desing.md §8

    def test_generate_proposal_falls_back_when_gemini_unavailable(self):
        # Force the Gemini call to fail so we exercise the fallback path
        # deterministically (works whether or not GEMINI_API_KEY is set in
        # the env).
        from unittest.mock import patch
        from apps.landing.mvp_proposal_service import generate_mvp_proposal_for_inquiry

        with patch(
            'apps.landing.mvp_proposal_service._query_gemini',
            side_effect=RuntimeError('forced-failure'),
        ):
            proposal = generate_mvp_proposal_for_inquiry(self.inquiry)

        self.assertEqual(proposal.gemini_model, 'fallback')
        self.assertEqual(proposal.recommended_plan, 'validacion')
        self.assertEqual(proposal.investment_total, '$2,500 USD')
        self.assertGreater(len(proposal.scope_items), 0)
        self.assertIn(proposal, list(self.inquiry.proposals.all()))

    def test_render_pdf_returns_valid_bytes(self):
        from unittest.mock import patch
        from apps.landing.mvp_proposal_service import generate_mvp_proposal_for_inquiry
        from apps.landing.mvp_proposal_pdf import render_mvp_proposal_pdf
        with patch(
            'apps.landing.mvp_proposal_service._query_gemini',
            side_effect=RuntimeError('forced-failure'),
        ):
            proposal = generate_mvp_proposal_for_inquiry(self.inquiry)
        pdf = render_mvp_proposal_pdf(proposal)
        self.assertTrue(pdf.startswith(b'%PDF-'))
        self.assertGreater(len(pdf), 1024)

    def test_pdf_text_contains_no_em_dashes(self):
        # Mirrors the franchise / lesson PDF guard from pdf_desing.md §8.
        from unittest.mock import patch
        from apps.landing.mvp_proposal_service import generate_mvp_proposal_for_inquiry
        from apps.landing.mvp_proposal_pdf import render_mvp_proposal_pdf
        try:
            from pypdf import PdfReader
        except ImportError:
            self.skipTest('pypdf not installed; skipping em-dash content check')
        import io
        with patch(
            'apps.landing.mvp_proposal_service._query_gemini',
            side_effect=RuntimeError('forced-failure'),
        ):
            proposal = generate_mvp_proposal_for_inquiry(self.inquiry)
        reader = PdfReader(io.BytesIO(render_mvp_proposal_pdf(proposal)))
        text = '\n'.join(p.extract_text() or '' for p in reader.pages)
        self.assertNotIn('—', text)

    def test_send_email_attaches_pdf_and_marks_inquiry_handled(self):
        # End-to-end: admin clicks "Confirmar y enviar" — email goes out + handled flips.
        from unittest.mock import patch
        from django.contrib.auth.models import User
        from django.core import mail
        from apps.landing.mvp_proposal_service import generate_mvp_proposal_for_inquiry

        admin = User.objects.create_superuser(
            username='admin', email='admin@yocode.mx', password='x',
        )
        with patch(
            'apps.landing.mvp_proposal_service._query_gemini',
            side_effect=RuntimeError('forced-failure'),
        ):
            proposal = generate_mvp_proposal_for_inquiry(self.inquiry)
        self.client.force_login(admin)

        url_preview = reverse('administration:mvp_send_proposal',
                              kwargs={'pk': self.inquiry.pk, 'proposal_pk': proposal.pk})
        r = self.client.get(url_preview)
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, self.inquiry.email)
        self.assertContains(r, proposal.title)

        mail.outbox = []
        r = self.client.post(url_preview, {'custom_message': 'Bienvenido Carlos'})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(len(mail.outbox), 1)
        msg = mail.outbox[0]
        self.assertIn(self.inquiry.email, msg.to)
        # `msg.attachments` contains a mix of (filename, content, mimetype) tuples
        # for explicit attachments and MIMEPart objects for inline parts (logo).
        # Filter to tuple-style attachments to find our PDF.
        tuple_attachments = [a for a in msg.attachments if isinstance(a, tuple)]
        attached_filenames = [a[0] for a in tuple_attachments]
        self.assertTrue(any('mvp-propuesta.pdf' in f for f in attached_filenames),
                        f'Expected PDF attachment, got {attached_filenames!r}')
        self.inquiry.refresh_from_db()
        self.assertTrue(self.inquiry.handled)

    def test_admin_detail_page_shows_generate_proposal_cta(self):
        from django.contrib.auth.models import User
        admin = User.objects.create_superuser(
            username='admin', email='admin@yocode.mx', password='x',
        )
        self.client.force_login(admin)
        r = self.client.get(reverse('administration:mvp_detail', kwargs={'pk': self.inquiry.pk}))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Generar propuesta con IA')
        self.assertContains(r, 'Propuesta de Prototipo con IA')

    def test_admin_list_page_has_ver_detalle_link_to_each_inquiry(self):
        """v3.58: regression guard for bugs.md — the MVP list table MUST
        expose a 'Ver detalle' link that takes the admin to the detail
        page (where the AI proposal generation lives). Without this link
        the admin can't reach the proposal generator from the list view.
        """
        from django.contrib.auth.models import User
        admin = User.objects.create_superuser(
            username='admin', email='admin@yocode.mx', password='x',
        )
        self.client.force_login(admin)
        r = self.client.get(reverse('administration:mvp_list'))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Ver detalle')
        detail_url = reverse('administration:mvp_detail', kwargs={'pk': self.inquiry.pk})
        self.assertContains(r, f'href="{detail_url}"')
        # Acciones column header from the franchise-mirroring table structure.
        self.assertContains(r, 'Acciones')

    def test_admin_list_page_with_proposal_count_increments_after_generation(self):
        """v3.58: 'Con propuesta' stat card mirrors the franchise list."""
        from unittest.mock import patch
        from django.contrib.auth.models import User
        from apps.landing.mvp_proposal_service import generate_mvp_proposal_for_inquiry

        admin = User.objects.create_superuser(
            username='admin', email='admin@yocode.mx', password='x',
        )
        self.client.force_login(admin)

        r = self.client.get(reverse('administration:mvp_list'))
        self.assertEqual(r.context['with_proposal_count'], 0)
        self.assertContains(r, 'Con propuesta')

        with patch(
            'apps.landing.mvp_proposal_service._query_gemini',
            side_effect=RuntimeError('forced-failure'),
        ):
            generate_mvp_proposal_for_inquiry(self.inquiry)

        r = self.client.get(reverse('administration:mvp_list'))
        self.assertEqual(r.context['with_proposal_count'], 1)


# =============================================================================
# v3.68 — "Mejorar / modificar propuesta con IA" refine flow
# -----------------------------------------------------------------------------
# Bugs 0 + 1: under each generated proposal on /administracion/mvps/<id>/ and
# /administracion/solicitudes/<id>/, the admin can write free-form
# instructions and Gemini produces a refined version. The refined version
# becomes a NEW proposal row (preserves history). Failures must not damage
# the existing proposal.
# =============================================================================

class MVPProposalRefineTest(TestCase):
    """v3.68: refine_mvp_proposal_for_inquiry() + AdminMVPRefineProposalView."""

    def setUp(self):
        from django.contrib.auth.models import User
        from django.test import Client
        from apps.landing.models import MVPInquiry
        from unittest.mock import patch
        from apps.landing.mvp_proposal_service import generate_mvp_proposal_for_inquiry
        self.client = Client()
        self.admin = User.objects.create_superuser('admin', 'a@a.com', 'pw')
        self.inquiry = MVPInquiry.objects.create(
            full_name='Carlos Founder',
            email='c@s.com',
            company='Acme',
            stage='validating',
            budget='5k_10k',
            timeline='1_3_meses',
            idea_summary='Mini CRM para vendedores ambulantes.',
        )
        # Seed one source proposal (fallback path so we don't hit Gemini)
        with patch(
            'apps.landing.mvp_proposal_service._query_gemini',
            side_effect=RuntimeError('forced-failure'),
        ):
            self.source = generate_mvp_proposal_for_inquiry(self.inquiry)

    def test_refine_creates_new_proposal_with_gemini_data(self):
        """The happy path: Gemini returns refined JSON, we persist a NEW row,
        and the source proposal remains untouched."""
        from unittest.mock import patch
        from apps.landing.mvp_proposal_service import refine_mvp_proposal_for_inquiry

        fake_refined = (
            {
                'title': 'Propuesta refinada Acme v2',
                'executive_summary': 'Resumen ajustado al feedback del admin.',
                'recommended_plan': 'validacion',
                'scope_items': ['A', 'B', 'C', 'D'],
                'timeline_weeks': 4,
                'timeline_milestones': [
                    {'week': '1', 'title': 'Diseño'},
                    {'week': '2', 'title': 'Build'},
                    {'week': '3', 'title': 'QA'},
                    {'week': '4', 'title': 'Launch'},
                ],
                'investment_notes': 'La inversión cubre setup + soporte inicial.',
                'next_steps': ['Agendar llamada', 'Confirmar alcance'],
            },
            '<raw gemini response>',
            'gemini-2.0-flash',
        )
        with patch(
            'apps.landing.mvp_proposal_service._query_gemini_refine',
            return_value=fake_refined,
        ):
            refined = refine_mvp_proposal_for_inquiry(
                proposal=self.source,
                instructions='Baja al plan Validación y resume el alcance.',
                refined_by=self.admin,
            )

        # NEW proposal row, distinct from the source
        self.assertNotEqual(refined.pk, self.source.pk)
        # Same inquiry parent
        self.assertEqual(refined.inquiry_id, self.inquiry.pk)
        # Refined content present
        self.assertEqual(refined.title, 'Propuesta refinada Acme v2')
        self.assertEqual(refined.recommended_plan, 'validacion')
        self.assertEqual(refined.gemini_model, 'gemini-2.0-flash')
        self.assertEqual(refined.generated_by, self.admin)
        # Source proposal still exists, unchanged
        self.source.refresh_from_db()
        self.assertNotEqual(self.source.title, refined.title)
        # Inquiry now has both proposals
        self.assertEqual(self.inquiry.proposals.count(), 2)

    def test_refine_raises_on_empty_instructions(self):
        from apps.landing.mvp_proposal_service import refine_mvp_proposal_for_inquiry
        with self.assertRaises(ValueError):
            refine_mvp_proposal_for_inquiry(
                proposal=self.source, instructions='   ', refined_by=self.admin,
            )

    def test_admin_view_refines_proposal_on_post(self):
        """POSTing to mvp_refine_proposal with instructions creates a new
        proposal and redirects back to the detail page."""
        from unittest.mock import patch
        self.client.force_login(self.admin)
        fake_refined = (
            {
                'title': 'Acme · versión más corta',
                'executive_summary': 'Plan reducido.',
                'recommended_plan': 'validacion',
                'scope_items': ['1', '2', '3', '4'],
                'timeline_weeks': 4,
                'timeline_milestones': [{'week': '1-4', 'title': 'Todo'}],
                'investment_notes': 'Cubre todo.',
                'next_steps': ['Agendar'],
            },
            '<raw>',
            'gemini-2.0-flash',
        )
        url = reverse(
            'administration:mvp_refine_proposal',
            kwargs={'pk': self.inquiry.pk, 'proposal_pk': self.source.pk},
        )
        with patch(
            'apps.landing.mvp_proposal_service._query_gemini_refine',
            return_value=fake_refined,
        ):
            r = self.client.post(url, {'instructions': 'Acorta el alcance.'})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(self.inquiry.proposals.count(), 2)

    def test_admin_view_rejects_empty_instructions(self):
        """Empty `instructions` redirects with an error and does NOT create a
        proposal."""
        self.client.force_login(self.admin)
        url = reverse(
            'administration:mvp_refine_proposal',
            kwargs={'pk': self.inquiry.pk, 'proposal_pk': self.source.pk},
        )
        r = self.client.post(url, {'instructions': '   '})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(self.inquiry.proposals.count(), 1)  # source only

    def test_admin_view_surfaces_error_on_gemini_failure(self):
        """If Gemini fails, the admin sees an error message and the source
        proposal is preserved."""
        from unittest.mock import patch
        self.client.force_login(self.admin)
        url = reverse(
            'administration:mvp_refine_proposal',
            kwargs={'pk': self.inquiry.pk, 'proposal_pk': self.source.pk},
        )
        with patch(
            'apps.landing.mvp_proposal_service._query_gemini_refine',
            side_effect=RuntimeError('gemini-down'),
        ):
            r = self.client.post(url, {'instructions': 'Cambia el tono.'})
        self.assertEqual(r.status_code, 302)
        # No new proposal created
        self.assertEqual(self.inquiry.proposals.count(), 1)

    def test_detail_page_renders_refine_form_under_each_proposal(self):
        """The mvp_detail page must include the `Mejorar / modificar con IA`
        widget pointing at the refine URL for the existing proposal."""
        self.client.force_login(self.admin)
        r = self.client.get(reverse('administration:mvp_detail', kwargs={'pk': self.inquiry.pk}))
        self.assertEqual(r.status_code, 200)
        body = r.content.decode()
        self.assertIn('Mejorar / modificar con IA', body)
        self.assertIn(
            reverse(
                'administration:mvp_refine_proposal',
                kwargs={'pk': self.inquiry.pk, 'proposal_pk': self.source.pk},
            ),
            body,
        )
        # The textarea name + label
        self.assertIn('name="instructions"', body)
        self.assertIn('¿Qué quieres cambiar?', body)


class FranchiseProposalRefineTest(TestCase):
    """v3.68: refine_proposal_for_inquiry() + AdminFranchiseRefineProposalView.
    Mirrors MVPProposalRefineTest."""

    def setUp(self):
        from django.contrib.auth.models import User
        from django.test import Client
        from apps.landing.models import FranchiseInquiry
        from unittest.mock import patch
        from apps.landing.proposal_service import generate_proposal_for_inquiry
        self.client = Client()
        self.admin = User.objects.create_superuser('admin', 'a@a.com', 'pw')
        self.inquiry = FranchiseInquiry.objects.create(
            full_name='Maria Lopez',
            email='m@u.com',
            organization='Universidad Ejemplo',
            plan_interest='crecimiento',
            organization_type='universidad',
            timeline='1_3_meses',
            message='Diplomado de IA para 2000 alumnos.',
        )
        with patch(
            'apps.landing.proposal_service._query_gemini',
            side_effect=RuntimeError('forced-failure'),
        ):
            self.source = generate_proposal_for_inquiry(self.inquiry)

    def test_refine_creates_new_franchise_proposal_with_gemini_data(self):
        from unittest.mock import patch
        from apps.landing.proposal_service import refine_proposal_for_inquiry
        fake_refined = (
            {
                'title': 'Propuesta refinada U. Ejemplo',
                'executive_summary': 'Resumen ajustado.',
                'recommended_plan': 'medida',
                'scope_items': ['A', 'B', 'C', 'D'],
                'timeline_weeks': 8,
                'timeline_milestones': [
                    {'week': '1-2', 'title': 'Diseño'},
                    {'week': '3-6', 'title': 'Build'},
                    {'week': '7', 'title': 'QA'},
                    {'week': '8', 'title': 'Launch'},
                ],
                'investment_notes': 'Cubre setup + monthly.',
                'next_steps': ['Agendar', 'Confirmar'],
            },
            '<raw>',
            'gemini-2.0-flash',
        )
        with patch(
            'apps.landing.proposal_service._query_gemini_refine',
            return_value=fake_refined,
        ):
            refined = refine_proposal_for_inquiry(
                proposal=self.source,
                instructions='Cambia el plan a Medida y agrega un módulo de SSO.',
                refined_by=self.admin,
            )
        self.assertNotEqual(refined.pk, self.source.pk)
        self.assertEqual(refined.recommended_plan, 'medida')
        self.assertEqual(refined.gemini_model, 'gemini-2.0-flash')
        self.assertEqual(self.inquiry.proposals.count(), 2)

    def test_admin_view_refines_franchise_proposal_on_post(self):
        from unittest.mock import patch
        self.client.force_login(self.admin)
        fake_refined = (
            {
                'title': 'U. Ejemplo · plan ajustado',
                'executive_summary': 'Plan ajustado al feedback.',
                'recommended_plan': 'crecimiento',
                'scope_items': ['1', '2', '3', '4'],
                'timeline_weeks': 6,
                'timeline_milestones': [{'week': '1-6', 'title': 'Todo'}],
                'investment_notes': 'Cubre todo.',
                'next_steps': ['Agendar'],
            },
            '<raw>',
            'gemini-2.0-flash',
        )
        url = reverse(
            'administration:franchise_refine_proposal',
            kwargs={'pk': self.inquiry.pk, 'proposal_pk': self.source.pk},
        )
        with patch(
            'apps.landing.proposal_service._query_gemini_refine',
            return_value=fake_refined,
        ):
            r = self.client.post(url, {'instructions': 'Resume el cronograma.'})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(self.inquiry.proposals.count(), 2)

    def test_franchise_detail_page_renders_refine_form_under_each_proposal(self):
        self.client.force_login(self.admin)
        r = self.client.get(reverse('administration:franchise_detail', kwargs={'pk': self.inquiry.pk}))
        self.assertEqual(r.status_code, 200)
        body = r.content.decode()
        self.assertIn('Mejorar / modificar con IA', body)
        self.assertIn(
            reverse(
                'administration:franchise_refine_proposal',
                kwargs={'pk': self.inquiry.pk, 'proposal_pk': self.source.pk},
            ),
            body,
        )
        self.assertIn('name="instructions"', body)
