"""
Tests for the Gemini Marketing Engine (apps.marketing).

Mirrors the testing conventions used by the franchise / MVP proposal generators:
patch `_query_gemini` to return a deterministic payload, and exercise the
fallback path by leaving GEMINI_API_KEY unset.
"""
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.urls import reverse

from .content_service import generate_marketing_asset, budget_status
from .event_service import generate_event_kit
from .models import EventKit, MarketingAsset, MarketingStudioConfig


def _fake_gemini_return(data=None, tokens=120):
    payload = data or {
        'title': 'Contadora automatiza facturas',
        'hook': 'Esto lo hice con IA en 10 minutos',
        'body': 'Escena 1: muestras el resultado\nEscena 2: el antes\nEscena 3: el cómo',
        'cta': 'Prueba gratis en yocode.mx',
        'hashtags': ['#YoCode', '#IA', '#Facturas'],
        'slides': [],
    }
    return payload, '{"raw": "..."}', 'gemini-2.0-flash', tokens


BASE_PARAMS = {
    'asset_type': 'tiktok_script',
    'business_line': 'course',
    'goal': 'trial_signup',
    'topic': 'una contadora automatiza sus facturas con IA',
    'content_pillar': 'build_in_public',
    'tone': 'energetico',
    'extra_instructions': '',
}


class MarketingServiceTests(TestCase):
    def test_generate_asset_returns_structured_payload(self):
        with patch('apps.marketing.content_service._query_gemini', return_value=_fake_gemini_return()):
            asset = generate_marketing_asset(BASE_PARAMS)
        self.assertIsInstance(asset, MarketingAsset)
        self.assertEqual(asset.gemini_model, 'gemini-2.0-flash')
        self.assertFalse(asset.used_fallback)
        self.assertTrue(asset.hook)
        self.assertTrue(asset.cta)
        self.assertIn('#YoCode', asset.hashtags)
        self.assertEqual(asset.tokens_used, 120)
        # Structured payload is persisted for the UI.
        self.assertIn('hook', asset.structured_payload)

    @override_settings(GEMINI_API_KEY='')
    def test_fallback_when_gemini_unavailable(self):
        # No API key -> _query_gemini raises -> deterministic fallback, no crash.
        asset = generate_marketing_asset(BASE_PARAMS)
        self.assertEqual(asset.gemini_model, 'fallback')
        self.assertTrue(asset.used_fallback)
        self.assertTrue(asset.body)
        self.assertTrue(asset.cta)

    def test_carousel_produces_slides(self):
        data = {
            'title': 'Carrusel de prueba',
            'hook': 'Portada',
            'body': '',
            'cta': 'Prueba gratis',
            'hashtags': ['#YoCode'],
            'slides': [
                {'headline': 'Lámina 1', 'body': 'uno'},
                {'headline': 'Lámina 2', 'body': 'dos'},
            ],
        }
        params = {**BASE_PARAMS, 'asset_type': 'ig_carousel'}
        with patch('apps.marketing.content_service._query_gemini', return_value=_fake_gemini_return(data)):
            asset = generate_marketing_asset(params)
        self.assertEqual(len(asset.structured_payload.get('slides')), 2)

    def test_no_em_dashes_in_generated_or_fallback_content(self):
        # Generated content with an em dash from the model must be sanitized.
        data = {
            'title': 'Prueba',
            'hook': 'Antes era difícil — ahora no',
            'body': 'Texto con — raya larga en el cuerpo',
            'cta': 'Prueba — gratis',
            'hashtags': ['#YoCode'],
            'slides': [],
        }
        with patch('apps.marketing.content_service._query_gemini', return_value=_fake_gemini_return(data)):
            asset = generate_marketing_asset(BASE_PARAMS)
        for field in (asset.hook, asset.body, asset.cta, asset.title, asset.hashtags):
            self.assertNotIn('—', field)
        # Fallback content is also clean.
        with override_settings(GEMINI_API_KEY=''):
            fb = generate_marketing_asset(BASE_PARAMS)
        for field in (fb.hook, fb.body, fb.cta):
            self.assertNotIn('—', field)


class MarketingBudgetTests(TestCase):
    def test_token_budget_status_tracks_usage(self):
        with patch('apps.marketing.content_service._query_gemini', return_value=_fake_gemini_return(tokens=500)):
            generate_marketing_asset(BASE_PARAMS)
        status = budget_status()
        self.assertEqual(status['tokens_today'], 500)
        self.assertEqual(status['generations_today'], 1)
        self.assertFalse(status['token_budget_reached'])

    def test_generation_limit_reached_flag(self):
        config = MarketingStudioConfig.get_config()
        config.daily_generation_limit = 1
        config.save()
        with patch('apps.marketing.content_service._query_gemini', return_value=_fake_gemini_return()):
            generate_marketing_asset(BASE_PARAMS)
        self.assertTrue(budget_status()['generation_limit_reached'])


class MarketingViewAccessTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(
            username='admin_mkt', email='admin@yocode.mx', password='pass12345',
        )
        self.regular = User.objects.create_user(
            username='regular_mkt', email='user@example.com', password='pass12345',
        )

    def test_studio_requires_admin(self):
        # Anonymous -> redirected to login.
        resp = self.client.get(reverse('marketing:studio'))
        self.assertEqual(resp.status_code, 302)
        # Regular user -> denied (redirected away from studio).
        self.client.force_login(self.regular)
        resp = self.client.get(reverse('marketing:studio'))
        self.assertEqual(resp.status_code, 302)
        self.assertNotIn('/estudio/', resp.url or '')

    def test_admin_can_open_studio(self):
        self.client.force_login(self.admin)
        resp = self.client.get(reverse('marketing:studio'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Estudio de Marketing')

    def test_generate_view_creates_asset_and_audit_log(self):
        from apps.administration.models import AdminAuditLog
        self.client.force_login(self.admin)
        before = AdminAuditLog.objects.count()
        with patch('apps.marketing.content_service._query_gemini', return_value=_fake_gemini_return()):
            resp = self.client.post(reverse('marketing:generate'), {
                'asset_type': 'tiktok_script',
                'business_line': 'course',
                'goal': 'trial_signup',
                'topic': 'automatizar facturas con IA',
                'content_pillar': 'build_in_public',
                'tone': 'energetico',
            })
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(MarketingAsset.objects.count(), 1)
        self.assertGreater(AdminAuditLog.objects.count(), before)

    def test_generate_requires_topic(self):
        self.client.force_login(self.admin)
        resp = self.client.post(reverse('marketing:generate'), {
            'asset_type': 'tiktok_script', 'business_line': 'course',
            'goal': 'trial_signup', 'topic': '   ',
        })
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(MarketingAsset.objects.count(), 0)

    def test_detail_and_regenerate(self):
        self.client.force_login(self.admin)
        with patch('apps.marketing.content_service._query_gemini', return_value=_fake_gemini_return()):
            asset = generate_marketing_asset(BASE_PARAMS, generated_by=self.admin)
            resp = self.client.get(reverse('marketing:asset_detail', kwargs={'pk': asset.pk}))
            self.assertEqual(resp.status_code, 200)
            self.assertContains(resp, asset.title)
            # Regenerate creates a new asset.
            resp = self.client.post(reverse('marketing:regenerate', kwargs={'pk': asset.pk}),
                                    {'extra_instructions': 'hazlo más corto'})
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(MarketingAsset.objects.count(), 2)

    def test_delete_asset(self):
        self.client.force_login(self.admin)
        with patch('apps.marketing.content_service._query_gemini', return_value=_fake_gemini_return()):
            asset = generate_marketing_asset(BASE_PARAMS, generated_by=self.admin)
        resp = self.client.post(reverse('marketing:delete_asset', kwargs={'pk': asset.pk}))
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(MarketingAsset.objects.count(), 0)

    def test_library_renders_with_nav_and_delete(self):
        # The unified studio sub-nav + per-card delete button render (v3.81).
        self.client.force_login(self.admin)
        with patch('apps.marketing.content_service._query_gemini', return_value=_fake_gemini_return()):
            generate_marketing_asset(BASE_PARAMS, generated_by=self.admin)
        resp = self.client.get(reverse('marketing:asset_list'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Eventos en vivo')   # sub-nav present
        self.assertContains(resp, 'Mis eventos')        # sub-nav present
        self.assertContains(resp, reverse('marketing:delete_asset', kwargs={'pk': 1}))


# --- Live-events generator ---

def _fake_event_return(data=None, tokens=300):
    payload = data or {
        'title': 'Taller YoCode: automatiza tu negocio',
        'summary': 'Un taller práctico para 5 a 10 personas.',
        'value_proposition': 'Sales con tu propia herramienta el mismo día.',
        'agenda': [{'time': '0:00', 'activity': 'Bienvenida'},
                   {'time': '0:15', 'activity': 'Demo en vivo'}],
        'demos': ['Una página web con IA', 'Un automatizador de Excel'],
        'audience_sources': ['Cámaras de comercio', 'Coworkings'],
        'invitations': {
            'linkedin_connection': 'Hola, te invito a un taller de IA.',
            'linkedin_post': 'Organizo un taller para 10 personas.',
            'instagram_dm': 'Hola! Taller de IA, te paso detalles?',
            'whatsapp': 'Te invito a un taller en vivo.',
            'email_subject': 'Te invito a un taller',
            'email_body': 'Hola, te invito a un taller de IA.',
        },
        'campaign_timeline': [{'when': '14 días antes', 'action': 'Publica el anuncio'}],
        'follow_up': 'Gracias por venir, aquí tu prueba gratis.',
        'logistics_checklist': ['Confirmar lugar', 'Probar internet'],
    }
    return payload, '{"raw": "..."}', 'gemini-2.0-flash', tokens


EVENT_PARAMS = {
    'event_format': 'presencial',
    'audience': 'emprendedores',
    'business_line': 'course',
    'goal': 'signups',
    'location': 'café en CDMX',
    'target_size': '5-10',
    'event_date': 'sábado 14 de junio',
    'topic': 'automatiza tu negocio con IA',
    'extra_instructions': '',
}


class EventKitServiceTests(TestCase):
    def test_generate_event_kit_structured(self):
        with patch('apps.marketing.event_service._query_gemini', return_value=_fake_event_return()):
            kit = generate_event_kit(EVENT_PARAMS)
        self.assertIsInstance(kit, EventKit)
        self.assertFalse(kit.used_fallback)
        self.assertTrue(kit.summary)
        self.assertEqual(len(kit.agenda), 2)
        self.assertIn('linkedin_post', kit.invitations)
        self.assertEqual(kit.tokens_used, 300)

    @override_settings(GEMINI_API_KEY='')
    def test_event_fallback_when_gemini_unavailable(self):
        kit = generate_event_kit(EVENT_PARAMS)
        self.assertEqual(kit.gemini_model, 'fallback')
        self.assertTrue(kit.invitations.get('whatsapp'))
        self.assertTrue(kit.agenda)

    def test_event_no_em_dashes(self):
        data = {
            'title': 'Taller — con raya',
            'summary': 'Texto — con raya larga',
            'value_proposition': 'Vale — la pena',
            'agenda': [{'time': '0:00', 'activity': 'Inicio — bienvenida'}],
            'demos': ['Demo — uno'],
            'audience_sources': ['Fuente — uno'],
            'invitations': {'whatsapp': 'Hola — ven', 'linkedin_post': 'Post — aquí'},
            'campaign_timeline': [{'when': 'hoy', 'action': 'Publica — algo'}],
            'follow_up': 'Gracias — vuelve',
            'logistics_checklist': ['Item — uno'],
        }
        with patch('apps.marketing.event_service._query_gemini', return_value=_fake_event_return(data)):
            kit = generate_event_kit(EVENT_PARAMS)
        blob = (kit.summary + kit.value_proposition + kit.follow_up
                + str(kit.agenda) + str(kit.invitations) + str(kit.demos))
        self.assertNotIn('—', blob)

    def test_event_counts_toward_shared_budget(self):
        with patch('apps.marketing.event_service._query_gemini', return_value=_fake_event_return(tokens=400)):
            generate_event_kit(EVENT_PARAMS)
        status = budget_status()
        self.assertEqual(status['tokens_today'], 400)
        self.assertEqual(status['generations_today'], 1)


class EventViewTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(
            username='admin_evt', email='admin2@yocode.mx', password='pass12345',
        )
        self.regular = User.objects.create_user(
            username='regular_evt', email='user2@example.com', password='pass12345',
        )

    def test_event_studio_requires_admin(self):
        resp = self.client.get(reverse('marketing:event_studio'))
        self.assertEqual(resp.status_code, 302)
        self.client.force_login(self.regular)
        resp = self.client.get(reverse('marketing:event_studio'))
        self.assertEqual(resp.status_code, 302)

    def test_admin_can_open_event_studio(self):
        self.client.force_login(self.admin)
        resp = self.client.get(reverse('marketing:event_studio'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Eventos en vivo')

    def test_generate_event_kit_view(self):
        from apps.administration.models import AdminAuditLog
        self.client.force_login(self.admin)
        before = AdminAuditLog.objects.count()
        with patch('apps.marketing.event_service._query_gemini', return_value=_fake_event_return()):
            resp = self.client.post(reverse('marketing:event_generate'), {
                'event_format': 'presencial', 'audience': 'emprendedores',
                'business_line': 'course', 'goal': 'signups',
                'location': 'CDMX', 'target_size': '5-10',
                'topic': 'automatiza con IA',
            })
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(EventKit.objects.count(), 1)
        self.assertGreater(AdminAuditLog.objects.count(), before)

    def test_event_detail_and_delete(self):
        self.client.force_login(self.admin)
        with patch('apps.marketing.event_service._query_gemini', return_value=_fake_event_return()):
            kit = generate_event_kit(EVENT_PARAMS, generated_by=self.admin)
        resp = self.client.get(reverse('marketing:event_detail', kwargs={'pk': kit.pk}))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, kit.title)
        resp = self.client.post(reverse('marketing:delete_event', kwargs={'pk': kit.pk}))
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(EventKit.objects.count(), 0)


# --- Sales PDF + social image generators (v3.81) ---

import tempfile as _tempfile  # noqa: E402
import shutil as _shutil  # noqa: E402

from apps.marketing.sales_service import generate_sales_sheet  # noqa: E402
from apps.marketing.image_service import generate_marketing_image, compose_image  # noqa: E402
from apps.marketing.models import SalesSheet as _SalesSheet, MarketingImage as _MarketingImage  # noqa: E402


def _fake_sales_return(tokens=200):
    data = {
        'headline': 'Crea tu propio software con IA',
        'subheadline': 'Sin programar, en español.',
        'intro': 'YoCode te enseña a construir herramientas con IA.',
        'value_props': [{'title': 'Sin programar', 'body': 'No necesitas ser técnico.'},
                        {'title': 'Mismo día', 'body': 'Sales con algo tuyo.'}],
        'key_points': ['14 lecciones', 'Tutor IA', 'Certificado'],
        'stats': [{'value': '$1,999', 'label': 'pago único'}, {'value': '15', 'label': 'lecciones'}],
        'cta': 'Empieza gratis en yocode.mx',
        'contact_line': 'yocode.mx',
    }
    return data, '{}', 'gemini-2.0-flash', tokens


class SalesSheetTests(TestCase):
    def test_generate_with_mocked_gemini(self):
        with patch('apps.marketing.sales_service._query_gemini', return_value=_fake_sales_return()):
            sheet = generate_sales_sheet({'focus': 'course'})
        self.assertIsInstance(sheet, _SalesSheet)
        self.assertFalse(sheet.used_fallback)
        self.assertEqual(len(sheet.value_props), 2)

    @override_settings(GEMINI_API_KEY='')
    def test_fallback(self):
        sheet = generate_sales_sheet({'focus': 'overview'})
        self.assertEqual(sheet.gemini_model, 'fallback')
        self.assertTrue(sheet.headline)

    def test_pdf_renders_valid_bytes_no_em_dash(self):
        from apps.marketing.sales_pdf import render_sales_sheet_pdf
        with patch('apps.marketing.sales_service._query_gemini', return_value=_fake_sales_return()):
            sheet = generate_sales_sheet({'focus': 'course'})
        pdf = render_sales_sheet_pdf(sheet)
        self.assertTrue(pdf.startswith(b'%PDF-'))
        self.assertGreater(len(pdf), 1024)
        # No em dash in the curated content that fed the generator (pdf_desing.md §9).
        blob = sheet.headline + sheet.intro + sheet.cta + str(sheet.value_props)
        self.assertNotIn('—', blob)

    def test_em_dash_sanitized(self):
        data, raw, model, tokens = _fake_sales_return()
        data['headline'] = 'Crea — software'
        data['intro'] = 'Texto — con raya'
        with patch('apps.marketing.sales_service._query_gemini', return_value=(data, raw, model, tokens)):
            sheet = generate_sales_sheet({'focus': 'course'})
        self.assertNotIn('—', sheet.headline + sheet.intro)


_IMG_MEDIA = _tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=_IMG_MEDIA)
class MarketingImageTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        _shutil.rmtree(_IMG_MEDIA, ignore_errors=True)

    @override_settings(GEMINI_API_KEY='')
    def test_composed_image_is_valid_png(self):
        # No API key -> copy fallback + Pillow composer; a real PNG is saved.
        image = generate_marketing_image({
            'purpose': 'cta', 'platform': 'ig_post', 'theme': 'brand',
            'topic': 'aprende a crear software con IA',
        })
        self.assertEqual(image.generation_source, 'composed')
        self.assertEqual((image.width, image.height), (1080, 1080))
        self.assertTrue(image.image)
        data = image.image.read()
        self.assertTrue(data.startswith(b'\x89PNG'))  # PNG magic
        self.assertTrue(image.headline)

    @override_settings(GEMINI_API_KEY='')
    def test_platform_dimensions(self):
        image = generate_marketing_image({
            'purpose': 'cta', 'platform': 'linkedin', 'theme': 'emerald',
            'topic': 'taller en vivo',
        })
        self.assertEqual((image.width, image.height), (1200, 627))

    def test_compose_image_function(self):
        img = compose_image({'platform': 'ig_story', 'theme': 'pink'},
                            {'headline': 'Hola', 'subtext': 'mundo', 'cta': 'Ya'})
        self.assertEqual(img.size, (1080, 1920))

    def test_all_themes_render(self):
        # v3.86: every expanded theme renders a valid square image.
        from apps.marketing.image_service import THEME_GRADIENTS
        from apps.marketing.models import IMAGE_THEMES
        copy = {'headline': '¡Crea con IA!', 'subtext': 'En español, tú puedes', 'cta': 'Empieza ya'}
        theme_keys = {k for k, _ in IMAGE_THEMES}
        # Every choice has a matching gradient.
        self.assertTrue(theme_keys.issubset(set(THEME_GRADIENTS)))
        for theme in theme_keys:
            img = compose_image({'platform': 'ig_post', 'theme': theme, 'style': 'orbs'}, copy)
            self.assertEqual(img.size, (1080, 1080))

    def test_all_styles_render(self):
        # v3.86: every decorative style renders without error.
        from apps.marketing.models import IMAGE_STYLES
        copy = {'headline': 'Construye con IA', 'subtext': 'Sin programar', 'cta': 'Prueba gratis'}
        for style, _ in IMAGE_STYLES:
            img = compose_image({'platform': 'ig_post', 'theme': 'accent', 'style': style}, copy)
            self.assertEqual(img.size, (1080, 1080))

    @override_settings(GEMINI_API_KEY='')
    def test_style_persisted(self):
        image = generate_marketing_image({
            'purpose': 'cta', 'platform': 'ig_post', 'theme': 'gold', 'style': 'diagonal',
            'topic': 'imagen dorada con estilo diagonal',
        })
        self.assertEqual(image.theme, 'gold')
        self.assertEqual(image.style, 'diagonal')
        self.assertTrue(image.image.read().startswith(b'\x89PNG'))

    def test_invalid_style_falls_back(self):
        # Unknown style must not crash; composer defaults to orbs.
        img = compose_image({'platform': 'ig_post', 'theme': 'brand', 'style': 'nope'},
                            {'headline': 'X', 'subtext': 'y', 'cta': 'z'})
        self.assertEqual(img.size, (1080, 1080))

    def test_font_supports_spanish_glyphs(self):
        # v3.83 fix: uses ReportLab's Vera TTF (full Spanish coverage), not the
        # default bitmap font that rendered accents/¡¿ as tofu boxes.
        from PIL import ImageFont
        from apps.marketing.image_service import _font
        f = _font(48, bold=True)
        self.assertIsInstance(f, ImageFont.FreeTypeFont)
        # Accented + inverted punctuation must render with real width.
        from PIL import Image, ImageDraw
        d = ImageDraw.Draw(Image.new('RGB', (10, 10)))
        self.assertGreater(d.textlength('¡Crea apps! ¿qué? áéíóúñ', font=f), 200)

    def test_logo_is_loaded(self):
        # v3.83: the brand logo is pasted onto the image.
        from apps.marketing.image_service import _logo_rgba
        logo = _logo_rgba()
        self.assertIsNotNone(logo)
        self.assertEqual(logo.mode, 'RGBA')

    @override_settings(GEMINI_API_KEY='')
    def test_composed_image_with_accents_no_error(self):
        image = generate_marketing_image({
            'purpose': 'cta', 'platform': 'ig_post', 'theme': 'brand',
            'topic': '¡Crea apps sin saber programar! ¿qué esperas tú?',
        })
        self.assertEqual(image.generation_source, 'composed')
        self.assertTrue(image.image.read().startswith(b'\x89PNG'))


class SalesImageViewTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(
            username='admin_si', email='admin_si@yocode.mx', password='pass12345')
        self.regular = User.objects.create_user(
            username='regular_si', email='user_si@example.com', password='pass12345')

    def test_studios_require_admin(self):
        for name in ('marketing:sales_studio', 'marketing:image_studio'):
            resp = self.client.get(reverse(name))
            self.assertEqual(resp.status_code, 302)
        self.client.force_login(self.regular)
        for name in ('marketing:sales_studio', 'marketing:image_studio'):
            resp = self.client.get(reverse(name))
            self.assertEqual(resp.status_code, 302)

    def test_admin_opens_studios(self):
        self.client.force_login(self.admin)
        r1 = self.client.get(reverse('marketing:sales_studio'))
        r2 = self.client.get(reverse('marketing:image_studio'))
        self.assertEqual(r1.status_code, 200)
        self.assertEqual(r2.status_code, 200)
        self.assertContains(r1, 'PDF de ventas')
        self.assertContains(r2, 'Imágenes')

    def test_sales_pdf_download(self):
        self.client.force_login(self.admin)
        with patch('apps.marketing.sales_service._query_gemini', return_value=_fake_sales_return()):
            sheet = generate_sales_sheet({'focus': 'course'}, generated_by=self.admin)
        resp = self.client.get(reverse('marketing:sales_pdf', kwargs={'pk': sheet.pk}))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp['Content-Type'], 'application/pdf')
        self.assertIn('no-store', resp['Cache-Control'])

    @override_settings(GEMINI_API_KEY='', MEDIA_ROOT=_tempfile.mkdtemp())
    def test_image_generate_and_download(self):
        from apps.administration.models import AdminAuditLog
        self.client.force_login(self.admin)
        before = AdminAuditLog.objects.count()
        resp = self.client.post(reverse('marketing:image_generate'), {
            'purpose': 'cta', 'platform': 'ig_post', 'theme': 'brand',
            'topic': 'crea software con IA'})
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(_MarketingImage.objects.count(), 1)
        self.assertGreater(AdminAuditLog.objects.count(), before)
        img = _MarketingImage.objects.first()
        dl = self.client.get(reverse('marketing:image_download', kwargs={'pk': img.pk}))
        self.assertEqual(dl.status_code, 200)
        self.assertEqual(dl['Content-Type'], 'image/png')


# --- Event invitation brochure PDF (v3.84) ---

from apps.marketing.event_pdf import render_event_brochure_pdf as _render_brochure  # noqa: E402


def _sample_kit(**over):
    data = dict(
        title='Taller YoCode: automatiza tu negocio con IA', event_format='presencial',
        audience='emprendedores', goal='signups', location='Café Central, CDMX',
        target_size='8', event_date='Sábado 14 de junio',
        value_proposition='Sales con tu propia herramienta el mismo día.',
        summary='Un taller práctico para 8 personas donde construyes algo real con IA.',
        agenda=[{'time': '0:00', 'activity': 'Bienvenida'},
                {'time': '0:15', 'activity': 'Demo en vivo'}],
        demos=['Una página web con IA', 'Un automatizador de Excel'],
    )
    data.update(over)
    return EventKit(**data)


class EventBrochurePDFTests(TestCase):
    def test_returns_valid_pdf_bytes(self):
        pdf = _render_brochure(_sample_kit())
        self.assertTrue(pdf.startswith(b'%PDF-'))
        self.assertGreater(len(pdf), 1024)

    def test_contains_expected_keywords(self):
        kit = _sample_kit()
        pdf = _render_brochure(kit)
        try:
            from pypdf import PdfReader
            import io as _io
            text = '\n'.join(p.extract_text() or '' for p in PdfReader(_io.BytesIO(pdf)).pages)
        except Exception:
            self.skipTest('pypdf not available')
        self.assertIn('Taller YoCode', text)
        self.assertIn('Agenda del evento', text)
        self.assertIn('Lo que vas a construir', text)
        # Header/footer brand mark present (pdf_desing.md §9.4).
        self.assertIn('yocode.mx', text.lower())

    def test_no_em_dashes(self):
        kit = _sample_kit(title='Taller — con raya', summary='Texto — con raya larga',
                          value_proposition='Vale — la pena')
        pdf = _render_brochure(kit)
        try:
            from pypdf import PdfReader
            import io as _io
            text = '\n'.join(p.extract_text() or '' for p in PdfReader(_io.BytesIO(pdf)).pages)
        except Exception:
            self.skipTest('pypdf not available')
        self.assertNotIn('—', text)

    def test_handles_empty_optional_fields(self):
        # No agenda / demos / location should not crash.
        kit = _sample_kit(agenda=[], demos=[], location='', event_date='', value_proposition='')
        pdf = _render_brochure(kit)
        self.assertTrue(pdf.startswith(b'%PDF-'))


class EventBrochureViewTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(
            username='admin_brochure', email='ab@yocode.mx', password='pass12345')
        self.regular = User.objects.create_user(
            username='reg_brochure', email='rb@example.com', password='pass12345')

    def _make_kit(self):
        with patch('apps.marketing.event_service._query_gemini', return_value=_fake_event_return()):
            return generate_event_kit(EVENT_PARAMS, generated_by=self.admin)

    def test_pdf_download_requires_admin(self):
        kit = self._make_kit()
        resp = self.client.get(reverse('marketing:event_pdf', kwargs={'pk': kit.pk}))
        self.assertEqual(resp.status_code, 302)
        self.client.force_login(self.regular)
        resp = self.client.get(reverse('marketing:event_pdf', kwargs={'pk': kit.pk}))
        self.assertEqual(resp.status_code, 302)

    def test_admin_downloads_pdf(self):
        kit = self._make_kit()
        self.client.force_login(self.admin)
        resp = self.client.get(reverse('marketing:event_pdf', kwargs={'pk': kit.pk}))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp['Content-Type'], 'application/pdf')
        self.assertIn('no-store', resp['Cache-Control'])
        self.assertTrue(resp.content.startswith(b'%PDF-'))

    def test_detail_page_shows_download_button(self):
        kit = self._make_kit()
        self.client.force_login(self.admin)
        resp = self.client.get(reverse('marketing:event_detail', kwargs={'pk': kit.pk}))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, reverse('marketing:event_pdf', kwargs={'pk': kit.pk}))


# --- Enhanced sales PDF (testimonials, who_for, guarantee) + social copy (v3.87) ---

from apps.marketing.sales_service import generate_sales_sheet, _real_testimonials  # noqa: E402
from apps.marketing.sales_pdf import render_sales_sheet_pdf  # noqa: E402
from apps.marketing.models import SalesSheet as _SS  # noqa: E402


def _sheet_with_testimonials(**over):
    data = dict(
        focus='course', headline='Crea tu propio software con IA',
        subheadline='Sin programar, en español.',
        intro='Con IA conviertes lo que sabes en herramientas reales.',
        value_props=[{'title': 'Sin programar', 'body': 'No necesitas ser técnico.'}],
        key_points=['14 lecciones', 'Tutor de IA'],
        who_for=['Dueños de negocio', 'Profesionales de oficina'],
        stats=[{'value': '$1,999', 'label': 'pago único'}],
        testimonials=[{'quote': 'Hice mi herramienta en una tarde.', 'author': 'María G.',
                       'role': 'Contadora', 'rating': 5}],
        guarantee='Garantía de 7 días: si no es para ti, te devolvemos tu dinero.',
        cta='Empieza en yocode.mx',
    )
    data.update(over)
    return _SS(**data)


class SalesSheetEnhancedPDFTests(TestCase):
    def _text(self, pdf):
        from pypdf import PdfReader
        import io as _io
        return '\n'.join(p.extract_text() or '' for p in PdfReader(_io.BytesIO(pdf)).pages)

    def test_pdf_includes_testimonials_who_for_guarantee(self):
        pdf = render_sales_sheet_pdf(_sheet_with_testimonials())
        self.assertTrue(pdf.startswith(b'%PDF-'))
        try:
            text = self._text(pdf)
        except Exception:
            self.skipTest('pypdf not available')
        self.assertIn('Lo que dicen', text)
        self.assertIn('María G', text)
        self.assertIn('5 de 5', text)
        self.assertIn('PARA QUI', text)        # PARA QUIÉN ES
        self.assertIn('GARANT', text)          # GARANTÍA

    def test_pdf_no_em_dashes_with_dirty_testimonial(self):
        sheet = _sheet_with_testimonials(
            testimonials=[{'quote': 'Texto — con raya y <b>etiqueta</b>', 'author': 'Ana — P.',
                           'role': 'Dueña', 'rating': 4}])
        pdf = render_sales_sheet_pdf(sheet)
        try:
            text = self._text(pdf)
        except Exception:
            self.skipTest('pypdf not available')
        self.assertNotIn('—', text)

    def test_pdf_without_testimonials_still_renders(self):
        sheet = _sheet_with_testimonials(testimonials=[], who_for=[], guarantee='')
        pdf = render_sales_sheet_pdf(sheet)
        self.assertTrue(pdf.startswith(b'%PDF-'))

    @override_settings(GEMINI_API_KEY='')
    def test_generate_snapshots_real_testimonials(self):
        from apps.landing.models import ContactMessage
        ContactMessage.objects.create(
            full_name='Carlos R.', email='c@example.com', subject='other',
            message='YoCode me cambió la forma de trabajar.', rating=5,
            is_testimonial=True, testimonial_excerpt='YoCode me cambió la forma de trabajar.',
            testimonial_role='Emprendedor',
        )
        sheet = generate_sales_sheet({'focus': 'course'})
        self.assertEqual(len(sheet.testimonials), 1)
        self.assertEqual(sheet.testimonials[0]['author'], 'Carlos R.')
        self.assertTrue(sheet.guarantee)  # course focus gets the default guarantee
        self.assertTrue(sheet.who_for)

    def test_real_testimonials_helper_empty_when_none(self):
        self.assertEqual(_real_testimonials(), [])


class SocialCopyPromptTests(TestCase):
    def test_prompt_includes_copywriting_guide(self):
        from apps.marketing.prompts import build_marketing_prompt, COPYWRITING_GUIDE
        prompt = build_marketing_prompt(
            asset_type='ig_caption', business_line='course', goal='trial_signup',
            topic='automatiza tus facturas', content_pillar='', tone='energetico',
            extra_instructions='', brand_system_prompt='MARCA')
        self.assertIn('GUÍA DE COPYWRITING', prompt)
        self.assertIn(COPYWRITING_GUIDE.split('\n')[0], prompt)
        # Engaging-copy principles are present.
        self.assertIn('2 segundos', prompt)
        self.assertIn('RESULTADO', prompt)

    def test_prompt_per_format_specs(self):
        from apps.marketing.prompts import build_marketing_prompt
        for at, marker in [('tiktok_script', 'TikTok'), ('ig_carousel', 'Carrusel'),
                           ('linkedin_post', 'LinkedIn')]:
            p = build_marketing_prompt(
                asset_type=at, business_line='course', goal='awareness', topic='x',
                content_pillar='', tone='energetico', extra_instructions='',
                brand_system_prompt='MARCA')
            self.assertIn(marker, p)
