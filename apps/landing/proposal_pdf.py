"""
v3.26 + v3.27 + v3.51: PDF rendering for FranchiseProposal using ReportLab.

`render_proposal_pdf(proposal)` returns the PDF as bytes ready to attach
to an HttpResponse.

v3.51 redesign: the proposal PDF now follows the same visual contract
as the lesson-guide PDFs. The two documents look like part of the same
brand — numbered section chips, callout cards with auto-routed glyph
icons, section dividers, and the accent-orange CTA band at the end.
See [pdf_desing.md](../../pdf_desing.md) for the full spec.

All shared visual elements (chips, callouts, dividers, CTA band) are
imported from `apps.content.lesson_pdf` so a future style tweak in one
place propagates to both PDF types.

v3.27 changes (preserved from earlier release):
- Cronograma column "Hito" renamed to "Etapa" (founder feedback).
- Cronograma rows render with brand-circle step indicators on the left
  for scannability + alternating row backgrounds polished.
- Inversión section now has a disclaimer card: prices are indicative,
  the final quote is confirmed in the call.
"""
import io

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    KeepTogether,
)

# v3.51: pull the shared visual elements from the lesson-PDF generator so
# both document types look like part of the same brand. See pdf_desing.md.
from apps.content.lesson_pdf import (
    draw_pdf_chrome,
    _section_header,
    _numbered_steps,
    _callout,
    _HRule,
    _cta_band,
)


# Brand colors (match Tailwind config in templates/base.html)
BRAND_600 = colors.HexColor('#2563eb')
BRAND_700 = colors.HexColor('#1d4ed8')
BRAND_50 = colors.HexColor('#eff6ff')
BRAND_100 = colors.HexColor('#dbeafe')
BRAND_200 = colors.HexColor('#bfdbfe')
ACCENT_500 = colors.HexColor('#f97316')
ACCENT_600 = colors.HexColor('#ea580c')
ACCENT_50 = colors.HexColor('#fff7ed')
ACCENT_300 = colors.HexColor('#fdba74')
ACCENT_700 = colors.HexColor('#c2410c')
SLATE_900 = colors.HexColor('#0f172a')
SLATE_800 = colors.HexColor('#1e293b')
SLATE_700 = colors.HexColor('#334155')
SLATE_600 = colors.HexColor('#475569')
SLATE_500 = colors.HexColor('#64748b')
SLATE_400 = colors.HexColor('#94a3b8')
SLATE_300 = colors.HexColor('#cbd5e1')
SLATE_200 = colors.HexColor('#e2e8f0')
SLATE_100 = colors.HexColor('#f1f5f9')
SLATE_50 = colors.HexColor('#f8fafc')
GREEN_600 = colors.HexColor('#16a34a')
WHITE = colors.white


def _build_styles():
    """Return a dict of named ParagraphStyles aligned with pdf_desing.md §5.

    v3.51: Eyebrow color flipped from BRAND_600 to ACCENT_600 to match
    the lesson PDF spec (eyebrows are accent-orange so they read as
    secondary labels above the slate-900 H1). H1 size bumped from 24 to
    26 to match spec. Other styles unchanged.
    """
    base = getSampleStyleSheet()
    return {
        'Eyebrow': ParagraphStyle(
            'Eyebrow', parent=base['Normal'],
            fontName='Helvetica-Bold', fontSize=9, leading=12,
            textColor=ACCENT_600, spaceAfter=6,
        ),
        'H1': ParagraphStyle(
            'H1', parent=base['Heading1'],
            fontName='Helvetica-Bold', fontSize=26, leading=32,
            textColor=SLATE_900, spaceAfter=8,
        ),
        'Subtitle': ParagraphStyle(
            'Subtitle', parent=base['BodyText'],
            fontName='Helvetica', fontSize=12, leading=18,
            textColor=SLATE_600, spaceAfter=18,
        ),
        'H2': ParagraphStyle(
            'H2', parent=base['Heading2'],
            fontName='Helvetica-Bold', fontSize=15, leading=20,
            textColor=SLATE_900, spaceBefore=12, spaceAfter=10,
        ),
        'Body': ParagraphStyle(
            'Body', parent=base['BodyText'],
            fontName='Helvetica', fontSize=10.5, leading=15,
            textColor=SLATE_700, alignment=TA_LEFT, spaceAfter=8,
        ),
        'Lead': ParagraphStyle(
            'Lead', parent=base['BodyText'],
            fontName='Helvetica', fontSize=11.5, leading=17,
            textColor=SLATE_700, spaceAfter=10,
        ),
        'Bullet': ParagraphStyle(
            'Bullet', parent=base['BodyText'],
            fontName='Helvetica', fontSize=10.5, leading=15,
            textColor=SLATE_700,
            leftIndent=16, bulletIndent=4, spaceAfter=4,
        ),
        'PriceBig': ParagraphStyle(
            'PriceBig', parent=base['Normal'],
            fontName='Helvetica-Bold', fontSize=18, leading=22,
            textColor=SLATE_900, spaceAfter=2,
        ),
        'PriceLabel': ParagraphStyle(
            'PriceLabel', parent=base['Normal'],
            fontName='Helvetica-Bold', fontSize=8, leading=11,
            textColor=BRAND_700, spaceAfter=2,
        ),
        'PriceCaption': ParagraphStyle(
            'PriceCaption', parent=base['Normal'],
            fontName='Helvetica', fontSize=9, leading=12,
            textColor=SLATE_500,
        ),
        # Callout-card text styles (used by the shared `_callout` helper).
        'CalloutLabel': ParagraphStyle(
            'CalloutLabel', parent=base['Normal'],
            fontName='Helvetica-Bold', fontSize=8.5, leading=11,
            textColor=ACCENT_700, spaceAfter=4,
        ),
        'CalloutBody': ParagraphStyle(
            'CalloutBody', parent=base['BodyText'],
            fontName='Helvetica', fontSize=10.5, leading=15,
            textColor=SLATE_800,
        ),
    }


def _proposal_chrome(canvas, doc):
    """Per-page chrome for proposal PDFs. Same visual contract as the
    lesson-guide PDF (slate-900 band + brand-600 underline + logo on
    the left), but with proposal-specific tagline and footer text.

    Per pdf_desing.md §4: separator is `·`, no em dashes anywhere.
    """
    draw_pdf_chrome(
        canvas, doc,
        tagline='Propuesta personalizada · Para empresas y socios',
        footer_text='yocode.mx  ·  Para empresas y socios  ·  Página {page}',
    )


def _executive_summary_card(styles, summary_text):
    """v3.51: executive summary now renders as a BRAND_50 card with a 4pt
    BRAND_600 left border + a 'RESUMEN EJECUTIVO' eyebrow. Mirrors the
    `_objectives_card` shape used by the lesson PDFs so both document
    types open with the same visual element. The proposal's summary is
    prose (not bullets), so we inline the paragraph directly.
    """
    label_style = ParagraphStyle(
        'ExecLabel', fontName='Helvetica-Bold', fontSize=9, leading=12,
        textColor=BRAND_700, spaceAfter=4,
    )
    body_style = ParagraphStyle(
        'ExecBody', fontName='Helvetica', fontSize=11, leading=17,
        textColor=SLATE_700,
    )
    return Table(
        [[Paragraph('RESUMEN EJECUTIVO', label_style)],
         [Paragraph(summary_text, body_style)]],
        colWidths=[6.9 * inch],
        style=TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), BRAND_50),
            ('BOX', (0, 0), (-1, -1), 1.5, BRAND_200),
            ('LINEBEFORE', (0, 0), (0, 0), 4, BRAND_600),
            ('TOPPADDING', (0, 0), (-1, -1), 14),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 14),
            ('LEFTPADDING', (0, 0), (-1, -1), 18),
            ('RIGHTPADDING', (0, 0), (-1, -1), 14),
        ]),
    )


def _recipient_meta_row(styles, recipient_name, organization, email):
    """Three-chip meta row under the H1. Matches the lesson PDF's
    `_meta_pill_row` shape so both documents open with the same rhythm.
    """
    data = [[
        Paragraph(f'<b>{recipient_name}</b>',
                  ParagraphStyle('m1', fontName='Helvetica', fontSize=10,
                                 leading=13, textColor=SLATE_900)),
        Paragraph(organization or 'Sin organización',
                  ParagraphStyle('m2', fontName='Helvetica', fontSize=10,
                                 leading=13, textColor=SLATE_700)),
        Paragraph(email,
                  ParagraphStyle('m3', fontName='Helvetica', fontSize=10,
                                 leading=13, textColor=ACCENT_700)),
    ]]
    t = Table(data, colWidths=[2.2 * inch, 2.6 * inch, 2.1 * inch])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, 0), BRAND_50),
        ('BACKGROUND', (1, 0), (1, 0), SLATE_50),
        ('BACKGROUND', (2, 0), (2, 0), ACCENT_50),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
    ]))
    return t


def render_proposal_pdf(proposal) -> bytes:
    """Render the proposal as a PDF and return the bytes.

    v3.51 layout (aligned with pdf_desing.md):
      1. Header band (drawn on every page via _proposal_chrome).
      2. Eyebrow ("PROPUESTA PERSONALIZADA") in accent-orange.
      3. H1 (proposal.title).
      4. Recipient meta row (name / organization / email chips).
      5. Executive summary card (BRAND_50, brand-600 left border).
      6. Section 1 — Plan recomendado (chip + plan name + brief).
      7. Section 2 — Alcance del proyecto (chip + bullets).
      8. Section 3 — Cronograma estimado (chip + timeline_milestones as
         numbered step rows).
      9. Section 4 — Inversión (chip + 2-card pricing + disclaimer
         callout with MUY IMPORTANTE red ! chip).
     10. Section 5 — Siguientes pasos (chip + numbered steps).
     11. Final CTA band (accent-orange, "¿LISTOS PARA EMPEZAR?"
         eyebrow + admin@yocode.mx + licencia contact URL).
    """
    inquiry = proposal.inquiry
    styles = _build_styles()

    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=letter,
        leftMargin=0.75 * inch, rightMargin=0.75 * inch,
        topMargin=0.95 * inch, bottomMargin=0.65 * inch,
        title=_safe_text(proposal.title),
        author='YoCode.mx',
    )

    story = []

    # 2. Eyebrow + 3. H1
    story.append(Paragraph('PROPUESTA PERSONALIZADA', styles['Eyebrow']))
    story.append(Paragraph(_safe_text(proposal.title), styles['H1']))

    # 4. Recipient meta row (3-chip row matching lesson PDF rhythm)
    story.append(_recipient_meta_row(
        styles,
        _safe_text(inquiry.full_name),
        _safe_text(inquiry.organization),
        _safe_text(inquiry.email),
    ))
    story.append(Spacer(1, 16))

    # 5. Executive summary card
    story.append(_executive_summary_card(
        styles, _safe_text(proposal.executive_summary),
    ))
    story.append(Spacer(1, 18))

    # 6. Section 1 — Plan recomendado
    plan_display_map = dict(
        getattr(inquiry.__class__, 'PLAN_CHOICES', None)
        or proposal._meta.get_field('recommended_plan').choices
        or []
    )
    plan_label = plan_display_map.get(proposal.recommended_plan, proposal.recommended_plan)
    story.append(_section_header(1, 'Plan recomendado para tu caso'))
    story.append(Paragraph(
        f'<b>Plan {_safe_text(plan_label)}</b>: el alcance, el cronograma '
        f'y la inversión a continuación están dimensionados específicamente '
        f'para este plan.',
        styles['Body'],
    ))

    # Divider between sections (per pdf_desing.md §6.6)
    story.append(Spacer(1, 12))
    story.append(_HRule(width=6.9 * inch))
    story.append(Spacer(1, 12))

    # 7. Section 2 — Alcance del proyecto
    story.append(_section_header(2, 'Alcance del proyecto'))
    for item in (proposal.scope_items or []):
        story.append(Paragraph(
            f'•&nbsp;&nbsp;{_safe_text(item)}',
            styles['Bullet'],
        ))

    story.append(Spacer(1, 12))
    story.append(_HRule(width=6.9 * inch))
    story.append(Spacer(1, 12))

    # 8. Section 3 — Cronograma estimado
    story.append(_section_header(3, 'Cronograma estimado'))
    story.append(Paragraph(
        f'Tiempo total: <b>{proposal.timeline_weeks} semanas</b>.',
        styles['Body'],
    ))
    if proposal.timeline_milestones:
        # Map to the (label, desc) shape the shared `_numbered_steps`
        # helper expects. Each step's label is "Semana N" and the
        # description is the milestone title.
        steps = [
            (
                f"Semana {_safe_text(str(ms.get('week', '')))}",
                _safe_text(str(ms.get('title', ''))),
            )
            for ms in proposal.timeline_milestones
        ]
        story.append(Spacer(1, 4))
        story.append(_numbered_steps(steps))

    story.append(Spacer(1, 12))
    story.append(_HRule(width=6.9 * inch))
    story.append(Spacer(1, 12))

    # 9. Section 4 — Inversión
    story.append(_section_header(4, 'Inversión'))
    story.append(Spacer(1, 4))

    setup_cell = [
        Paragraph('PAGO INICIAL (SETUP)', styles['PriceLabel']),
        Paragraph(_safe_text(proposal.investment_setup), styles['PriceBig']),
        Paragraph('Único, al firmar.', styles['PriceCaption']),
    ]
    monthly_cell = [
        Paragraph('OPERACIÓN + SOPORTE', styles['PriceLabel']),
        Paragraph(_safe_text(proposal.investment_monthly), styles['PriceBig']),
        Paragraph('Cancela cuando quieras.', styles['PriceCaption']),
    ]
    pricing_table = Table(
        [[setup_cell, monthly_cell]],
        colWidths=[3.45 * inch, 3.45 * inch],
    )
    pricing_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), BRAND_50),
        ('BOX', (0, 0), (-1, -1), 1, BRAND_100),
        ('LINEBETWEEN', (0, 0), (-1, -1), 1, BRAND_100),
        ('LEFTPADDING', (0, 0), (-1, -1), 16),
        ('RIGHTPADDING', (0, 0), (-1, -1), 16),
        ('TOPPADDING', (0, 0), (-1, -1), 14),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 14),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(pricing_table)

    if proposal.investment_notes:
        story.append(Spacer(1, 8))
        story.append(Paragraph(_safe_text(proposal.investment_notes), styles['Body']))

    # Price disclaimer as a "MUY IMPORTANTE" callout. The shared `_callout`
    # helper auto-routes the label keyword to the red "!" glyph chip per
    # pdf_desing.md §6.3, so the disclaimer reads as a clear flag rather
    # than a paragraph of italic text.
    story.append(Spacer(1, 8))
    story.append(_callout(
        styles,
        'MUY IMPORTANTE',
        'Los precios mostrados son indicativos. La cotización final se '
        'confirma durante la llamada de descubrimiento, donde ajustamos '
        'el alcance según servicios adicionales o requerimientos '
        'específicos de tu proyecto.',
    ))

    # 10. Section 5 — Siguientes pasos
    if proposal.next_steps:
        story.append(Spacer(1, 12))
        story.append(_HRule(width=6.9 * inch))
        story.append(Spacer(1, 12))
        story.append(_section_header(5, 'Siguientes pasos'))
        # Each next-step gets a brand-circle step badge.
        steps_data = []
        for step in proposal.next_steps:
            # `_numbered_steps` expects (label, desc) tuples. We don't
            # have a separate label for each step; the entire step IS
            # the description. Use a short verb label or fall back to
            # an empty string + put the whole step text as the body.
            text = _safe_text(step)
            steps_data.append(('Paso', text))
        # Rewrite to use full text as body without the "Paso" prefix.
        # `_numbered_steps` renders `<b>{label}.</b> {desc}` so we want
        # the entire content in `desc`. Workaround: a slim wrapper that
        # uses the chip but drops the label prefix when label is None.
        story.append(_numbered_steps_no_label(steps_data))

    # 11. Final CTA band (accent-orange, shared with lesson PDF)
    story.append(Spacer(1, 22))
    story.append(_cta_band(
        styles,
        next_step=(
            'Responde a este correo o agenda directo en '
            'yocode.mx/franquicia/contacto/. Recibimos tu confirmación '
            'y arrancamos el cronograma de inmediato.'
        ),
        eyebrow='¿LISTOS PARA EMPEZAR?',
        link_text='Contacto: admin@yocode.mx  ·  yocode.mx/franquicia/contacto/',
    ))

    doc.build(
        story,
        onFirstPage=_proposal_chrome,
        onLaterPages=_proposal_chrome,
    )
    return buf.getvalue()


def _numbered_steps_no_label(steps):
    """v3.51: variant of `_numbered_steps` for the "Siguientes pasos"
    section where each step is just a sentence (no label prefix).

    Same brand-circle chip on the left, but the body is rendered as
    plain text without the leading `<b>{label}.</b>` that `_numbered_steps`
    inserts. Kept here (not in lesson_pdf.py) because the lesson PDFs
    always have label+desc pairs; only proposals need this shape.
    """
    from apps.content.lesson_pdf import _icon_numbered_circle

    step_style = ParagraphStyle(
        'NextStep', fontName='Helvetica', fontSize=10.5, leading=15,
        textColor=SLATE_700,
    )
    rows = []
    for i, (_label, desc) in enumerate(steps, start=1):
        rows.append([
            _icon_numbered_circle(i, size=22, fill=BRAND_100,
                                  text_color=BRAND_700, font_size=10),
            Paragraph(desc, step_style),
        ])
    return Table(
        rows,
        colWidths=[30, 6.5 * inch],
        style=TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 0),
            ('RIGHTPADDING', (0, 0), (-1, -1), 0),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ('LEFTPADDING', (1, 0), (1, -1), 8),
        ]),
    )


def _safe_text(value) -> str:
    """Escape characters that ReportLab paragraph parser would interpret as
    XML markup, and strip em dashes per pdf_desing.md §8.
    """
    if value is None:
        return ''
    s = str(value)
    s = s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    # No em dashes anywhere. If one slipped in from user input, swap for
    # a colon so the surrounding sentence still reads.
    s = s.replace('—', ':')
    return s
