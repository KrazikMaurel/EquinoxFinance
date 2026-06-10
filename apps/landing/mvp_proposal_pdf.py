"""
v3.54: PDF rendering for `MVPProposal` using ReportLab.

`render_mvp_proposal_pdf(proposal)` returns the PDF as bytes ready to attach
to an HttpResponse. Mirrors `apps.landing.proposal_pdf` (the franchise variant)
and follows the same visual contract documented in
[pdf_desing.md](../../pdf_desing.md): numbered chips, callout cards,
section dividers, and the accent-orange CTA band at the end.

All shared visual elements come from `apps.content.lesson_pdf` so the lesson
PDF, the franchise proposal PDF and the MVP proposal PDF all look like
part of the same brand.
"""
import io

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
)

from apps.content.lesson_pdf import (
    draw_pdf_chrome,
    _section_header,
    _numbered_steps,
    _callout,
    _HRule,
    _cta_band,
    _icon_numbered_circle,
    _icon_rounded_square_glyph,
    _icon_checkmark_circle,
)
from .mvp_proposal_service import YOCODE_TECH_STACK, MARKET_KPI_REFERENCES


# Brand colors (match Tailwind config in templates/base.html)
BRAND_600 = colors.HexColor('#2563eb')
BRAND_700 = colors.HexColor('#1d4ed8')
BRAND_50 = colors.HexColor('#eff6ff')
BRAND_100 = colors.HexColor('#dbeafe')
BRAND_200 = colors.HexColor('#bfdbfe')
ACCENT_500 = colors.HexColor('#f97316')
ACCENT_600 = colors.HexColor('#ea580c')
ACCENT_50 = colors.HexColor('#fff7ed')
ACCENT_700 = colors.HexColor('#c2410c')
SLATE_900 = colors.HexColor('#0f172a')
SLATE_700 = colors.HexColor('#334155')
SLATE_600 = colors.HexColor('#475569')
SLATE_500 = colors.HexColor('#64748b')
SLATE_200 = colors.HexColor('#e2e8f0')
SLATE_50 = colors.HexColor('#f8fafc')
WHITE = colors.white


def _build_styles():
    """Return a dict of named ParagraphStyles aligned with pdf_desing.md §5."""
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
        'CalloutLabel': ParagraphStyle(
            'CalloutLabel', parent=base['Normal'],
            fontName='Helvetica-Bold', fontSize=8.5, leading=11,
            textColor=ACCENT_700, spaceAfter=4,
        ),
        'CalloutBody': ParagraphStyle(
            'CalloutBody', parent=base['BodyText'],
            fontName='Helvetica', fontSize=10.5, leading=15,
            textColor=SLATE_900,
        ),
    }


def _proposal_chrome(canvas, doc):
    """Per-page chrome for MVP proposal PDFs. Same visual contract as
    the lesson-guide PDF, with MVP-specific tagline + footer text.
    """
    draw_pdf_chrome(
        canvas, doc,
        tagline='Propuesta de Prototipo · Para founders',
        footer_text='yocode.mx  ·  Construye tu Prototipo con IA  ·  Página {page}',
    )


def _executive_summary_card(styles, summary_text):
    """BRAND_50 card with a 4pt BRAND_600 left border + RESUMEN EJECUTIVO eyebrow."""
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


def _tech_stack_table(styles):
    """v3.73: 4-column table that visually communicates the YoCode tech stack.

    Each row: [role chip] [tech name (bold)] [why it matters (body)].
    Background alternates between WHITE and SLATE_50 for scannability.
    Used in section 4 of the proposal so the prospect sees that the team
    delivers on a single, proven stack instead of a random Frankenstein.
    """
    role_style = ParagraphStyle(
        'TechRole', fontName='Helvetica-Bold', fontSize=8, leading=10,
        textColor=WHITE, alignment=1,  # 1 = TA_CENTER
    )
    name_style = ParagraphStyle(
        'TechName', fontName='Helvetica-Bold', fontSize=9.5, leading=12,
        textColor=SLATE_900,
    )
    why_style = ParagraphStyle(
        'TechWhy', fontName='Helvetica', fontSize=9, leading=12,
        textColor=SLATE_700,
    )

    rows = [[
        Paragraph('CAPA', ParagraphStyle('TechHeader', fontName='Helvetica-Bold',
                                          fontSize=7.5, leading=10, textColor=BRAND_700,
                                          alignment=1)),
        Paragraph('TECNOLOGÍA', ParagraphStyle('TechHeader2', fontName='Helvetica-Bold',
                                                fontSize=7.5, leading=10, textColor=BRAND_700)),
        Paragraph('POR QUÉ', ParagraphStyle('TechHeader3', fontName='Helvetica-Bold',
                                              fontSize=7.5, leading=10, textColor=BRAND_700)),
    ]]

    for item in YOCODE_TECH_STACK:
        rows.append([
            Paragraph(_safe_text(item['role']).upper(), role_style),
            Paragraph(_safe_text(item['name']), name_style),
            Paragraph(_safe_text(item['why']), why_style),
        ])

    table = Table(rows, colWidths=[1.1 * inch, 2.2 * inch, 3.6 * inch])
    style_cmds = [
        # Header row
        ('BACKGROUND', (0, 0), (-1, 0), BRAND_100),
        ('LINEBELOW', (0, 0), (-1, 0), 1, BRAND_200),
        ('TOPPADDING', (0, 0), (-1, 0), 6),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
        # All cells
        ('TOPPADDING', (0, 1), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 7),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        # Role chip column = solid brand-600
        ('BACKGROUND', (0, 1), (0, -1), BRAND_600),
        ('ALIGN', (0, 0), (0, -1), 'CENTER'),
        # Outer border
        ('BOX', (0, 0), (-1, -1), 1, BRAND_200),
    ]
    # Alternate row backgrounds for the right two columns only (slate-50 every other row)
    for i in range(1, len(rows)):
        if i % 2 == 0:
            style_cmds.append(('BACKGROUND', (1, i), (-1, i), SLATE_50))
    table.setStyle(TableStyle(style_cmds))
    return table


def _kpi_card(styles, label, value, context):
    """A single KPI tile: label (small caps), value (big bold), context (body).
    Used inside the market-opportunity section.
    """
    label_style = ParagraphStyle(
        'KpiLabel', fontName='Helvetica-Bold', fontSize=7.5, leading=10,
        textColor=BRAND_700, alignment=1,
    )
    value_style = ParagraphStyle(
        'KpiValue', fontName='Helvetica-Bold', fontSize=14, leading=18,
        textColor=SLATE_900, alignment=1,
    )
    context_style = ParagraphStyle(
        'KpiCtx', fontName='Helvetica', fontSize=8.5, leading=11,
        textColor=SLATE_600, alignment=1,
    )
    return [
        Paragraph(_safe_text(label).upper(), label_style),
        Spacer(1, 4),
        Paragraph(_safe_text(value), value_style),
        Spacer(1, 4),
        Paragraph(_safe_text(context), context_style),
    ]


def _market_kpi_table(styles, plan_key):
    """v3.73: 2x2 grid of KPI tiles (TAM, CAC, ARPU, ROI) plus a footer note.

    Used in the new "Oportunidad de mercado" section. Numbers come from
    MARKET_KPI_REFERENCES per plan; labeled clearly as "estimaciones de
    referencia, no garantías" in the footer to keep the proposal honest.
    """
    kpis = MARKET_KPI_REFERENCES.get(plan_key) or MARKET_KPI_REFERENCES['crecimiento']

    cell_tam = _kpi_card(styles, kpis['tam_label'], kpis['tam_value'], kpis['tam_context'])
    cell_cac = _kpi_card(styles, kpis['cac_label'], kpis['cac_value'], kpis['cac_context'])
    cell_arpu = _kpi_card(styles, kpis['arpu_label'], kpis['arpu_value'], kpis['arpu_context'])
    cell_roi = _kpi_card(styles, kpis['roi_label'], kpis['roi_value'], kpis['roi_context'])

    grid = Table(
        [[cell_tam, cell_cac], [cell_arpu, cell_roi]],
        colWidths=[3.45 * inch, 3.45 * inch],
    )
    grid.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), BRAND_50),
        ('BOX', (0, 0), (-1, -1), 1, BRAND_200),
        ('LINEBELOW', (0, 0), (-1, 0), 1, BRAND_200),
        ('LINEBEFORE', (1, 0), (1, -1), 1, BRAND_200),
        ('LEFTPADDING', (0, 0), (-1, -1), 14),
        ('RIGHTPADDING', (0, 0), (-1, -1), 14),
        ('TOPPADDING', (0, 0), (-1, -1), 14),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 14),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    return grid


def _value_prop_band(styles, inquiry):
    """v3.73: dark slate-900 band placed right after the executive summary
    to set the strategic frame ("why now / what's at stake"). Picks short
    headlines so the prospect's eye lands on them after reading the exec
    summary, before getting into operational details.
    """
    label_style = ParagraphStyle(
        'VpLabel', fontName='Helvetica-Bold', fontSize=8, leading=10,
        textColor=BRAND_200, alignment=1,
    )
    headline_style = ParagraphStyle(
        'VpHead', fontName='Helvetica-Bold', fontSize=11, leading=15,
        textColor=WHITE, alignment=1,
    )
    body_style = ParagraphStyle(
        'VpBody', fontName='Helvetica', fontSize=8.5, leading=12,
        textColor=BRAND_200, alignment=1,
    )

    cells = [
        [
            Paragraph('VELOCIDAD AL MERCADO', label_style),
            Spacer(1, 3),
            Paragraph('4 a 10 semanas', headline_style),
            Paragraph('3x más rápido que un equipo tradicional, sobre stack probado.', body_style),
        ],
        [
            Paragraph('PROPIEDAD TOTAL', label_style),
            Spacer(1, 3),
            Paragraph('100% tuyo', headline_style),
            Paragraph('Código, datos y dominio: tuyos desde el día 1.', body_style),
        ],
        [
            Paragraph('STACK VALIDADO', label_style),
            Spacer(1, 3),
            Paragraph('Django + IA', headline_style),
            Paragraph('La misma infraestructura que opera yocode.mx hoy.', body_style),
        ],
    ]

    grid = Table([cells], colWidths=[2.3 * inch] * 3)
    grid.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), SLATE_900),
        ('LINEBEFORE', (1, 0), (-1, -1), 1, colors.HexColor('#1e293b')),
        ('LEFTPADDING', (0, 0), (-1, -1), 14),
        ('RIGHTPADDING', (0, 0), (-1, -1), 14),
        ('TOPPADDING', (0, 0), (-1, -1), 16),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 16),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    return grid


def _recipient_meta_row(styles, recipient_name, company, email):
    """Three-chip meta row under the H1."""
    data = [[
        Paragraph(f'<b>{recipient_name}</b>',
                  ParagraphStyle('m1', fontName='Helvetica', fontSize=10,
                                 leading=13, textColor=SLATE_900)),
        Paragraph(company or 'Sin proyecto declarado',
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


def render_mvp_proposal_pdf(proposal) -> bytes:
    """Render the MVP proposal as a PDF and return the bytes."""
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

    story.append(Paragraph('PROPUESTA DE PROTOTIPO', styles['Eyebrow']))
    story.append(Paragraph(_safe_text(proposal.title), styles['H1']))

    story.append(_recipient_meta_row(
        styles,
        _safe_text(inquiry.full_name),
        _safe_text(inquiry.company),
        _safe_text(inquiry.email),
    ))
    story.append(Spacer(1, 16))

    story.append(_executive_summary_card(
        styles, _safe_text(proposal.executive_summary),
    ))
    story.append(Spacer(1, 14))

    # v3.73: value-prop band right after the exec summary. Sets the strategic
    # frame before the prospect gets into operational details.
    story.append(_value_prop_band(styles, inquiry))
    story.append(Spacer(1, 18))

    plan_display_map = dict(
        proposal._meta.get_field('recommended_plan').choices or []
    )
    plan_label = plan_display_map.get(proposal.recommended_plan, proposal.recommended_plan)
    story.append(_section_header(1, 'Plan recomendado para tu Prototipo'))
    story.append(Paragraph(
        f'<b>Plan {_safe_text(plan_label)}</b>: el alcance, el cronograma '
        f'y la inversión a continuación están dimensionados específicamente '
        f'para esta etapa de tu proyecto.',
        styles['Body'],
    ))

    story.append(Spacer(1, 12))
    story.append(_HRule(width=6.9 * inch))
    story.append(Spacer(1, 12))

    # v3.73: section 2 = Oportunidad de mercado (banca de inversión style).
    # Frames the deal as an investable opportunity before talking scope.
    story.append(_section_header(2, 'Oportunidad de mercado'))
    story.append(Paragraph(
        'Estimaciones de referencia para que tomes la decisión con datos. '
        'Los números a continuación son anclas conservadoras basadas en el '
        'mercado SMB / startup mexicano; los resultados reales dependen de '
        'la ejecución y de la estrategia comercial que elijas.',
        styles['Body'],
    ))
    story.append(Spacer(1, 8))
    story.append(_market_kpi_table(styles, proposal.recommended_plan))
    story.append(Spacer(1, 8))
    story.append(_callout(
        styles,
        'IDEA CLAVE',
        'El stack que entregamos (Django + Stripe + IA) está diseñado para '
        'crecer con tu base de usuarios sin que tengas que re-escribir el '
        'producto cuando alcances los primeros 1,000 clientes.',
    ))

    story.append(Spacer(1, 12))
    story.append(_HRule(width=6.9 * inch))
    story.append(Spacer(1, 12))

    # v3.73: section 3 = Alcance (with the new tech-stack table immediately
    # below the bullet list so the prospect sees what they get AND how it
    # gets built on the same page).
    story.append(_section_header(3, 'Alcance del Prototipo'))
    for item in (proposal.scope_items or []):
        story.append(Paragraph(
            f'•&nbsp;&nbsp;{_safe_text(item)}',
            styles['Bullet'],
        ))

    story.append(Spacer(1, 12))
    story.append(_HRule(width=6.9 * inch))
    story.append(Spacer(1, 12))

    # v3.73: section 4 = Stack tecnológico. Locked to YoCode's Django infra.
    story.append(_section_header(4, 'Stack tecnológico'))
    story.append(Paragraph(
        'Construimos tu Prototipo sobre la misma infraestructura que opera '
        'yocode.mx hoy mismo. Sin Frankenstein, sin frameworks experimentales: '
        'un solo stack probado y mantenible.',
        styles['Body'],
    ))
    story.append(Spacer(1, 8))
    story.append(_tech_stack_table(styles))

    story.append(Spacer(1, 12))
    story.append(_HRule(width=6.9 * inch))
    story.append(Spacer(1, 12))

    story.append(_section_header(5, 'Cronograma estimado'))
    story.append(Paragraph(
        f'Tiempo total: <b>{proposal.timeline_weeks} semanas</b>. Arrancamos '
        f'una vez confirmados los detalles en la llamada de descubrimiento.',
        styles['Body'],
    ))
    if proposal.timeline_milestones:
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

    story.append(_section_header(6, 'Inversión'))
    story.append(Spacer(1, 4))

    total_cell = [
        Paragraph('INVERSIÓN TOTAL', styles['PriceLabel']),
        Paragraph(_safe_text(proposal.investment_total), styles['PriceBig']),
        Paragraph('Inversión clara, sin sorpresas.', styles['PriceCaption']),
    ]
    breakdown_text = (
        proposal.investment_breakdown
        or 'Forma de pago a definir en la llamada.'
    )
    breakdown_cell = [
        Paragraph('FORMA DE PAGO', styles['PriceLabel']),
        Paragraph(_safe_text(breakdown_text), styles['PriceBig']),
        Paragraph('Hosting y dominio los contratas tú.', styles['PriceCaption']),
    ]
    pricing_table = Table(
        [[total_cell, breakdown_cell]],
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

    story.append(Spacer(1, 8))
    story.append(_callout(
        styles,
        'MUY IMPORTANTE',
        'Los precios mostrados son indicativos. La cotización final se '
        'confirma durante la llamada de descubrimiento, donde ajustamos '
        'el alcance según integraciones, identidad visual o requerimientos '
        'específicos de tu Prototipo.',
    ))

    if proposal.next_steps:
        story.append(Spacer(1, 12))
        story.append(_HRule(width=6.9 * inch))
        story.append(Spacer(1, 12))
        story.append(_section_header(7, 'Siguientes pasos'))
        steps_data = [('Paso', _safe_text(step)) for step in proposal.next_steps]
        story.append(_numbered_steps_no_label(steps_data))

    story.append(Spacer(1, 22))
    story.append(_cta_band(
        styles,
        next_step=(
            'Responde a este correo o agenda directo en '
            'yocode.mx/mvp/contacto/. Recibimos tu confirmación '
            'y arrancamos el cronograma de inmediato.'
        ),
        eyebrow='¿LISTOS PARA CONSTRUIR?',
        link_text='Contacto: admin@yocode.mx  ·  yocode.mx/mvp/contacto/',
    ))

    doc.build(
        story,
        onFirstPage=_proposal_chrome,
        onLaterPages=_proposal_chrome,
    )
    return buf.getvalue()


def _numbered_steps_no_label(steps):
    """Variant of `_numbered_steps` for the "Siguientes pasos" section
    where each step is just a sentence (no label prefix). Same brand-circle
    chip on the left, body rendered as plain text.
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
    """Escape XML-significant characters and strip em dashes per pdf_desing.md §8."""
    if value is None:
        return ''
    s = str(value)
    s = s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    s = s.replace('—', ':')
    return s
