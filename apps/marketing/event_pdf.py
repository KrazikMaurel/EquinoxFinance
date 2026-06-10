"""
Event invitation brochure PDF renderer.

`render_event_brochure_pdf(kit) -> bytes` produces an attractive, attendee-facing
invitation brochure from an `EventKit`, following pdf_desing.md by reusing the
canonical building blocks defined in `apps.content.lesson_pdf` (header/footer
chrome, section headers, numbered steps, quick-reference + three-steps + CTA
bands, color palette, styles).

Only attendee-relevant content is included (title, value proposition, what/when/
where, agenda, what you'll build, CTA). Organizer-only fields (audience sources,
campaign timeline, follow-up, logistics checklist, the invitation messages) are
intentionally omitted.
"""
import io

from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, Spacer, SimpleDocTemplate, Table, TableStyle
from reportlab.lib.styles import ParagraphStyle

from apps.content.lesson_pdf import (
    BRAND_50, BRAND_100, BRAND_200, BRAND_600, BRAND_700, ACCENT_50, SLATE_700,
    _build_styles, _section_header, _quick_reference_card,
    _three_steps_band, _cta_band, _HRule, _icon_checkmark_circle, draw_pdf_chrome,
)

_TAGLINE = 'Invitación al evento · YoCode.mx'
_FOOTER = 'yocode.mx  ·  Construye lo que sea con IA  ·  Página {page}'


def _esc(text):
    """Escape a plain string for ReportLab Paragraph mini-HTML, drop em dashes."""
    s = str(text or '')
    s = s.replace('—', ', ').replace('–', ', ')
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def _chrome(canvas, doc):
    draw_pdf_chrome(canvas, doc, tagline=_TAGLINE, footer_text=_FOOTER)


def _meta_row(styles, fecha, lugar, cupo):
    """Three event chips: Fecha / Lugar / Cupo, each label + value stacked."""
    def chip(label, value):
        return Table(
            [[Paragraph(f'<font size="8" color="#64748b">{_esc(label)}</font>', styles['Body'])],
             [Paragraph(f'<font size="12"><b>{_esc(value)}</b></font>', styles['Body'])]],
            colWidths=[2.15 * inch],
            style=TableStyle([
                ('TOPPADDING', (0, 0), (-1, -1), 1),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 1),
                ('LEFTPADDING', (0, 0), (-1, -1), 10),
            ]),
        )
    row = Table([[chip('FECHA', fecha), chip('LUGAR', lugar), chip('CUPO', cupo)]],
                colWidths=[2.3 * inch, 2.3 * inch, 2.3 * inch])
    row.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), BRAND_50),
        ('BOX', (0, 0), (-1, -1), 0.75, BRAND_200),
        ('INNERGRID', (0, 0), (-1, -1), 0.75, BRAND_200),
        ('TOPPADDING', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 9),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    return row


def _summary_card(styles, text):
    """ACCENT_50 card with a 4pt accent left border (event invitation hook)."""
    card = Table([[Paragraph(_esc(text), styles['Body'])]], colWidths=[6.9 * inch])
    card.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), ACCENT_50),
        ('LINEBEFORE', (0, 0), (0, -1), 4, BRAND_600),
        ('TOPPADDING', (0, 0), (-1, -1), 12),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('LEFTPADDING', (0, 0), (-1, -1), 14),
        ('RIGHTPADDING', (0, 0), (-1, -1), 14),
    ]))
    return card


def _agenda_table(styles, agenda):
    """Agenda rows: a brand time-pill on the left + the activity on the right."""
    time_style = ParagraphStyle('AgendaTime', fontName='Helvetica-Bold', fontSize=10,
                                leading=13, textColor=BRAND_700, alignment=1)
    act_style = ParagraphStyle('AgendaAct', fontName='Helvetica', fontSize=10.5,
                               leading=15, textColor=SLATE_700)
    rows = []
    for item in agenda:
        if not isinstance(item, dict):
            continue
        time_pill = Table([[Paragraph(_esc(item.get('time', '')), time_style)]],
                          colWidths=[0.9 * inch])
        time_pill.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), BRAND_100),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('ROUNDEDCORNERS', [6, 6, 6, 6]),
        ]))
        rows.append([time_pill, Paragraph(_esc(item.get('activity', '')), act_style)])
    if not rows:
        return Spacer(1, 0)
    return Table(rows, colWidths=[1.0 * inch, 5.9 * inch], style=TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (1, 0), (1, -1), 12),
    ]))


def _demos_card(styles, label, demos):
    """Card listing 'what you'll build', each with a drawn green checkmark."""
    label_style = ParagraphStyle('DemosLabel', fontName='Helvetica-Bold', fontSize=9,
                                 leading=12, textColor=BRAND_700, spaceAfter=2)
    demo_style = ParagraphStyle('DemoItem', fontName='Helvetica', fontSize=10.5,
                                leading=15, textColor=SLATE_700)
    rows = [[_icon_checkmark_circle(size=14), Paragraph(_esc(d), demo_style)]
            for d in demos if str(d).strip()]
    inner = Table(rows, colWidths=[20, 6.0 * inch], style=TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('LEFTPADDING', (1, 0), (1, -1), 8),
    ]))
    return Table([[Paragraph(_esc(label), label_style)], [inner]], colWidths=[6.9 * inch],
                 style=TableStyle([
                     ('BACKGROUND', (0, 0), (-1, -1), BRAND_50),
                     ('BOX', (0, 0), (-1, -1), 1.5, BRAND_200),
                     ('LINEBEFORE', (0, 0), (0, 0), 4, BRAND_600),
                     ('TOPPADDING', (0, 0), (-1, -1), 12),
                     ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
                     ('LEFTPADDING', (0, 0), (-1, -1), 18),
                     ('RIGHTPADDING', (0, 0), (-1, -1), 14),
                 ]))


def render_event_brochure_pdf(kit) -> bytes:
    """Render an EventKit to an attendee-facing invitation PDF (bytes)."""
    styles = _build_styles()
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=letter,
        leftMargin=0.75 * inch, rightMargin=0.75 * inch,
        topMargin=0.95 * inch, bottomMargin=0.65 * inch,
        title=f"YoCode.mx · {kit.title}",
        author='YoCode.mx',
    )

    fecha = kit.event_date or 'Por confirmar'
    lugar = kit.location or 'Por confirmar'
    cupo = kit.target_size or '5-10'

    story = []
    story.append(Paragraph('ESTÁS INVITADO A UN EVENTO EN VIVO', styles['Eyebrow']))
    story.append(Paragraph(_esc(kit.title), styles['H1']))
    if kit.value_proposition:
        story.append(Paragraph(_esc(kit.value_proposition), styles['Subtitle']))

    story.append(Spacer(1, 12))
    story.append(_meta_row(styles, fecha, lugar, cupo))
    story.append(Spacer(1, 16))

    if kit.summary:
        story.append(_summary_card(styles, kit.summary))
        story.append(Spacer(1, 18))

    # Section 1: Agenda
    agenda = [a for a in (kit.agenda or []) if isinstance(a, dict)]
    if agenda:
        story.append(_section_header(1, 'Agenda del evento'))
        story.append(Spacer(1, 4))
        story.append(_agenda_table(styles, agenda))

    # Section 2: what you'll build
    demos = [d for d in (kit.demos or []) if str(d).strip()]
    if demos:
        story.append(Spacer(1, 12))
        story.append(_HRule(width=6.9 * inch))
        story.append(Spacer(1, 12))
        story.append(_section_header(2, 'Lo que vas a construir en vivo'))
        story.append(Spacer(1, 6))
        story.append(_demos_card(styles, 'TE LLEVAS ALGO HECHO POR TI', demos))

    # Quick reference recap (attendee takeaways).
    recap = []
    if kit.value_proposition:
        recap.append(_esc(kit.value_proposition))
    recap.append(f'Cuándo: {_esc(fecha)}.  Dónde: {_esc(lugar)}.')
    recap.append(f'Cupo limitado a {_esc(cupo)} personas. No necesitas saber programar.')
    story.append(Spacer(1, 20))
    story.append(_quick_reference_card(recap))

    # Three-steps band (event-specific promise).
    story.append(Spacer(1, 22))
    story.append(_three_steps_band(styles, [
        ('Llegas con una idea', 'Solo trae tu laptop y ganas.'),
        ('Construyes en vivo', 'Con IA y nuestra guía, paso a paso.'),
        ('Te lo llevas listo', 'Sales con una herramienta hecha por ti.'),
    ]))

    # Final CTA band.
    cta = (f'Cupo limitado a {cupo} personas. Aparta tu lugar respondiendo a esta '
           f'invitación o escríbenos a yocode.mx. Te esperamos.')
    story.append(Spacer(1, 14))
    story.append(_cta_band(styles, cta, eyebrow='APARTA TU LUGAR'))

    doc.build(story, onFirstPage=_chrome, onLaterPages=_chrome)
    return buf.getvalue()
