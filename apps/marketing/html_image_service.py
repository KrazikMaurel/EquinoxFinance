"""
HTML/CSS marketing-image renderer — the in-platform image engine (free, self-hosted).

This is the high-quality tier of `generate_marketing_image`: it renders an
on-brand social image from a real HTML/CSS template, so text uses real fonts
(crisp, perfect Spanish accents: á é í ó ú ñ ¡ ¿) and the layout is designed,
not hand-drawn. No external SaaS, no API subscription, runs in-process.

Pipeline:  Django template -> HTML  -> PDF (WeasyPrint)  -> PNG (PyMuPDF/fitz).

Why this route: WeasyPrint dropped direct PNG export in v53 (Cairo -> pydyf), so
we render a single-page PDF sized to the exact pixel canvas and rasterize page 0
with PyMuPDF (pip-installable, no Ghostscript/Poppler system binary needed).

The punchy copy (headline / subtext / CTA) is still drafted by Gemini text via
`image_service._generate_copy` (with a deterministic fallback). Optionally a
text-free Gemini "Nano Banana" background can be layered behind the copy
(`params['use_ai_background']`), combining the AI agent with the template.

SAFE FALLBACK: `render_html_image()` returns PNG bytes on success, or **None** on
any problem (libraries missing, render error, disabled). The caller then falls
back to the Nano Banana full image, then the deterministic Pillow card, so the
feature never hard-fails.
"""
import base64
import io
import logging
import os

from django.conf import settings
from django.template.loader import render_to_string

from .image_service import (
    THEME_GRADIENTS, WARM_THEMES, ACCENT_RGB, SLATE_900_RGB, _vera_path,
)
from .models import IMAGE_PLATFORM_DIMS

logger = logging.getLogger(__name__)

FOOTER_TEXT = 'yocode.mx · Construye lo que sea con IA'


# --- small helpers -----------------------------------------------------------

def _hex(rgb):
    return '#%02x%02x%02x' % (int(rgb[0]), int(rgb[1]), int(rgb[2]))


def _file_uri(path):
    from pathlib import Path
    return Path(path).as_uri()


def _logo_data_uri():
    """Find the YoCode logo and return it as a base64 data URI (or None).
    Mirrors image_service._logo_rgba's search order."""
    candidates = ['logo-primary-2026-02-13.png', 'logo-primary.png', 'logo-primary-trans.png']
    roots = [os.path.join(str(settings.BASE_DIR), 'static', 'images'),
             os.path.join(str(settings.BASE_DIR), 'staticfiles', 'images')]
    for root in roots:
        for name in candidates:
            p = os.path.join(root, name)
            if os.path.exists(p):
                try:
                    with open(p, 'rb') as fh:
                        b64 = base64.b64encode(fh.read()).decode('ascii')
                    return f'data:image/png;base64,{b64}'
                except Exception:
                    continue
    return None


def _ai_background_data_uri(params, copy):
    """Optional: a TEXT-FREE Gemini background (Nano Banana) as a data URI.
    Only used when params['use_ai_background'] is truthy. Returns None on any
    issue (the gradient template still looks designed without it)."""
    if not params.get('use_ai_background'):
        return None
    try:
        from .image_service import _nano_banana
        bg_params = dict(params)
        bg_params['extra_instructions'] = (
            (params.get('extra_instructions') or '')
            + '. Fondo abstracto, SIN TEXTO, sin letras, solo imagen de fondo.'
        ).strip(' .')
        png = _nano_banana(bg_params, {'headline': '', 'subtext': '', 'cta': ''})
        if not png:
            return None
        return 'data:image/png;base64,' + base64.b64encode(png).decode('ascii')
    except Exception as exc:
        logger.info('AI background skipped: %s', exc)
        return None


def _head_px(text, scale):
    """Pick a headline size by length so short headlines are big and long ones
    still fit (CSS has no auto-shrink, so we precompute here like the Pillow path)."""
    n = len(text or '')
    if n <= 18:
        factor = 0.115
    elif n <= 30:
        factor = 0.092
    elif n <= 44:
        factor = 0.075
    else:
        factor = 0.062
    return max(int(scale * 0.05), int(scale * factor))


# --- context + render --------------------------------------------------------

def _build_context(params, copy):
    platform = params.get('platform', 'ig_post')
    w, h = IMAGE_PLATFORM_DIMS.get(platform, (1080, 1080))
    scale = min(w, h)
    theme = params.get('theme', 'brand')
    warm = theme in WARM_THEMES
    top, bottom = THEME_GRADIENTS.get(theme, THEME_GRADIENTS['brand'])

    head_px = _head_px(copy.get('headline', ''), scale)
    sub_px = max(int(head_px * 0.40), int(scale * 0.030))
    cta_px = int(scale * 0.042)
    foot_px = int(scale * 0.026)
    margin_px = int(w * 0.075)
    logo_h = int(h * 0.052)
    cta_py = int(cta_px * 0.55)

    # event / story compositions read better centered; sales/CTA feed reads left.
    align = 'center' if (params.get('purpose') == 'event' or platform == 'ig_story') else 'left'

    accent_hex = _hex(ACCENT_RGB)
    return {
        'w': w, 'h': h,
        'font_regular': _file_uri(_vera_path(bold=False)),
        'font_bold': _file_uri(_vera_path(bold=True)),
        'grad_top': _hex(top), 'grad_bottom': _hex(bottom),
        'accent_hex': accent_hex,
        'bar_hex': '#ffffff' if warm else accent_hex,
        'cta_bg': _hex(SLATE_900_RGB) if warm else accent_hex,
        'cta_fg': '#ffffff',
        'text_color': '#ffffff',
        'sub_color': 'rgba(236,241,252,0.96)',
        'foot_color': 'rgba(223,229,245,0.92)',
        'align': align,
        'logo_uri': _logo_data_uri(),
        'bg_uri': _ai_background_data_uri(params, copy),
        'headline': copy.get('headline', ''),
        'subtext': copy.get('subtext', ''),
        'cta': (copy.get('cta') or '').strip(),
        'footer': FOOTER_TEXT,
        # precomputed geometry
        'head_px': head_px, 'sub_px': sub_px, 'cta_px': cta_px, 'foot_px': foot_px,
        'margin_px': margin_px,
        'logo_h': logo_h,
        'chip_pad': int(logo_h * 0.34), 'chip_pad_x': int(logo_h * 0.5),
        'chip_radius': int(logo_h * 0.5),
        'content_top': int(h * 0.32),
        'shadow_px': max(1, int(head_px * 0.04)),
        'bar_h': max(3, int(scale * 0.012)),
        'bar_w_px': int(w * 0.16),
        'bar_my': int(h * 0.022),
        'sub_max': int(w * 0.80),
        'cta_py': cta_py, 'cta_px_pad': int(cta_px * 0.95),
        'cta_radius': int((cta_px + 2 * cta_py) / 2),
        'cta_bottom': int(h * 0.12),
        'foot_bottom': int(h * 0.05),
        'scrim_h': int(h * 0.30),
        'orb_off': int(w * 0.28),
    }


def _pdf_to_png(pdf_bytes, w, h):
    """Rasterize page 0 of a single-page PDF to exact (w, h) PNG bytes."""
    import fitz  # PyMuPDF
    from PIL import Image

    doc = fitz.open(stream=pdf_bytes, filetype='pdf')
    try:
        page = doc[0]
        zoom = w / page.rect.width if page.rect.width else 1.0
        pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
        raw = pix.tobytes('png')
    finally:
        doc.close()

    img = Image.open(io.BytesIO(raw)).convert('RGB')
    if img.size != (w, h):
        img = img.resize((w, h), Image.LANCZOS)
    out = io.BytesIO()
    img.save(out, 'PNG')
    return out.getvalue()


def render_html_image(params, copy):
    """Render an on-brand social image via HTML/CSS. Returns PNG bytes or None.

    NEVER raises — any failure logs and returns None so the caller falls back to
    Nano Banana, then the Pillow card.
    """
    if not getattr(settings, 'MARKETING_HTML_IMAGE_ENABLED', True):
        return None
    try:
        from weasyprint import HTML
    except Exception as exc:  # library/system deps missing -> fall back a tier
        logger.info('HTML image tier unavailable (WeasyPrint import failed): %s', exc)
        return None

    try:
        ctx = _build_context(params, copy)
        html = render_to_string('marketing/image_html/social_card.html', ctx)
        pdf_bytes = HTML(string=html, base_url=str(settings.BASE_DIR)).write_pdf()
        return _pdf_to_png(pdf_bytes, ctx['w'], ctx['h'])
    except Exception as exc:
        logger.warning('HTML image render failed, falling back: %s', exc)
        return None
