"""
Certificate PDF Generator using ReportLab.

v3.28 redesign:
- More professional palette: brand-blue + slate-900 + a refined gold accent
  (instead of the previous orange highlights that felt consumer-ish).
- Times-Bold serif for the recipient name (formal, award-like) while body
  text stays Helvetica (matches the site's sans-serif).
- Cleaner double border with thinner inner rule + gold accent corner ticks.
- Subtitle wording rewritten to mention current platform state and the
  course title in full.
- "100%" callout switched from loud orange to deep brand-blue with gold
  ring; the verification seal stays green for trust signaling.
"""
import io
import os
from datetime import datetime
from django.conf import settings
from PIL import Image
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import inch, cm, mm
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader


# Equinox Finance Brand Colors (matching design_rules.md)
# Brand Blue
BRAND_50 = colors.Color(0.937, 0.965, 1.0)         # #eff6ff
BRAND_100 = colors.Color(0.859, 0.910, 0.996)      # #dbeafe
BRAND_500 = colors.Color(0.231, 0.510, 0.965)      # #3b82f6
BRAND_600 = colors.Color(0.145, 0.388, 0.922)      # #2563eb
BRAND_700 = colors.Color(0.114, 0.306, 0.847)      # #1d4ed8
BRAND_800 = colors.Color(0.118, 0.251, 0.686)      # #1e40af
BRAND_900 = colors.Color(0.118, 0.227, 0.541)      # #1e3a8a

# v3.28: Gold accent (refined, professional, replaces the orange-heavy
# treatment of the previous version). Sourced from the Tailwind "amber-500"
# family but slightly desaturated so it reads as gilded rather than candy.
GOLD = colors.Color(0.722, 0.557, 0.157)            # #b88e28 (refined gold)
GOLD_LIGHT = colors.Color(0.875, 0.745, 0.345)      # #dfbe58 (lighter accent)
GOLD_PALE = colors.Color(0.984, 0.949, 0.835)       # #fbf2d5 (very pale tint)

# Slate (Neutrals)
SLATE_50 = colors.Color(0.973, 0.980, 0.988)       # #f8fafc
SLATE_100 = colors.Color(0.945, 0.961, 0.976)      # #f1f5f9
SLATE_200 = colors.Color(0.886, 0.910, 0.941)      # #e2e8f0
SLATE_300 = colors.Color(0.796, 0.835, 0.882)      # #cbd5e1
SLATE_400 = colors.Color(0.580, 0.639, 0.722)      # #94a3b8
SLATE_500 = colors.Color(0.392, 0.455, 0.545)      # #64748b
SLATE_600 = colors.Color(0.278, 0.337, 0.412)      # #475569
SLATE_700 = colors.Color(0.200, 0.255, 0.333)      # #334155
SLATE_800 = colors.Color(0.118, 0.161, 0.231)      # #1e293b
SLATE_900 = colors.Color(0.059, 0.090, 0.165)      # #0f172a

# Utility Colors
GREEN_400 = colors.Color(0.290, 0.733, 0.455)      # #4ade80
GREEN_500 = colors.Color(0.133, 0.769, 0.369)      # #22c55e
GREEN_600 = colors.Color(0.086, 0.639, 0.290)      # #16a34a

# Spanish month names
SPANISH_MONTHS = {
    1: 'Enero', 2: 'Febrero', 3: 'Marzo', 4: 'Abril',
    5: 'Mayo', 6: 'Junio', 7: 'Julio', 8: 'Agosto',
    9: 'Septiembre', 10: 'Octubre', 11: 'Noviembre', 12: 'Diciembre'
}


def format_date_spanish(dt):
    """Format a datetime object to Spanish date format: '15 de Febrero, 2026'"""
    day = dt.day
    month = SPANISH_MONTHS[dt.month]
    year = dt.year
    return f"{day} de {month}, {year}"


def draw_yocode_logo(c, x, y, width=200):
    """Draw the official Equinox Finance black logo from image file (top-left header).

    v3.35: removed the PIL composite-against-white step. The composite
    was originally added in v3.31 as defense against an alpha-rendering
    issue, but in v3.33 we found and fixed the *real* root cause —
    `draw_decorative_elements` was bleeding `/ca` graphics state into
    the image draw. With that fix in place, the white composite became
    pure overhead that produced a visible white rectangle around the
    new `yocodemx-black.png` asset (whose wider 7.6:1 aspect ratio means
    a lot of the source canvas is genuinely transparent — that
    transparency was being painted white). The user reported the white
    rectangle as "unprofessional" in v3.34.

    Fix: open the RGBA source, pre-resize with LANCZOS to a sensible
    embed size (1200 px wide), save as RGBA PNG (keeping the alpha
    channel intact), and hand to ReportLab with `mask='auto'` so the
    alpha is honored. Transparent pixels show the slate-50 certificate
    background; opaque pixels render solid black (the asset is already
    pure black; see `scripts/regenerate yocodemx-black.png`). The v3.33
    alpha-bleed defenses (saveState wrapper + explicit setFillAlpha) are
    preserved — `mask='auto'` for the image's *own* alpha is unrelated
    to the canvas-level `/ca` state those defenses protect.

    Default `width` 200 pt produces ~26 pt rendered height given the
    7.6:1 aspect ratio — visually balanced against the right-side
    header stack (CERTIFICADO OFICIAL badge + issue date).
    """
    logo_path = os.path.join(
        settings.BASE_DIR, 'static', 'images', 'yocodemx-black.png'
    )

    # v3.33: isolate graphics state — protects the logo from any
    # alpha/transform state set earlier in the canvas, AND prevents our
    # local state changes from leaking out.
    c.saveState()
    try:
        # v3.33: defensive alpha reset. Even if the caller didn't set
        # alpha, doing this explicitly removes any inherited /ca, /CA.
        c.setFillAlpha(1.0)
        c.setStrokeAlpha(1.0)

        if os.path.exists(logo_path):
            try:
                with Image.open(logo_path) as src:
                    src.load()
                    if src.mode != 'RGBA':
                        src = src.convert('RGBA')
                    # v3.35: preserve the alpha channel — no white
                    # composite. The LANCZOS resize maintains the
                    # transparency mask through the downsample so the
                    # antialiased edges blend smoothly against the
                    # slate-50 certificate background.
                    target_width_px = 1200
                    target_height_px = int(
                        round(target_width_px * src.size[1] / src.size[0])
                    )
                    src = src.resize(
                        (target_width_px, target_height_px),
                        Image.LANCZOS,
                    )
                    buf = io.BytesIO()
                    src.save(buf, format='PNG', optimize=True)
                    buf.seek(0)
                    logo = ImageReader(buf)
                img_width, img_height = logo.getSize()
                aspect_ratio = img_height / img_width
                height = width * aspect_ratio
                # v3.35: `mask='auto'` honors the image's own alpha
                # channel so the transparent areas show the underlying
                # certificate background instead of a white rectangle.
                # NOTE: this is the IMAGE's alpha (SMask in PDF), NOT the
                # canvas-level `/ca` graphics state — those are separate
                # mechanisms and the v3.33 `/ca` regression guards still
                # apply (see test_certificate_pdf_has_no_alpha_state_bleed).
                c.drawImage(
                    logo, x, y - height / 2,
                    width=width, height=height,
                    preserveAspectRatio=True, mask='auto',
                )
                return x + width + 20
            except Exception:
                pass

        # Fallback: text-based logo if image not found.
        c.setFont("Helvetica-Bold", 32)
        c.setFillColor(SLATE_900)
        c.drawString(x, y - 12, "Equinox Finance")
        return x + 120
    finally:
        c.restoreState()


def draw_ceo_signature(c, x, y):
    """Draw CEO signature section (right-bottom) with stylized signature."""
    line_width = 150
    c.setStrokeColor(SLATE_300)
    c.setLineWidth(1)
    c.line(x - line_width/2, y + 25, x + line_width/2, y + 25)

    # Stylized signature (cursive-like serif)
    c.setFont("Times-BoldItalic", 17)
    c.setFillColor(SLATE_900)
    c.drawCentredString(x, y + 35, "Carlos H. Olivares")

    # CEO Title
    c.setFont("Helvetica-Bold", 9)
    c.setFillColor(BRAND_700)
    c.drawCentredString(x, y + 8, "CEO & Fundador")

    # Company name
    c.setFont("Helvetica", 9)
    c.setFillColor(SLATE_500)
    c.drawCentredString(x, y - 5, "Equinox Finance")


def draw_decorative_elements(c, page_width, page_height):
    """Draw subtle decorative elements (refined corner halos).

    v3.33: rewritten to use SOLID pale colors instead of `Color(r, g, b, alpha)`.
    The previous implementation set the PDF `ca` graphics state to ~0.04 and
    that state bled into subsequent operations — most notably it made
    `c.drawImage` for the Equinox Finance logo render at ~4% opacity (a watermark
    ghost). Pre-computed pale tones (mixed against #f8fafc / SLATE_50 at
    the same intensity as the old alpha values) give the SAME visual
    result without touching the alpha graphics state.
    """
    # v3.33: saveState/restoreState as an extra safety net, in case
    # ReportLab internals still set any state we're not aware of.
    c.saveState()
    try:
        # Top-right halo: pale brand-blue. RGB chosen to match what
        # Color(0.145, 0.388, 0.922, 0.05) blended over SLATE_50 looked like.
        c.setFillColor(colors.Color(0.932, 0.951, 0.987))   # ~#eef2fc
        c.circle(page_width - 60, page_height - 40, 130, fill=1, stroke=0)

        # Bottom-left halo: pale gold/cream. Mirrors what
        # Color(0.722, 0.557, 0.157, 0.04) over SLATE_50 produced.
        c.setFillColor(colors.Color(0.969, 0.966, 0.941))   # ~#f7f6f0
        c.circle(80, 60, 120, fill=1, stroke=0)
    finally:
        c.restoreState()


def draw_elegant_border(c, page_width, page_height):
    """Draw an elegant double border with gold corner ticks (v3.28 polish)."""
    outer_margin = 22
    inner_margin = 32

    # Outer border: thin slate
    c.setStrokeColor(SLATE_300)
    c.setLineWidth(0.75)
    c.rect(outer_margin, outer_margin,
           page_width - 2*outer_margin, page_height - 2*outer_margin,
           fill=0, stroke=1)

    # Inner border: brand-blue
    c.setStrokeColor(BRAND_700)
    c.setLineWidth(1.5)
    c.rect(inner_margin, inner_margin,
           page_width - 2*inner_margin, page_height - 2*inner_margin,
           fill=0, stroke=1)

    # v3.28: Gold corner accents (L-shaped tick marks instead of solid squares)
    tick_len = 14
    tick_offset = inner_margin
    c.setStrokeColor(GOLD)
    c.setLineWidth(2.5)
    # Top-left corner
    c.line(tick_offset, page_height - tick_offset, tick_offset + tick_len, page_height - tick_offset)
    c.line(tick_offset, page_height - tick_offset, tick_offset, page_height - tick_offset - tick_len)
    # Top-right corner
    c.line(page_width - tick_offset, page_height - tick_offset, page_width - tick_offset - tick_len, page_height - tick_offset)
    c.line(page_width - tick_offset, page_height - tick_offset, page_width - tick_offset, page_height - tick_offset - tick_len)
    # Bottom-left corner
    c.line(tick_offset, tick_offset, tick_offset + tick_len, tick_offset)
    c.line(tick_offset, tick_offset, tick_offset, tick_offset + tick_len)
    # Bottom-right corner
    c.line(page_width - tick_offset, tick_offset, page_width - tick_offset - tick_len, tick_offset)
    c.line(page_width - tick_offset, tick_offset, page_width - tick_offset, tick_offset + tick_len)


def draw_badge(c, x, y, text, bg_color, text_color, font_size=9):
    """Draw a professional rounded badge."""
    c.setFont("Helvetica-Bold", font_size)
    text_width = c.stringWidth(text, "Helvetica-Bold", font_size)
    badge_width = text_width + 24
    badge_height = 24

    c.setFillColor(bg_color)
    c.setStrokeColor(BRAND_200) if False else c.setStrokeColor(BRAND_100)
    c.setLineWidth(1)
    c.roundRect(x - badge_width/2, y - badge_height/2,
                badge_width, badge_height, 12, fill=1, stroke=1)

    c.setFillColor(text_color)
    c.drawCentredString(x, y - 3, text)


def draw_verification_seal(c, x, y, size=55):
    """Draw a professional verification seal with checkmark."""
    # Outer ring
    c.setStrokeColor(GREEN_500)
    c.setLineWidth(3)
    c.circle(x, y, size/2, fill=0, stroke=1)

    # Inner filled circle
    c.setFillColor(GREEN_500)
    c.circle(x, y, size/2 - 6, fill=1, stroke=0)

    # White checkmark
    c.setStrokeColor(colors.white)
    c.setLineWidth(4)
    c.setLineCap(1)
    c.setLineJoin(1)

    check_size = size * 0.35
    c.line(x - check_size*0.6, y, x - check_size*0.1, y - check_size*0.5)
    c.line(x - check_size*0.1, y - check_size*0.5, x + check_size*0.6, y + check_size*0.4)


def draw_decorative_line(c, x1, y, x2, primary_color, accent_color):
    """Draw a decorative divider line with a gold accent segment."""
    # Main brand-blue line
    c.setStrokeColor(primary_color)
    c.setLineWidth(2)
    c.line(x1, y, x2, y)

    # Gold accent segment (centered) instead of left-bias orange
    accent_segment_width = 100
    mid = (x1 + x2) / 2
    c.setStrokeColor(accent_color)
    c.setLineWidth(2)
    c.line(mid - accent_segment_width/2, y - 4, mid + accent_segment_width/2, y - 4)

    # Single gold dot in the middle
    c.setFillColor(accent_color)
    c.circle(mid, y - 4, 2.5, fill=1, stroke=0)


def draw_completion_medallion(c, cx, cy, percentage_text="100%", radius=42):
    """v3.28: refined completion medallion replacing the loud orange %.

    Brand-blue circle with gold ring + white % text inside. Reads as a
    formal achievement medal rather than a marketing stat.
    """
    # Outer gold ring
    c.setStrokeColor(GOLD)
    c.setLineWidth(2.5)
    c.circle(cx, cy, radius, fill=0, stroke=1)

    # Inner brand-blue medallion
    c.setFillColor(BRAND_700)
    c.circle(cx, cy, radius - 6, fill=1, stroke=0)

    # White percentage text inside
    c.setFont("Helvetica-Bold", 26)
    c.setFillColor(colors.white)
    c.drawCentredString(cx, cy - 8, percentage_text)


def generate_certificate_pdf(certificate):
    """Generate a professional PDF certificate (v3.33 design refresh).

    Visual identity:
    - Slate-50 background with refined non-alpha corner halos (brand-blue + gold)
    - Double border with gold L-shaped corner ticks
    - Equinox Finance wordmark rendered SOLID BLACK at top-left (v3.33 bug fix)
    - Brand-blue header rule with a gold center accent
    - Times-Bold serif for the recipient name (formal)
    - Brand-blue medallion with gold ring for "100%"
    - Green verification seal (kept for trust)
    - Slate-900 + brand-700 for body text

    v3.33 changes:
    - Logo bleeding-alpha bug fixed (see `draw_yocode_logo` + `draw_decorative_elements`).
    - Draw order rearranged so the logo is the LAST element painted in the
      header band — guarantees it sits visually on TOP of any halos that
      overlap the top-left corner.
    - Logo width bumped 170 → 180 pt for a slightly more prominent mark
      now that we know it'll render crisply.
    - Subtle "Emisión oficial · Equinox Finance" caption pinned under the logo
      reinforces the brand identity without adding clutter.

    Args:
        certificate: Certificate model instance.

    Returns:
        BytesIO: PDF file buffer.
    """
    buffer = io.BytesIO()
    page_width, page_height = landscape(A4)
    c = canvas.Canvas(buffer, pagesize=landscape(A4))

    # === BACKGROUND ===
    c.setFillColor(SLATE_50)
    c.rect(0, 0, page_width, page_height, fill=1, stroke=0)

    draw_decorative_elements(c, page_width, page_height)
    draw_elegant_border(c, page_width, page_height)

    # === HEADER SECTION ===
    # NOTE v3.33: badge + date are drawn FIRST, then the logo is drawn LAST
    # in this block so it sits on top of any decorative halos that overlap
    # the top-left corner. This satisfies the user requirement that the
    # logo be displayed "in front of all elements" of the certificate.

    # Top-right "Certificado oficial" badge (brand-50 fill)
    draw_badge(c, page_width - 110, page_height - 55, "CERTIFICADO OFICIAL",
               BRAND_50, BRAND_700, font_size=10)

    # Issue date below the badge
    issue_date = format_date_spanish(certificate.issued_at)
    c.setFont("Helvetica", 11)
    c.setFillColor(SLATE_600)
    c.drawRightString(page_width - 50, page_height - 85, issue_date)

    # === DIVIDER ===
    draw_decorative_line(c, 60, page_height - 110, page_width - 60, BRAND_700, GOLD)

    # === LOGO (drawn last in the header band, so it's on top) ===
    # v3.33: drawn after the badge + date so it sits on top of any
    # decorative halos that overlap the top-left corner.
    # v3.34: width 180 → 200 pt to compensate for the new logo's
    # flatter 7.6:1 aspect ratio (`yocodemx-black.png`). At 200 pt
    # wide the rendered height is ~26 pt — visually balanced against
    # the "CERTIFICADO OFICIAL" badge + date stack on the right.
    logo_y = page_height - 65
    draw_yocode_logo(c, 50, logo_y, width=200)

    # === MAIN CONTENT ===

    # "CERTIFICADO DE FINALIZACIÓN" eyebrow
    c.setFont("Helvetica-Bold", 12)
    c.setFillColor(BRAND_700)
    c.drawCentredString(page_width/2, page_height - 150, "CERTIFICADO DE FINALIZACIÓN")

    # "Otorgado a" subtitle (slightly more formal than "Se certifica que")
    c.setFont("Helvetica", 12)
    c.setFillColor(SLATE_600)
    c.drawCentredString(page_width/2, page_height - 180, "Otorgado a")

    # Recipient name in serif Times-Bold (v3.28 polish: was Helvetica-Bold)
    c.setFont("Times-Bold", 42)
    c.setFillColor(SLATE_900)
    c.drawCentredString(page_width/2, page_height - 230, certificate.full_name)

    # Name underline with gold accent
    name_width = c.stringWidth(certificate.full_name, "Times-Bold", 42)
    underline_start = page_width/2 - name_width/2 - 30
    underline_end = page_width/2 + name_width/2 + 30

    c.setStrokeColor(BRAND_700)
    c.setLineWidth(1.5)
    c.line(underline_start, page_height - 240, underline_end, page_height - 240)

    # Gold dots at both ends of the underline
    c.setFillColor(GOLD)
    c.circle(underline_start, page_height - 240, 3, fill=1, stroke=0)
    c.circle(underline_end, page_height - 240, 3, fill=1, stroke=0)

    # Completion narrative
    c.setFont("Helvetica", 12)
    c.setFillColor(SLATE_600)
    c.drawCentredString(page_width/2, page_height - 270,
                        "por haber cumplido satisfactoriamente con los requerimientos del curso")

    # Course name (brand color, prominent)
    c.setFont("Helvetica-Bold", 24)
    c.setFillColor(BRAND_700)
    c.drawCentredString(page_width/2, page_height - 305, "Programación con Asistentes de IA")

    # Course description (v3.28 wording: emphasizes the platform state)
    c.setFont("Helvetica", 11)
    c.setFillColor(SLATE_500)
    c.drawCentredString(
        page_width/2, page_height - 328,
        f"Tras completar las {certificate.lessons_completed} lecciones del programa de Equinox Finance "
        "y demostrar dominio práctico de los fundamentos.",
    )

    # === BOTTOM SECTION ===
    bottom_y = 90

    # Left: Verification seal + ID
    verify_x = 130
    draw_verification_seal(c, verify_x - 35, bottom_y + 15, size=50)

    c.setFont("Helvetica-Bold", 11)
    c.setFillColor(GREEN_600)
    c.drawString(verify_x + 15, bottom_y + 24, "VERIFICADO")

    c.setFont("Helvetica-Bold", 10)
    c.setFillColor(SLATE_700)
    c.drawString(verify_x + 15, bottom_y + 6, f"ID: {certificate.certificate_id}")

    # Center: brand-blue medallion with gold ring (v3.28 redesign)
    center_x = page_width / 2
    draw_completion_medallion(c, center_x, bottom_y + 22, percentage_text="100%", radius=42)

    # Completion label below medallion
    c.setFont("Helvetica-Bold", 9)
    c.setFillColor(SLATE_700)
    c.drawCentredString(center_x, bottom_y - 30, "PROGRAMA COMPLETADO")

    # Right: CEO signature
    sig_x = page_width - 150
    draw_ceo_signature(c, sig_x, bottom_y - 10)

    # === FOOTER ===
    # v3.29: removed the trailing "Verifica autenticidad con el ID superior"
    # phrase per founder direction; the ID + verification seal already convey
    # the same trust signal without the wordy footer.
    c.setFont("Helvetica", 8)
    c.setFillColor(SLATE_400)
    c.drawCentredString(
        page_width/2, 38,
        "Este certificado se emite en la plataforma Equinox Finance  ·  yocode.mx",
    )

    # === FINALIZE ===
    c.showPage()
    c.save()
    buffer.seek(0)
    return buffer
