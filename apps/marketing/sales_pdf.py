"""
Sales-sheet PDF renderer.

`render_sales_sheet_pdf(sheet) -> bytes` produces a branded one-page selling tool
from a `SalesSheet`, following pdf_desing.md by reusing the canonical building
blocks defined in `apps.content.lesson_pdf` (header/footer chrome, section
headers, callouts, three-steps band, CTA band, color palette, styles).
"""
import io

from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

from reportlab.lib.styles import ParagraphStyle

from apps.content.lesson_pdf import (
    BRAND_50, BRAND_200, BRAND_600, BRAND_700, SLATE_50, SLATE_200, SLATE_700,
    ACCENT_500, ACCENT_700,
    _build_styles, _section_header, _quick_reference_card, _callout,
    _icon_checkmark_circle, _three_steps_band, _cta_band, _HRule, draw_pdf_chrome,
)

_SALES_TAGLINE = 'Herramienta de ventas · YoCode.mx'
_SALES_FOOTER = 'yocode.mx  ·  Construye lo que sea con IA  ·  Página {page}'


def _esc(text):
    """Escape a plain string for ReportLab Paragraph mini-HTML, drop em dashes.
    Testimonials are user-generated, so escaping prevents broken markup."""
    s = str(text or '')
    s = s.replace('—', ', ').replace('–', ', ')
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def _chrome(canvas, doc):
    draw_pdf_chrome(canvas, doc, tagline=_SALES_TAGLINE, footer_text=_SALES_FOOTER)


def _stat_pills(styles, stats):
    """A row of up to 3 stat chips (value + label), mirroring the meta pill row."""
    stats = [s for s in (stats or []) if isinstance(s, dict)][:3]
    if not stats:
        return Spacer(1, 0)
    cells = []
    for s in stats:
        value = str(s.get('value', ''))
        label = str(s.get('label', ''))
        inner = Table(
            [[Paragraph(f'<font size="15"><b>{value}</b></font>', styles['Body'])],
             [Paragraph(f'<font size="9" color="#475569">{label}</font>', styles['Body'])]],
            colWidths=[2.2 * inch],
        )
        inner.setStyle(TableStyle([
            ('TOPPADDING', (0, 0), (-1, -1), 2),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
            ('LEFTPADDING', (0, 0), (-1, -1), 10),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ]))
        cells.append(inner)
    while len(cells) < 3:
        cells.append('')
    row = Table([cells], colWidths=[2.3 * inch] * 3)
    row.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), BRAND_50),
        ('BOX', (0, 0), (-1, -1), 0.75, BRAND_200),
        ('INNERGRID', (0, 0), (-1, -1), 0.75, BRAND_200),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    return row


def _exec_summary_card(styles, intro):
    """BRAND_50 card with a 4pt brand left border (pdf_desing.md §7 step 6)."""
    para = Paragraph(intro, styles['Body'])
    card = Table([[para]], colWidths=[6.9 * inch])
    card.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), BRAND_50),
        ('LINEBEFORE', (0, 0), (0, -1), 4, BRAND_600),
        ('TOPPADDING', (0, 0), (-1, -1), 12),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('LEFTPADDING', (0, 0), (-1, -1), 14),
        ('RIGHTPADDING', (0, 0), (-1, -1), 14),
    ]))
    return card


def _who_for_card(styles, items):
    """SLATE_50 card listing the target audience with green checkmarks."""
    label_style = ParagraphStyle('WhoLabel', fontName='Helvetica-Bold', fontSize=9,
                                 leading=12, textColor=BRAND_700, spaceAfter=2)
    item_style = ParagraphStyle('WhoItem', fontName='Helvetica', fontSize=10.5,
                                leading=15, textColor=SLATE_700)
    rows = [[_icon_checkmark_circle(size=14), Paragraph(str(i), item_style)]
            for i in items if str(i).strip()]
    inner = Table(rows, colWidths=[20, 6.0 * inch], style=TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 3), ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('LEFTPADDING', (1, 0), (1, -1), 8),
    ]))
    return Table([[Paragraph('PARA QUIÉN ES', label_style)], [inner]], colWidths=[6.9 * inch],
                 style=TableStyle([
                     ('BACKGROUND', (0, 0), (-1, -1), SLATE_50),
                     ('BOX', (0, 0), (-1, -1), 1, SLATE_200),
                     ('LINEBEFORE', (0, 0), (0, 0), 4, BRAND_600),
                     ('TOPPADDING', (0, 0), (-1, -1), 12), ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
                     ('LEFTPADDING', (0, 0), (-1, -1), 18), ('RIGHTPADDING', (0, 0), (-1, -1), 14),
                 ]))


def _testimonial_card(styles, t):
    """A quote card: accent left border, italic quote, author + role + rating.
    Stars are rendered as text (no ★ glyph, per pdf_desing.md WinAnsi rule)."""
    quote_style = ParagraphStyle('Quote', fontName='Helvetica-Oblique', fontSize=11,
                                 leading=16, textColor=SLATE_700)
    author_style = ParagraphStyle('QuoteAuthor', fontName='Helvetica-Bold', fontSize=9.5,
                                  leading=13, textColor=BRAND_700)
    role_style = ParagraphStyle('QuoteRole', fontName='Helvetica', fontSize=9,
                                leading=12, textColor=ACCENT_700)
    quote = _esc(t.get('quote', ''))
    author = _esc(t.get('author', '')) or 'Estudiante de YoCode'
    role = _esc(t.get('role', ''))
    rating = int(t.get('rating') or 5)
    meta = f'<b>{author}</b>'
    if role:
        meta += f'  ·  <font color="#c2410c">{role}</font>'
    rows = [
        [Paragraph(f'"{quote}"', quote_style)],
        [Paragraph(meta, author_style)],
        [Paragraph(f'Calificación: {rating} de 5', role_style)],
    ]
    return Table(rows, colWidths=[6.9 * inch], style=TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), BRAND_50),
        ('LINEBEFORE', (0, 0), (0, -1), 4, ACCENT_500),
        ('TOPPADDING', (0, 0), (0, 0), 12), ('BOTTOMPADDING', (0, -1), (0, -1), 12),
        ('TOPPADDING', (0, 1), (0, -1), 2), ('BOTTOMPADDING', (0, 0), (0, 1), 2),
        ('LEFTPADDING', (0, 0), (-1, -1), 16), ('RIGHTPADDING', (0, 0), (-1, -1), 14),
    ]))


def render_sales_sheet_pdf(sheet) -> bytes:
    """Render a SalesSheet to PDF bytes."""
    styles = _build_styles()
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=letter,
        leftMargin=0.75 * inch, rightMargin=0.75 * inch,
        topMargin=0.95 * inch, bottomMargin=0.65 * inch,
        title=f"YoCode.mx · {sheet.headline}",
        author='YoCode.mx',
    )

    story = []
    n = 0  # running section number

    story.append(Paragraph('HERRAMIENTA DE VENTAS', styles['Eyebrow']))
    story.append(Paragraph(_esc(sheet.headline), styles['H1']))
    if sheet.subheadline:
        story.append(Paragraph(_esc(sheet.subheadline), styles['Subtitle']))

    story.append(Spacer(1, 12))
    story.append(_stat_pills(styles, sheet.stats))
    story.append(Spacer(1, 16))

    if sheet.intro:
        story.append(_exec_summary_card(styles, _esc(sheet.intro)))
        story.append(Spacer(1, 18))

    # Section: value propositions
    value_props = [v for v in (sheet.value_props or []) if isinstance(v, dict)]
    if value_props:
        n += 1
        story.append(_section_header(n, 'Por qué YoCode'))
        for vp in value_props:
            title = _esc(str(vp.get('title', '')).strip())
            body = _esc(str(vp.get('body', '')).strip())
            story.append(Paragraph(f'•&nbsp;&nbsp;<b>{title}:</b> {body}', styles['Bullet']))
        story.append(Spacer(1, 6))

    # Section: key points
    key_points = [str(k).strip() for k in (sheet.key_points or []) if str(k).strip()]
    if key_points:
        n += 1
        story.append(Spacer(1, 12))
        story.append(_HRule(width=6.9 * inch))
        story.append(Spacer(1, 12))
        story.append(_section_header(n, 'Qué incluye'))
        for kp in key_points:
            story.append(Paragraph(f'•&nbsp;&nbsp;{_esc(kp)}', styles['Bullet']))

    # Section: who it is for
    who_for = [str(i).strip() for i in (sheet.who_for or []) if str(i).strip()]
    if who_for:
        story.append(Spacer(1, 14))
        story.append(_who_for_card(styles, who_for))

    # Section: testimonials (authentic social proof, if any approved exist)
    testimonials = [t for t in (sheet.testimonials or []) if isinstance(t, dict) and t.get('quote')]
    if testimonials:
        n += 1
        story.append(Spacer(1, 16))
        story.append(_HRule(width=6.9 * inch))
        story.append(Spacer(1, 12))
        story.append(_section_header(n, 'Lo que dicen nuestros usuarios'))
        story.append(Spacer(1, 4))
        for t in testimonials[:3]:
            story.append(_testimonial_card(styles, t))
            story.append(Spacer(1, 8))

    # Guarantee callout (risk reversal).
    if sheet.guarantee:
        story.append(Spacer(1, 8))
        story.append(_callout(styles, 'GARANTÍA', _esc(sheet.guarantee)))

    # Quick-reference recap from the top value props.
    recap = [f"{_esc(v.get('title', ''))}: {_esc(v.get('body', ''))}" for v in value_props[:4]]
    if recap:
        story.append(Spacer(1, 20))
        story.append(_quick_reference_card(recap))

    # Three-steps band + CTA band.
    story.append(Spacer(1, 22))
    story.append(_three_steps_band(styles, [
        ('Describe tu idea', 'En español, con tus palabras.'),
        ('La IA construye', 'Te entrega la herramienta lista.'),
        ('Tú la usas', 'Lista para abrir y compartir.'),
    ]))
    story.append(Spacer(1, 14))
    story.append(_cta_band(styles, _esc(sheet.cta) or 'Empieza hoy en yocode.mx.'))

    doc.build(story, onFirstPage=_chrome, onLaterPages=_chrome)
    return buf.getvalue()
