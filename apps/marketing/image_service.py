"""
Marketing image generator: an attention-grabbing social-media sales image.

`generate_marketing_image(params)` returns a persisted `MarketingImage` whose
`image` field holds a downloadable PNG. Two paths, both producing a clean,
on-brand PNG:

1. Gemini image ("Nano Banana", `gemini-2.5-flash-image-preview`) renders an
   illustrated image from a prompt. Used when available.
2. Deterministic Pillow composer: a branded gradient with the headline, support
   text and an attractive CTA pill. Always works (no network, no API key), so
   the feature never fails.

The punchy copy (headline / subtext / CTA) is drafted by Gemini text with a
deterministic fallback, so the image always carries a strong message.
"""
import io
import logging

from django.conf import settings
from django.core.files.base import ContentFile

from .content_service import _parse_gemini_json, _strip_em_dashes
from .models import (
    MarketingImage, MarketingStudioConfig, IMAGE_PLATFORM_DIMS,
)

logger = logging.getLogger(__name__)

NANO_BANANA_MODEL = getattr(settings, 'GEMINI_IMAGE_MODEL', 'gemini-2.5-flash-image-preview')

# Theme gradient (top RGB, bottom RGB) mirroring the site palette. Expanded in
# v3.86 with richer, more premium color pairs. The logo always sits on a dark
# "glass" chip (see _paste_logo), so the orange brand mark stays legible even on
# warm themes (it used to get lost on the flat-orange background).
THEME_GRADIENTS = {
    'brand': ((37, 99, 235), (30, 58, 138)),     # blue
    'ocean': ((14, 165, 233), (30, 58, 138)),    # cyan to navy
    'violet': ((124, 58, 237), (76, 29, 149)),   # violet
    'pink': ((219, 39, 119), (131, 24, 67)),     # rose
    'accent': ((249, 115, 22), (159, 18, 57)),   # sunset: orange to rose (modified)
    'gold': ((245, 158, 11), (124, 45, 18)),     # amber to burnt
    'emerald': ((5, 150, 105), (6, 78, 59)),     # green
    'teal': ((20, 184, 166), (15, 118, 110)),    # turquoise
    'graphite': ((51, 65, 85), (15, 23, 42)),    # slate
    'dark': ((15, 23, 42), (30, 58, 138)),       # midnight
}
# Warm themes need a dark (not orange) CTA pill so it does not blend in.
WARM_THEMES = {'accent', 'gold'}

ACCENT_RGB = (249, 115, 22)
SLATE_900_RGB = (15, 23, 42)
WHITE_RGB = (255, 255, 255)

# Decorative styles (mirrors models.IMAGE_STYLES).
IMAGE_STYLE_KEYS = ('orbs', 'spotlight', 'dots', 'diagonal')


# --- Copy generation (Gemini text + fallback) ---

def _build_copy_prompt(params):
    purpose_labels = {
        'sales': 'resaltar el valor de YoCode y motivar la compra',
        'cta': 'ganar atención con un llamado a la acción atractivo',
        'event': 'invitar a un taller o evento en vivo de YoCode',
    }
    purpose = purpose_labels.get(params.get('purpose'), purpose_labels['cta'])
    extra = params.get('extra_instructions', '')
    return f"""Eres el redactor de YoCode.mx, una plataforma en español que enseña a crear
software con IA sin programar. Escribe el texto para una imagen de redes sociales
cuyo objetivo es: {purpose}.

Tema o mensaje: {params['topic'].strip()}.
{f'Instrucciones: {extra}.' if extra else ''}

DEVUELVE SOLO un objeto JSON con EXACTAMENTE estos campos:
```json
{{
  "headline": "titular corto y potente (máximo 8 palabras)",
  "subtext": "una frase de apoyo (máximo 14 palabras)",
  "cta": "llamado a la acción muy corto (máximo 5 palabras)"
}}
```

REGLAS:
1. Responde SOLO con el JSON, sin texto antes ni después.
2. Español de México, informal (tú). NADA de em dashes (la raya larga).
3. El titular debe caber en una imagen: corto y de alto impacto.
"""


def _generate_copy(params):
    """Returns (copy_dict, model_name, tokens, used_fallback)."""
    api_key = getattr(settings, 'GEMINI_API_KEY', None)
    if api_key:
        try:
            from google import genai
            from google.genai import types
            config = MarketingStudioConfig.get_config()
            model_name = config.model_name or 'gemini-2.0-flash'
            client = genai.Client(api_key=api_key)
            resp = client.models.generate_content(
                model=model_name,
                contents=[types.Content(role='user', parts=[types.Part(text=_build_copy_prompt(params))])],
                config=types.GenerateContentConfig(
                    temperature=0.9, max_output_tokens=512, top_p=0.95, top_k=40),
            )
            data = _parse_gemini_json(resp.text or '')
            tokens = 0
            usage = getattr(resp, 'usage_metadata', None)
            if usage is not None:
                tokens = getattr(usage, 'total_token_count', 0) or 0
            return {
                'headline': _strip_em_dashes(data.get('headline', '') or ''),
                'subtext': _strip_em_dashes(data.get('subtext', '') or ''),
                'cta': _strip_em_dashes(data.get('cta', '') or ''),
            }, model_name, tokens, False
        except Exception as exc:
            logger.warning('Image copy generation failed, using fallback: %s', exc)

    topic = (params.get('topic') or 'Construye con IA').strip()
    return {
        'headline': topic[:60] if len(topic) <= 60 else 'Construye lo que sea con IA',
        'subtext': 'Sin saber programar. En español, paso a paso.',
        'cta': 'Empieza gratis',
    }, '', 0, True


# --- Pillow composer (deterministic, on-brand) ---

_FONT_CACHE = {}


def _vera_path(bold=False):
    """Path to ReportLab's bundled Bitstream Vera Sans (full Spanish glyph
    coverage: accents, ¡, ¿, ñ). ReportLab is always installed, so this font is
    guaranteed present and cross-platform: it fixes the broken-glyph (tofu)
    boxes that Pillow's default font produced for accented characters."""
    import os
    import reportlab
    fonts_dir = os.path.join(os.path.dirname(reportlab.__file__), 'fonts')
    return os.path.join(fonts_dir, 'VeraBd.ttf' if bold else 'Vera.ttf')


def _font(size, bold=False):
    from PIL import ImageFont
    key = (int(size), bool(bold))
    if key not in _FONT_CACHE:
        try:
            _FONT_CACHE[key] = ImageFont.truetype(_vera_path(bold), int(size))
        except Exception:
            try:
                _FONT_CACHE[key] = ImageFont.load_default(size=int(size))
            except TypeError:
                _FONT_CACHE[key] = ImageFont.load_default()
    return _FONT_CACHE[key]


def _logo_rgba():
    """Load the YoCode logo (transparent PNG). Returns a PIL RGBA image or None.
    Order matches bugs.md: logo-primary-2026-02-13.png then logo-primary.png."""
    import os
    from django.conf import settings
    from PIL import Image
    candidates = ['logo-primary-2026-02-13.png', 'logo-primary.png', 'logo-primary-trans.png']
    roots = [os.path.join(str(settings.BASE_DIR), 'static', 'images'),
             os.path.join(str(settings.BASE_DIR), 'staticfiles', 'images')]
    for root in roots:
        for name in candidates:
            p = os.path.join(root, name)
            if os.path.exists(p):
                try:
                    return Image.open(p).convert('RGBA')
                except Exception:
                    continue
    return None


def _wrap(draw, text, font, max_width):
    words = (text or '').split()
    lines, cur = [], ''
    for w in words:
        trial = (cur + ' ' + w).strip()
        if draw.textlength(trial, font=font) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def _fit_headline(draw, text, max_w, max_h, base_size, min_size):
    """Wrap + auto-shrink the headline so it fits both the width and the
    allotted height, so long headlines never overflow the card."""
    size = base_size
    while size > min_size:
        font = _font(size, bold=True)
        lines = _wrap(draw, text, font, max_w)
        widest = max((draw.textlength(ln, font=font) for ln in lines), default=0)
        gap = int(size * 0.16)
        block_h = len(lines) * size + max(0, len(lines) - 1) * gap
        if widest <= max_w and block_h <= max_h:
            return lines, font, size, gap
        size = int(size * 0.92)
    font = _font(min_size, bold=True)
    return _wrap(draw, text, font, max_w), font, min_size, int(min_size * 0.16)


def _paste_logo(base, margin, top_y, w, h):
    """Paste the YoCode logo onto a dark translucent "glass" chip so the orange
    brand mark stays legible on ANY theme (it used to vanish on orange). Returns
    the y just below the chip."""
    from PIL import Image, ImageDraw
    logo = _logo_rgba()
    if logo is None:
        ImageDraw.Draw(base).text((margin, top_y), 'YoCode.mx',
                                  font=_font(int(h * 0.034), bold=True), fill=WHITE_RGB)
        return top_y + int(h * 0.05)

    lw, lh = logo.size
    target_w = int(w * 0.30)
    target_h = max(1, int(target_w * lh / lw))
    logo = logo.resize((target_w, target_h))
    pad_x = int(target_h * 0.55)
    pad_y = int(target_h * 0.42)
    chip = (margin, top_y, margin + target_w + 2 * pad_x, top_y + target_h + 2 * pad_y)

    overlay = Image.new('RGBA', base.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    radius = int((chip[3] - chip[1]) * 0.30)
    od.rounded_rectangle(chip, radius=radius, fill=(15, 23, 42, 188),
                         outline=(255, 255, 255, 38), width=2)
    base.alpha_composite(overlay) if base.mode == 'RGBA' else base.paste(
        Image.alpha_composite(base.convert('RGBA'), overlay).convert('RGB'), (0, 0))
    base.paste(logo, (margin + pad_x, top_y + pad_y), logo)
    return chip[3]


def _decorate(base, w, h, style):
    """Layer a translucent decorative treatment over the gradient for a more
    elaborate, designed look. Cheap vector shapes only (no per-pixel work)."""
    from PIL import Image, ImageDraw
    overlay = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)

    if style == 'spotlight':
        # Soft concentric glow behind the headline area (upper third).
        cx, cy = int(w * 0.30), int(h * 0.40)
        for i, rr in enumerate((0.62, 0.48, 0.34, 0.22)):
            r = int(min(w, h) * rr)
            a = 10 + i * 6
            od.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, a))
    elif style == 'dots':
        # A tidy dot grid in the top-right and bottom-left, away from the copy.
        step = int(w * 0.058)
        dot = max(3, int(w * 0.007))
        for gx in range(int(w * 0.6), w, step):
            for gy in range(int(h * 0.04), int(h * 0.26), step):
                od.ellipse([gx, gy, gx + dot, gy + dot], fill=(255, 255, 255, 40))
        for gx in range(0, int(w * 0.4), step):
            for gy in range(int(h * 0.72), int(h * 0.94), step):
                od.ellipse([gx, gy, gx + dot, gy + dot], fill=(255, 255, 255, 26))
    elif style == 'diagonal':
        # A translucent diagonal band sweeping across the canvas.
        band = int(w * 0.36)
        od.polygon([(w * 0.55, 0), (w * 0.55 + band, 0), (w * 0.05 + band, h), (w * 0.05, h)],
                   fill=(255, 255, 255, 16))
        od.line([(w * 0.5, 0), (0, h)], fill=(255, 255, 255, 30), width=max(2, int(w * 0.004)))
    else:  # 'orbs' (default): soft brand orbs.
        od.ellipse([w * 0.55, -h * 0.12, w * 1.15, h * 0.42], fill=(255, 255, 255, 16))
        od.ellipse([-w * 0.18, h * 0.58, w * 0.35, h * 1.05], fill=(255, 255, 255, 12))

    return Image.alpha_composite(base.convert('RGBA'), overlay).convert('RGB')


def _bottom_scrim(base, w, h):
    """Dark transparent-to-solid gradient over the bottom band so the CTA pill
    and footer stay legible on lighter/warmer themes."""
    from PIL import Image, ImageDraw
    overlay = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    y0 = int(h * 0.72)
    for y in range(y0, h):
        t = (y - y0) / max(1, h - y0)
        od.line([(0, y), (w, y)], fill=(6, 10, 20, int(150 * t)))
    return Image.alpha_composite(base.convert('RGBA'), overlay).convert('RGB')


def compose_image(params, copy):
    """Compose a clean, professional branded PNG: logo + headline + subtext + CTA."""
    from PIL import Image, ImageDraw

    w, h = IMAGE_PLATFORM_DIMS.get(params.get('platform'), (1080, 1080))
    top, bottom = THEME_GRADIENTS.get(params.get('theme'), THEME_GRADIENTS['brand'])

    style = params.get('style')
    if style not in IMAGE_STYLE_KEYS:
        style = 'orbs'
    theme = params.get('theme')

    # Vertical gradient background (row-wise line draws: fast, C-level).
    base = Image.new('RGB', (w, h))
    grad = ImageDraw.Draw(base)
    for y in range(h):
        t = y / max(1, h - 1)
        r = int(top[0] + (bottom[0] - top[0]) * t)
        g = int(top[1] + (bottom[1] - top[1]) * t)
        b = int(top[2] + (bottom[2] - top[2]) * t)
        grad.line([(0, y), (w, y)], fill=(r, g, b))

    # Decorative style overlay + a dark bottom scrim for CTA/footer legibility.
    base = _decorate(base, w, h, style)
    base = _bottom_scrim(base, w, h)

    margin = int(w * 0.075)
    content_w = w - 2 * margin
    # Size text by the SHORTER side so tall (story) canvases don't oversize
    # horizontal text past the fixed width.
    scale = min(w, h)

    # Logo (top-left, on a dark glass chip so it pops on every theme).
    _paste_logo(base, margin, int(h * 0.07), w, h)
    draw = ImageDraw.Draw(base)

    # Headline (auto-fit width + height, bold, with a soft shadow for legibility).
    head_lines, head_font, head_size, head_gap = _fit_headline(
        draw, copy.get('headline', ''), content_w, int(h * 0.34),
        int(scale * 0.090), int(scale * 0.050))
    sub_size = int(head_size * 0.46)
    sub_font = _font(sub_size)
    sub_lines = _wrap(draw, copy.get('subtext', ''), sub_font, content_w)
    sub_gap = int(sub_size * 0.28)

    head_block = len(head_lines) * head_size + max(0, len(head_lines) - 1) * head_gap
    sub_block = len(sub_lines) * sub_size + max(0, len(sub_lines) - 1) * sub_gap
    total = head_block + int(h * 0.045) + sub_block
    y = max(int(h * 0.30), int(h * 0.46) - total // 2)

    shadow = max(1, int(head_size * 0.04))
    for line in head_lines:
        draw.text((margin + shadow, y + shadow), line, font=head_font, fill=(15, 23, 42))
        draw.text((margin, y), line, font=head_font, fill=WHITE_RGB)
        y += head_size + head_gap

    # Accent bar under the headline (white on warm themes so it stays visible).
    bar_color = WHITE_RGB if theme in WARM_THEMES else ACCENT_RGB
    bar_h = max(3, int(scale * 0.012))
    y += int(h * 0.012)
    draw.rounded_rectangle([margin, y, margin + int(w * 0.16), y + bar_h],
                           radius=bar_h // 2, fill=bar_color)
    y += bar_h + int(h * 0.022)

    for line in sub_lines:
        draw.text((margin, y), line, font=sub_font, fill=(236, 241, 252))
        y += sub_size + sub_gap

    # CTA pill near the bottom. Auto-shrink so the pill never exceeds the width.
    cta = (copy.get('cta') or '').strip()
    if cta:
        cta_size = int(scale * 0.044)
        min_cta = int(scale * 0.026)
        while cta_size > min_cta:
            cta_font = _font(cta_size, bold=True)
            pad_x = int(cta_size * 0.95)
            if draw.textlength(cta, font=cta_font) + 2 * pad_x <= content_w:
                break
            cta_size = int(cta_size * 0.92)
        cta_font = _font(cta_size, bold=True)
        pad_x, pad_y = int(cta_size * 0.95), int(cta_size * 0.55)
        pill_w = int(min(content_w, draw.textlength(cta, font=cta_font) + 2 * pad_x))
        pill_h = int(cta_size + 2 * pad_y)
        pill_x, pill_y = margin, int(h * 0.83)
        if theme in WARM_THEMES:
            # On orange/gold backgrounds an orange pill blends in: use dark slate.
            pill_fill, text_fill = SLATE_900_RGB, WHITE_RGB
        else:
            pill_fill, text_fill = ACCENT_RGB, WHITE_RGB
        draw.rounded_rectangle([pill_x, pill_y, pill_x + pill_w, pill_y + pill_h],
                               radius=pill_h // 2, fill=pill_fill)
        bb = draw.textbbox((0, 0), cta, font=cta_font)
        ty = pill_y + (pill_h - (bb[3] - bb[1])) // 2 - bb[1]
        draw.text((pill_x + pad_x, ty), cta, font=cta_font, fill=text_fill)

    # Footer. Shrink to fit width.
    foot_size = int(scale * 0.028)
    foot_text = 'yocode.mx · Construye lo que sea con IA'
    while foot_size > int(scale * 0.018):
        foot_font = _font(foot_size)
        if draw.textlength(foot_text, font=foot_font) <= content_w:
            break
        foot_size = int(foot_size * 0.94)
    draw.text((margin, int(h * 0.935)), foot_text, font=_font(foot_size),
              fill=(223, 229, 245))

    return base


# --- Nano Banana (Gemini image) ---

def _nano_banana(params, copy):
    """Try Gemini image generation. Returns PNG bytes or None."""
    api_key = getattr(settings, 'GEMINI_API_KEY', None)
    if not api_key:
        return None
    try:
        from google import genai
        from PIL import Image
        from PIL import ImageOps

        w, h = IMAGE_PLATFORM_DIMS.get(params.get('platform'), (1080, 1080))
        theme_words = {
            'brand': 'azul vibrante', 'ocean': 'cian a azul marino', 'violet': 'violeta intenso',
            'pink': 'rosa magenta', 'accent': 'atardecer naranja a rosa', 'gold': 'dorado cálido',
            'emerald': 'verde esmeralda', 'teal': 'turquesa', 'graphite': 'grafito elegante',
            'dark': 'azul noche oscuro',
        }
        style_words = {
            'orbs': 'con formas circulares suaves de fondo',
            'spotlight': 'con un reflector de luz detrás del texto',
            'dots': 'con un patrón sutil de puntos',
            'diagonal': 'con franjas diagonales dinámicas',
        }
        palette = theme_words.get(params.get('theme'), 'colores de marca')
        deco = style_words.get(params.get('style'), 'composición limpia')
        prompt = (
            "Crea una imagen vibrante y profesional para redes sociales de YoCode, "
            "una marca que enseña a crear software con IA sin programar. "
            f"Paleta de color: {palette}. Decoración: {deco}. "
            f"Mensaje principal: '{copy.get('headline', '')}'. "
            f"Texto de apoyo: '{copy.get('subtext', '')}'. "
            f"Llamado a la acción: '{copy.get('cta', '')}'. "
            "Estilo moderno, alto contraste, texto legible, deja espacio limpio "
            "arriba a la izquierda para un logo, composición tipo flyer de ventas premium."
        )
        client = genai.Client(api_key=api_key)
        resp = client.models.generate_content(model=NANO_BANANA_MODEL, contents=[prompt])
        data = None
        for cand in getattr(resp, 'candidates', None) or []:
            content = getattr(cand, 'content', None)
            for part in (getattr(content, 'parts', None) or []):
                inline = getattr(part, 'inline_data', None)
                if inline is not None and getattr(inline, 'data', None):
                    data = inline.data
                    break
            if data:
                break
        if not data:
            return None
        if isinstance(data, str):
            import base64
            data = base64.b64decode(data)
        img = Image.open(io.BytesIO(data)).convert('RGB')
        img = ImageOps.fit(img, (w, h), method=Image.LANCZOS)
        out = io.BytesIO()
        img.save(out, 'PNG')
        return out.getvalue()
    except Exception as exc:
        logger.warning('Nano Banana image generation unavailable, composing instead: %s', exc)
        return None


def generate_marketing_image(params, generated_by=None):
    """Top-level entry point. Returns a persisted MarketingImage with a PNG.

    Quality ladder (best first), each tier degrades safely to the next so the
    feature never hard-fails:
      1. HTML/CSS template (WeasyPrint) — designed layout, crisp real fonts.
      2. Nano Banana — Gemini full-image illustration.
      3. Pillow composer — deterministic on-brand card (no network, always works).
    """
    copy, model_name, tokens, _copy_fallback = _generate_copy(params)

    w, h = IMAGE_PLATFORM_DIMS.get(params.get('platform'), (1080, 1080))

    # Tier 1: HTML/CSS template (the primary in-platform engine).
    from .html_image_service import render_html_image
    html_bytes = render_html_image(params, copy)
    if html_bytes:
        png_bytes = html_bytes
        source = 'html'
        used_model = model_name
    elif (ai_bytes := _nano_banana(params, copy)):
        # Tier 2: Gemini full image.
        png_bytes = ai_bytes
        source = 'nano_banana'
        used_model = NANO_BANANA_MODEL
    else:
        # Tier 3: deterministic Pillow card.
        pil_img = compose_image(params, copy)
        buf = io.BytesIO()
        pil_img.save(buf, 'PNG')
        png_bytes = buf.getvalue()
        source = 'composed'
        used_model = model_name

    image = MarketingImage(
        purpose=params.get('purpose', 'cta'),
        platform=params.get('platform', 'ig_post'),
        theme=params.get('theme', 'brand'),
        style=params.get('style', 'orbs') if params.get('style') in IMAGE_STYLE_KEYS else 'orbs',
        topic=params.get('topic', '')[:300],
        extra_instructions=params.get('extra_instructions', '') or '',
        headline=copy.get('headline', '')[:200],
        subtext=copy.get('subtext', '')[:300],
        cta=copy.get('cta', '')[:120],
        width=w, height=h,
        generation_source=source,
        structured_payload=copy,
        generated_by=generated_by,
        gemini_model=used_model,
        tokens_used=tokens,
        status='ready',
    )
    fname = f"YoCodemx_Imagen_{image.purpose}_{image.platform}.png"
    image.image.save(fname, ContentFile(png_bytes), save=False)
    image.save()
    return image
