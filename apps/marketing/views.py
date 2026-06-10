"""
Marketing Studio views (super-user / admin only).

- StudioView          GET   the generator form (mobile-first).
- GenerateAssetView   POST  generate one asset from the form, then redirect to detail.
- AssetDetailView     GET   view one asset with copy-per-block + regenerate form.
- RegenerateView      POST  regenerate a fresh variation from an existing asset.
- AssetListView       GET   the asset library (filterable history).
- DeleteAssetView     POST  delete an asset.

Access: AdminRequiredMixin (super-user / staff / profile.is_admin). Generation is
additionally rate-limited and bounded by the daily generation + token budget in
MarketingStudioConfig, which is isolated from the AI tutor's budget.
"""
import logging

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View

from apps.core.mixins import AdminRequiredMixin
from apps.core.rate_limit import RateLimitMixin

from django.http import HttpResponse

from .content_service import budget_status, generate_marketing_asset
from .event_service import generate_event_kit
from .image_service import generate_marketing_image
from .sales_service import generate_sales_sheet
from .models import (
    ASSET_TYPES, BUSINESS_LINES, CONTENT_PILLARS, GOALS, TONES,
    EVENT_AUDIENCES, EVENT_FORMATS, EVENT_GOALS,
    SALES_FOCUS, IMAGE_PURPOSES, IMAGE_PLATFORMS, IMAGE_THEMES, IMAGE_STYLES,
    EventKit, MarketingAsset, MarketingStudioConfig,
    SalesSheet, MarketingImage,
)

logger = logging.getLogger(__name__)


def _audit(request, details):
    """Append-only audit row; never breaks the request on failure."""
    try:
        from apps.administration.models import AdminAuditLog
        AdminAuditLog.log(
            admin_user=request.user,
            action='audit_correction',
            target_user=None,
            details=details,
            ip_address=request.META.get('REMOTE_ADDR'),
        )
    except Exception as exc:  # pragma: no cover - audit must never break the flow
        logger.warning('Failed to write AdminAuditLog for marketing action: %s', exc)


def _form_choices():
    return {
        'asset_types': ASSET_TYPES,
        'business_lines': BUSINESS_LINES,
        'goals': GOALS,
        'content_pillars': CONTENT_PILLARS,
        'tones': TONES,
    }


def _clean_params(post):
    """Pull + validate the generation params from a POST dict."""
    valid = {
        'asset_type': {k for k, _ in ASSET_TYPES},
        'business_line': {k for k, _ in BUSINESS_LINES},
        'goal': {k for k, _ in GOALS},
        'content_pillar': {k for k, _ in CONTENT_PILLARS},
        'tone': {k for k, _ in TONES},
    }
    asset_type = post.get('asset_type', '')
    if asset_type not in valid['asset_type']:
        asset_type = 'ig_caption'
    business_line = post.get('business_line', '')
    if business_line not in valid['business_line']:
        business_line = 'course'
    goal = post.get('goal', '')
    if goal not in valid['goal']:
        goal = 'trial_signup'
    content_pillar = post.get('content_pillar', '')
    if content_pillar not in valid['content_pillar']:
        content_pillar = ''
    tone = post.get('tone', '')
    if tone not in valid['tone']:
        tone = 'energetico'
    return {
        'asset_type': asset_type,
        'business_line': business_line,
        'goal': goal,
        'topic': (post.get('topic') or '').strip()[:300],
        'content_pillar': content_pillar,
        'tone': tone,
        'extra_instructions': (post.get('extra_instructions') or '').strip()[:1000],
    }


class StudioView(AdminRequiredMixin, View):
    """The generator form."""

    def get(self, request):
        config = MarketingStudioConfig.get_config()
        context = {
            'active': 'marketing',
            'config': config,
            'budget': budget_status(),
            'recent_assets': MarketingAsset.objects.all()[:6],
            **_form_choices(),
        }
        return render(request, 'marketing/studio.html', context)


class GenerateAssetView(AdminRequiredMixin, RateLimitMixin, View):
    """POST: generate one asset and redirect to its detail page."""

    rate_limit_group = 'marketing_generate'
    rate_limit_max = 20
    rate_limit_window = 60

    def post(self, request):
        config = MarketingStudioConfig.get_config()
        if not config.is_enabled:
            messages.error(request, 'El Estudio de Marketing está deshabilitado.')
            return redirect('marketing:studio')

        params = _clean_params(request.POST)
        if not params['topic']:
            messages.error(request, 'Escribe el tema o la idea de la pieza antes de generar.')
            return redirect('marketing:studio')

        status = budget_status()
        if status['generation_limit_reached']:
            messages.error(
                request,
                'Alcanzaste el límite diario de generaciones. Vuelve mañana o súbelo en la configuración.',
            )
            return redirect('marketing:studio')
        if status['token_budget_reached']:
            messages.error(
                request,
                'Se agotó el presupuesto de tokens de marketing por hoy. El tutor IA no se ve afectado.',
            )
            return redirect('marketing:studio')

        try:
            asset = generate_marketing_asset(params, generated_by=request.user)
        except Exception as exc:
            logger.exception('Failed to generate marketing asset: %s', exc)
            messages.error(request, f'No se pudo generar la pieza: {exc}')
            return redirect('marketing:studio')

        if asset.used_fallback:
            messages.warning(
                request,
                'Pieza generada con plantilla de respaldo (Gemini no respondió). '
                'Revisa y ajusta antes de publicar.',
            )
        else:
            messages.success(
                request,
                f'Pieza generada con {asset.gemini_model}. Copia los bloques o regenera una variación.',
            )
        _audit(request, f'generated_marketing_asset asset_id={asset.id} type={asset.asset_type}')
        return redirect('marketing:asset_detail', pk=asset.pk)


class RegenerateView(AdminRequiredMixin, RateLimitMixin, View):
    """POST: regenerate a fresh variation from an existing asset's params.

    Optional `extra_instructions` from the form are appended so the user can
    nudge the new variation ("hazlo más corto"). Creates a NEW asset row.
    """

    rate_limit_group = 'marketing_generate'
    rate_limit_max = 20
    rate_limit_window = 60

    def post(self, request, pk):
        source = get_object_or_404(MarketingAsset, pk=pk)
        config = MarketingStudioConfig.get_config()
        if not config.is_enabled:
            messages.error(request, 'El Estudio de Marketing está deshabilitado.')
            return redirect('marketing:asset_detail', pk=source.pk)

        status = budget_status()
        if status['generation_limit_reached'] or status['token_budget_reached']:
            messages.error(request, 'Alcanzaste el presupuesto diario de marketing. Vuelve mañana.')
            return redirect('marketing:asset_detail', pk=source.pk)

        extra = (request.POST.get('extra_instructions') or '').strip()[:1000]
        combined = (source.extra_instructions + '\n' + extra).strip() if extra else source.extra_instructions
        params = {
            'asset_type': source.asset_type,
            'business_line': source.business_line,
            'goal': source.goal,
            'topic': source.topic,
            'content_pillar': source.content_pillar,
            'tone': source.tone,
            'extra_instructions': combined,
        }
        try:
            asset = generate_marketing_asset(params, generated_by=request.user)
        except Exception as exc:
            logger.exception('Failed to regenerate marketing asset: %s', exc)
            messages.error(request, f'No se pudo regenerar la pieza: {exc}')
            return redirect('marketing:asset_detail', pk=source.pk)

        if asset.used_fallback:
            messages.warning(request, 'Variación generada con plantilla de respaldo (Gemini no respondió).')
        else:
            messages.success(request, 'Nueva variación generada.')
        _audit(request, f'regenerated_marketing_asset from={source.id} new={asset.id}')
        return redirect('marketing:asset_detail', pk=asset.pk)


class AssetDetailView(AdminRequiredMixin, View):
    """View one asset with copy-per-block + a regenerate form."""

    def get(self, request, pk):
        asset = get_object_or_404(MarketingAsset, pk=pk)
        slides = asset.structured_payload.get('slides') or [] if isinstance(asset.structured_payload, dict) else []
        context = {
            'active': 'marketing',
            'asset': asset,
            'slides': slides,
            'budget': budget_status(),
        }
        return render(request, 'marketing/asset_detail.html', context)


class AssetListView(AdminRequiredMixin, View):
    """The asset library (filterable history)."""

    def get(self, request):
        assets = MarketingAsset.objects.all()
        f_type = request.GET.get('type', '')
        f_line = request.GET.get('line', '')
        if f_type in {k for k, _ in ASSET_TYPES}:
            assets = assets.filter(asset_type=f_type)
        if f_line in {k for k, _ in BUSINESS_LINES}:
            assets = assets.filter(business_line=f_line)
        context = {
            'active': 'marketing',
            'assets': assets[:100],
            'total': MarketingAsset.objects.count(),
            'filter_type': f_type,
            'filter_line': f_line,
            'budget': budget_status(),
            **_form_choices(),
        }
        return render(request, 'marketing/asset_list.html', context)


class DeleteAssetView(AdminRequiredMixin, View):
    """POST: delete an asset."""

    def post(self, request, pk):
        asset = get_object_or_404(MarketingAsset, pk=pk)
        asset_id = asset.id
        asset.delete()
        _audit(request, f'deleted_marketing_asset asset_id={asset_id}')
        messages.success(request, 'Pieza eliminada.')
        return redirect('marketing:asset_list')


# --- Live-events generator views ---

def _event_form_choices():
    return {
        'event_formats': EVENT_FORMATS,
        'event_audiences': EVENT_AUDIENCES,
        'event_goals': EVENT_GOALS,
        'business_lines': BUSINESS_LINES,
    }


def _clean_event_params(post):
    valid = {
        'event_format': {k for k, _ in EVENT_FORMATS},
        'audience': {k for k, _ in EVENT_AUDIENCES},
        'goal': {k for k, _ in EVENT_GOALS},
        'business_line': {k for k, _ in BUSINESS_LINES},
    }
    event_format = post.get('event_format', '')
    if event_format not in valid['event_format']:
        event_format = 'presencial'
    audience = post.get('audience', '')
    if audience not in valid['audience']:
        audience = 'emprendedores'
    goal = post.get('goal', '')
    if goal not in valid['goal']:
        goal = 'signups'
    business_line = post.get('business_line', '')
    if business_line not in valid['business_line']:
        business_line = 'course'
    return {
        'event_format': event_format,
        'audience': audience,
        'goal': goal,
        'business_line': business_line,
        'location': (post.get('location') or '').strip()[:200],
        'target_size': (post.get('target_size') or '').strip()[:60],
        'event_date': (post.get('event_date') or '').strip()[:120],
        'topic': (post.get('topic') or '').strip()[:300],
        'extra_instructions': (post.get('extra_instructions') or '').strip()[:1000],
    }


class EventStudioView(AdminRequiredMixin, View):
    """The live-event kit generator form."""

    def get(self, request):
        config = MarketingStudioConfig.get_config()
        context = {
            'active': 'marketing',
            'config': config,
            'budget': budget_status(),
            'recent_kits': EventKit.objects.all()[:6],
            **_event_form_choices(),
        }
        return render(request, 'marketing/event_studio.html', context)


class GenerateEventKitView(AdminRequiredMixin, RateLimitMixin, View):
    """POST: generate one event kit and redirect to its detail page."""

    rate_limit_group = 'marketing_generate'
    rate_limit_max = 20
    rate_limit_window = 60

    def post(self, request):
        config = MarketingStudioConfig.get_config()
        if not config.is_enabled:
            messages.error(request, 'El Estudio de Marketing está deshabilitado.')
            return redirect('marketing:event_studio')

        params = _clean_event_params(request.POST)
        if not params['topic']:
            messages.error(request, 'Escribe el tema o la idea del evento antes de generar.')
            return redirect('marketing:event_studio')

        status = budget_status()
        if status['generation_limit_reached'] or status['token_budget_reached']:
            messages.error(request, 'Alcanzaste el presupuesto diario de marketing. Vuelve mañana.')
            return redirect('marketing:event_studio')

        try:
            kit = generate_event_kit(params, generated_by=request.user)
        except Exception as exc:
            logger.exception('Failed to generate event kit: %s', exc)
            messages.error(request, f'No se pudo generar el kit del evento: {exc}')
            return redirect('marketing:event_studio')

        if kit.used_fallback:
            messages.warning(
                request,
                'Kit generado con plantilla de respaldo (Gemini no respondió). Revisa y ajusta antes de usarlo.',
            )
        else:
            messages.success(request, f'Kit del evento generado con {kit.gemini_model}.')
        _audit(request, f'generated_event_kit kit_id={kit.id}')
        return redirect('marketing:event_detail', pk=kit.pk)


class EventKitDetailView(AdminRequiredMixin, View):
    """View one event kit with copy-per-block."""

    def get(self, request, pk):
        kit = get_object_or_404(EventKit, pk=pk)
        context = {
            'active': 'marketing',
            'kit': kit,
            'invitations': kit.invitations or {},
        }
        return render(request, 'marketing/event_kit_detail.html', context)


class EventBrochurePDFView(AdminRequiredMixin, View):
    """Render + download an attendee-facing invitation brochure PDF for an event."""

    def get(self, request, pk):
        from .event_pdf import render_event_brochure_pdf
        kit = get_object_or_404(EventKit, pk=pk)
        pdf_bytes = render_event_brochure_pdf(kit)
        resp = HttpResponse(pdf_bytes, content_type='application/pdf')
        resp['Content-Disposition'] = f'attachment; filename="YoCodemx_Evento_{kit.pk:02d}_Invitacion.pdf"'
        resp['Cache-Control'] = 'private, max-age=0, no-store'
        _audit(request, f'downloaded_event_brochure kit_id={kit.id}')
        return resp


class EventKitListView(AdminRequiredMixin, View):
    """The event-kit library."""

    def get(self, request):
        context = {
            'active': 'marketing',
            'kits': EventKit.objects.all()[:100],
            'total': EventKit.objects.count(),
            'budget': budget_status(),
        }
        return render(request, 'marketing/event_kit_list.html', context)


class DeleteEventKitView(AdminRequiredMixin, View):
    """POST: delete an event kit."""

    def post(self, request, pk):
        kit = get_object_or_404(EventKit, pk=pk)
        kit_id = kit.id
        kit.delete()
        _audit(request, f'deleted_event_kit kit_id={kit_id}')
        messages.success(request, 'Kit de evento eliminado.')
        return redirect('marketing:event_list')


# --- Sales-material generators: PDF one-pager + social image ---

def _budget_blocked(request, redirect_name):
    """Shared budget gate. Returns a redirect response if blocked, else None."""
    config = MarketingStudioConfig.get_config()
    if not config.is_enabled:
        messages.error(request, 'El Estudio de Marketing está deshabilitado.')
        return redirect(redirect_name)
    status = budget_status()
    if status['generation_limit_reached'] or status['token_budget_reached']:
        messages.error(request, 'Alcanzaste el presupuesto diario de marketing. Vuelve mañana.')
        return redirect(redirect_name)
    return None


class SalesStudioView(AdminRequiredMixin, View):
    """The sales-PDF generator form + recent sheets."""

    def get(self, request):
        context = {
            'active': 'marketing',
            'config': MarketingStudioConfig.get_config(),
            'budget': budget_status(),
            'sales_focus': SALES_FOCUS,
            'recent_sheets': SalesSheet.objects.all()[:8],
        }
        return render(request, 'marketing/sales_studio.html', context)


class GenerateSalesSheetView(AdminRequiredMixin, RateLimitMixin, View):
    rate_limit_group = 'marketing_generate'
    rate_limit_max = 20
    rate_limit_window = 60

    def post(self, request):
        blocked = _budget_blocked(request, 'marketing:sales_studio')
        if blocked:
            return blocked
        valid_focus = {k for k, _ in SALES_FOCUS}
        focus = request.POST.get('focus', '')
        if focus not in valid_focus:
            focus = 'overview'
        topic = (request.POST.get('topic') or '').strip()
        params = {
            'focus': focus,
            'audience': (request.POST.get('audience') or '').strip()[:200],
            'topic': topic[:300],
        }
        try:
            sheet = generate_sales_sheet(params, generated_by=request.user)
        except Exception as exc:
            logger.exception('Failed to generate sales sheet: %s', exc)
            messages.error(request, f'No se pudo generar la hoja de ventas: {exc}')
            return redirect('marketing:sales_studio')
        if sheet.used_fallback:
            messages.warning(request, 'Hoja generada con plantilla de respaldo (Gemini no respondió).')
        else:
            messages.success(request, f'Hoja de ventas generada con {sheet.gemini_model}.')
        _audit(request, f'generated_sales_sheet sheet_id={sheet.id}')
        return redirect('marketing:sales_detail', pk=sheet.pk)


class SalesSheetDetailView(AdminRequiredMixin, View):
    def get(self, request, pk):
        sheet = get_object_or_404(SalesSheet, pk=pk)
        return render(request, 'marketing/sales_sheet_detail.html',
                      {'active': 'marketing', 'sheet': sheet})


class SalesSheetPDFView(AdminRequiredMixin, View):
    """Render + download the sales sheet as a branded PDF."""

    def get(self, request, pk):
        from .sales_pdf import render_sales_sheet_pdf
        sheet = get_object_or_404(SalesSheet, pk=pk)
        pdf_bytes = render_sales_sheet_pdf(sheet)
        resp = HttpResponse(pdf_bytes, content_type='application/pdf')
        resp['Content-Disposition'] = f'attachment; filename="YoCodemx_Ventas_{sheet.pk:02d}.pdf"'
        resp['Cache-Control'] = 'private, max-age=0, no-store'
        return resp


class DeleteSalesSheetView(AdminRequiredMixin, View):
    def post(self, request, pk):
        sheet = get_object_or_404(SalesSheet, pk=pk)
        sheet_id = sheet.id
        sheet.delete()
        _audit(request, f'deleted_sales_sheet sheet_id={sheet_id}')
        messages.success(request, 'Hoja de ventas eliminada.')
        return redirect('marketing:sales_studio')


class ImageStudioView(AdminRequiredMixin, View):
    """The social-image generator form + recent images."""

    def get(self, request):
        context = {
            'active': 'marketing',
            'config': MarketingStudioConfig.get_config(),
            'budget': budget_status(),
            'image_purposes': IMAGE_PURPOSES,
            'image_platforms': IMAGE_PLATFORMS,
            'image_themes': IMAGE_THEMES,
            'image_styles': IMAGE_STYLES,
            'recent_images': MarketingImage.objects.all()[:9],
        }
        return render(request, 'marketing/image_studio.html', context)


class GenerateImageView(AdminRequiredMixin, RateLimitMixin, View):
    rate_limit_group = 'marketing_generate'
    rate_limit_max = 20
    rate_limit_window = 60

    def post(self, request):
        blocked = _budget_blocked(request, 'marketing:image_studio')
        if blocked:
            return blocked
        topic = (request.POST.get('topic') or '').strip()
        if not topic:
            messages.error(request, 'Escribe el tema o mensaje de la imagen antes de generar.')
            return redirect('marketing:image_studio')

        def _pick(value, choices, default):
            return value if value in {k for k, _ in choices} else default

        params = {
            'purpose': _pick(request.POST.get('purpose'), IMAGE_PURPOSES, 'cta'),
            'platform': _pick(request.POST.get('platform'), IMAGE_PLATFORMS, 'ig_post'),
            'theme': _pick(request.POST.get('theme'), IMAGE_THEMES, 'brand'),
            'style': _pick(request.POST.get('style'), IMAGE_STYLES, 'orbs'),
            'topic': topic[:300],
            'extra_instructions': (request.POST.get('extra_instructions') or '').strip()[:1000],
            # Optional: layer a text-free Gemini background behind the HTML template.
            'use_ai_background': request.POST.get('use_ai_background') in ('1', 'on', 'true'),
        }
        try:
            image = generate_marketing_image(params, generated_by=request.user)
        except Exception as exc:
            logger.exception('Failed to generate marketing image: %s', exc)
            messages.error(request, f'No se pudo generar la imagen: {exc}')
            return redirect('marketing:image_studio')

        if image.generation_source == 'html':
            messages.success(request, 'Imagen creada con el motor de marca, lista para descargar.')
        elif image.used_ai_image:
            messages.success(request, 'Imagen generada con IA (Nano Banana).')
        else:
            messages.success(request, 'Imagen generada con la plantilla de marca, lista para descargar.')
        _audit(request, f'generated_marketing_image image_id={image.id} source={image.generation_source}')
        return redirect('marketing:image_detail', pk=image.pk)


class ImageDetailView(AdminRequiredMixin, View):
    def get(self, request, pk):
        image = get_object_or_404(MarketingImage, pk=pk)
        return render(request, 'marketing/image_detail.html',
                      {'active': 'marketing', 'image': image})


class ImageDownloadView(AdminRequiredMixin, View):
    """Force-download the saved PNG."""

    def get(self, request, pk):
        image = get_object_or_404(MarketingImage, pk=pk)
        if not image.image:
            messages.error(request, 'La imagen no está disponible.')
            return redirect('marketing:image_detail', pk=image.pk)
        resp = HttpResponse(image.image.read(), content_type='image/png')
        resp['Content-Disposition'] = f'attachment; filename="YoCodemx_Imagen_{image.pk:02d}.png"'
        resp['Cache-Control'] = 'private, max-age=0, no-store'
        return resp


class DeleteImageView(AdminRequiredMixin, View):
    def post(self, request, pk):
        image = get_object_or_404(MarketingImage, pk=pk)
        image_id = image.id
        image.image.delete(save=False)
        image.delete()
        _audit(request, f'deleted_marketing_image image_id={image_id}')
        messages.success(request, 'Imagen eliminada.')
        return redirect('marketing:image_studio')
