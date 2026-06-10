"""
v3.54: Gemini-powered proposal generator for `MVPInquiry`.

`generate_mvp_proposal_for_inquiry(inquiry)` returns a fully-populated
`MVPProposal` instance (saved to DB) with structured proposal content
ready to render as a PDF. Falls back to a deterministic default proposal
when GEMINI_API_KEY is not configured or Gemini is unreachable, so the
admin tool always works (the fallback is plain text the admin can edit).

Mirrors `apps.landing.proposal_service` (the franchise variant) so any
future model swap or prompt tweak can be applied in both places. Kept as
a separate module because the inquiry shape (`stage`, `budget`,
`idea_summary` vs. franchise's `plan_interest`, `organization`) and the
output (`investment_total` vs. setup/monthly) are different.
"""
import json
import logging
import re

from django.conf import settings

from .models import MVPInquiry, MVPProposal

logger = logging.getLogger(__name__)


# Anchor pricing per plan (matches /mvp/ pricing cards).
PLAN_PRICING = {
    'validacion': {
        'name': 'Validación',
        'total': '$2,500 USD',
        'breakdown': '50% al firmar · 50% al entregar',
        'weeks': 4,
    },
    'crecimiento': {
        'name': 'Crecimiento',
        'total': '$6,500 USD',
        'breakdown': '40% al firmar · 30% a la mitad · 30% al entregar',
        'weeks': 6,
    },
    'a_medida': {
        'name': 'A medida',
        'total': 'Desde $15,000 USD (cotización a la medida)',
        'breakdown': 'A negociar según alcance e integraciones',
        'weeks': 10,
    },
}


# v3.73: canonical YoCode tech stack. Every MVP proposal MUST be built on
# this stack (the same one that powers yocode.mx itself). Listing it here
# keeps the Gemini prompt + the fallback proposal + the PDF tech-stack
# diagram all in lockstep. Anything outside this list is forbidden in
# proposals so the team only delivers products it can actually ship in 4-10
# weeks with the existing infrastructure.
YOCODE_TECH_STACK = [
    {
        'name': 'Django 5.x + Python 3.13',
        'role': 'Backend',
        'why': 'Mismo framework que YoCode.mx. ORM, admin y autenticación listos desde el día 1.',
    },
    {
        'name': 'PostgreSQL (prod) / SQLite (dev)',
        'role': 'Base de datos',
        'why': 'Migraciones automáticas, respaldos diarios y JSONField para datos flexibles.',
    },
    {
        'name': 'Tailwind CSS + Heroicons v2',
        'role': 'Frontend',
        'why': 'Diseño responsivo a la marca, sin frameworks pesados. Mismo sistema visual del sitio.',
    },
    {
        'name': 'Stripe Checkout + Webhooks',
        'role': 'Pagos',
        'why': 'Cobros en MXN/USD, recibos automáticos y manejo de devoluciones en producción.',
    },
    {
        'name': 'Gemini API + ChatGPT/Claude',
        'role': 'Agente IA',
        'why': 'Asistente entrenado con tu contenido, conectado a la plataforma 24/7.',
    },
    {
        'name': 'ReportLab (PDF) + Resend (correo)',
        'role': 'Comunicaciones',
        'why': 'PDFs con tu marca y correos transaccionales con tu dominio propio.',
    },
    {
        'name': 'PythonAnywhere / Gunicorn + nginx',
        'role': 'Hosting',
        'why': 'Deploy estable, dominio propio, certificado SSL incluido.',
    },
    {
        'name': 'GitHub + tests automatizados',
        'role': 'DevOps',
        'why': 'Código versionado, pruebas en cada cambio, sin sorpresas en producción.',
    },
]


# v3.73: market-sizing reference per plan. Used in the PDF to show the
# prospect a realistic order-of-magnitude for "what could this turn into?"
# The numbers are intentionally conservative anchors based on the Mexican
# SMB / startup market (CONDUSEF + INEGI directory data + industry
# benchmarks for SaaS / marketplaces / lead-gen sites). They are *not*
# guarantees; the PDF labels them clearly as "estimaciones de referencia"
# and the per-proposal kicker reminds the prospect that actuals depend on
# execution + the chosen go-to-market.
MARKET_KPI_REFERENCES = {
    'validacion': {
        'tam_label': 'Mercado direccionable inicial',
        'tam_value': '$50K - $200K USD/año',
        'tam_context': 'Negocios locales digitalizando primer flujo (CDMX, GDL, MTY).',
        'cac_label': 'Costo de adquisición sugerido',
        'cac_value': '$15 - $40 USD',
        'cac_context': 'Meta y Google Ads para captar primeros 100 leads.',
        'arpu_label': 'Ticket promedio por cliente',
        'arpu_value': '$300 - $1,500 USD',
        'arpu_context': 'Pago único o setup inicial; típico en validaciones.',
        'roi_label': 'Recuperación estimada',
        'roi_value': '3 a 6 meses',
        'roi_context': 'Si conviertes 50 a 100 clientes en el primer trimestre.',
    },
    'crecimiento': {
        'tam_label': 'Mercado direccionable serio',
        'tam_value': '$200K - $1M USD/año',
        'tam_context': 'PyMES y startups con tráfico recurrente y necesidad de roles.',
        'cac_label': 'Costo de adquisición esperado',
        'cac_value': '$25 - $80 USD',
        'cac_context': 'Mix Ads + contenido orgánico + alianzas iniciales.',
        'arpu_label': 'Ticket promedio mensual',
        'arpu_value': '$50 - $300 USD',
        'arpu_context': 'Suscripciones o servicios recurrentes para tu base.',
        'roi_label': 'Recuperación estimada',
        'roi_value': '6 a 12 meses',
        'roi_context': 'Con churn < 5% mensual y LTV/CAC > 3:1.',
    },
    'a_medida': {
        'tam_label': 'Mercado direccionable corporativo',
        'tam_value': '$1M+ USD/año',
        'tam_context': 'Empresas medianas y grandes con presupuesto SaaS B2B.',
        'cac_label': 'Costo de adquisición corporativo',
        'cac_value': '$500 - $3,000 USD',
        'cac_context': 'Ventas directas con ciclo de 30 a 90 días.',
        'arpu_label': 'Contrato anual promedio',
        'arpu_value': '$5K - $50K USD',
        'arpu_context': 'Licencias por usuario + setup + soporte SLA.',
        'roi_label': 'Recuperación estimada',
        'roi_value': '12 a 18 meses',
        'roi_context': 'Con 5 a 10 cuentas ancla en el primer año.',
    },
}


def _build_gemini_prompt(inquiry: MVPInquiry) -> str:
    """Build the prompt that asks Gemini for a structured JSON MVP proposal.

    v3.73: prompt expanded to lock the tech stack to YoCode's Django-based
    infrastructure (no React/Vue, no Node, no microservices). Every proposal
    must reuse the same stack that ships yocode.mx so the team can deliver
    in 4-10 weeks with the infra they already operate. Also asks Gemini for
    idea-specific value-prop framing so the prospect feels their idea was
    really read (not just a templated proposal).
    """
    return f"""Eres un consultor de YoCode, una agencia que construye Prototipos en producción para
founders y empresas usando la MISMA infraestructura que opera yocode.mx. Acabamos de recibir
una solicitud de propuesta de Prototipo. Tu tarea es generar una propuesta personalizada en
JSON con los siguientes campos exactos:

```json
{{
  "title": "Título corto y profesional de la propuesta de Prototipo",
  "executive_summary": "2 párrafos. Primer párrafo: refleja entendimiento de la idea específica del founder + por qué YoCode es la opción correcta para construirla. Segundo párrafo: la oportunidad concreta que esta idea aborda (problema + solución + diferencial). Tono de banca de inversión: serio, ambicioso, basado en hechos. Sin em-dashes.",
  "recommended_plan": "validacion | crecimiento | a_medida",
  "scope_items": ["entregable 1", "entregable 2", "entregable 3", "entregable 4", "entregable 5"],
  "timeline_weeks": 4,
  "timeline_milestones": [
    {{"week": "1", "title": "Diseño y arquitectura sobre stack Django"}},
    {{"week": "2", "title": "Desarrollo del flujo principal en Django + Tailwind"}},
    {{"week": "3", "title": "Integración de Stripe y pruebas"}},
    {{"week": "4", "title": "Lanzamiento en producción"}}
  ],
  "investment_notes": "1 párrafo corto sobre la inversión, qué cubre y qué incluye el soporte posterior.",
  "next_steps": ["paso 1", "paso 2", "paso 3"]
}}
```

CONTEXTO DE LA SOLICITUD:
- Nombre del founder: {inquiry.full_name}
- Correo: {inquiry.email}
- Empresa o proyecto: {inquiry.company or '(no especificada)'}
- Etapa actual: {inquiry.get_stage_display()}
- Presupuesto estimado: {inquiry.get_budget_display()}
- Cuándo quiere lanzar: {inquiry.get_timeline_display() if inquiry.timeline else '(no especificado)'}
- La idea (palabras del founder): {inquiry.idea_summary or '(sin descripción)'}

STACK TECNOLÓGICO OBLIGATORIO (sólo este stack, ningún otro):
- Backend: Django 5.x + Python 3.13
- Base de datos: PostgreSQL en producción (SQLite en desarrollo)
- Frontend: Tailwind CSS + Heroicons v2 (NO React, NO Vue, NO Next.js, NO Angular)
- Pagos: Stripe Checkout + Webhooks (NO PayPal directo, NO MercadoPago como integración principal)
- Agente IA: Gemini API (NO LangChain, NO Pinecone, NO vector DBs externas)
- Correos: Resend para transaccionales
- PDFs: ReportLab
- Hosting: PythonAnywhere / Gunicorn + nginx
- DevOps: GitHub + tests automatizados de Django

REGLAS:
1. Responde SOLO con el JSON. Sin texto antes o después.
2. Usa `tú` (informal) en español de México.
3. NO uses em dashes (—). Usa dos puntos, comas o paréntesis.
4. `recommended_plan` debe ser uno de: "validacion", "crecimiento", "a_medida".
5. `scope_items` debe tener 4 a 6 entregables concretos y verificables. CADA entregable debe
   mencionar específicamente cómo se construye con el stack YoCode (ej: "Panel de admin con
   métricas en tiempo real construido sobre Django Admin extendido", "Cobros automáticos vía
   Stripe Checkout con webhook a Django"). NO menciones tecnologías fuera del stack obligatorio.
6. `timeline_milestones` debe sumar a `timeline_weeks` semanas en total. Cada hito debe
   referenciar el stack (ej: "Desarrollo de modelos Django + migraciones", "Integración Stripe
   webhook + pruebas con Stripe CLI").
7. Si el presupuesto es bajo (< $5k) recomienda "validacion"; si es medio ($5k-$15k) recomienda
   "crecimiento"; si es alto ($15k+) recomienda "a_medida". Si dice "open" usa la etapa para decidir.
8. EN `next_steps`: NO menciones pagos iniciales, contratos firmados ni montos. Los términos
   comerciales se discuten en la llamada. Enfócate en agendar la llamada de descubrimiento,
   confirmar el alcance y arrancar el cronograma.
9. EN `executive_summary`: refleja la idea ESPECÍFICA del founder (nombra el sector, el problema
   que resuelve, el público objetivo). No uses descripciones genéricas. El prospect debe sentir
   que leíste su idea, no que le mandaste una plantilla.
"""


def _parse_gemini_json(raw_text: str) -> dict:
    """Extract the JSON object from the Gemini response (it may include
    markdown fences ```json ... ``` that we strip)."""
    cleaned = raw_text.strip()
    fence_match = re.search(r'```(?:json)?\s*(.+?)\s*```', cleaned, re.DOTALL)
    if fence_match:
        cleaned = fence_match.group(1)
    return json.loads(cleaned)


def _budget_to_plan(budget_key: str, stage_key: str) -> str:
    """Map an `MVPInquiry.budget` value to a sensible default plan when
    Gemini isn't available or returned an invalid value."""
    if budget_key == 'lt_5k':
        return 'validacion'
    if budget_key in ('5k_10k', '10k_25k'):
        return 'crecimiento'
    if budget_key == '25k_plus':
        return 'a_medida'
    # 'open' — pick by stage
    if stage_key in ('idea', 'validating'):
        return 'validacion'
    return 'crecimiento'


def _build_fallback_proposal_data(inquiry: MVPInquiry) -> dict:
    """When Gemini is unavailable, build a sensible default the admin can edit.

    v3.73: scope items and milestones now name the YoCode tech stack
    explicitly (Django, Tailwind, Stripe, Gemini) so even the fallback
    proposal communicates that the Prototipo will be built on the same
    infrastructure that already ships yocode.mx. Investment notes mention
    the included stack so the prospect understands what they get.
    """
    plan_key = _budget_to_plan(inquiry.budget, inquiry.stage)
    plan_meta = PLAN_PRICING[plan_key]
    project_label = inquiry.company or 'tu proyecto'

    if plan_key == 'validacion':
        scope = [
            'Landing page profesional con captura de leads y analítica, construida en Django + Tailwind CSS',
            'Un flujo funcional de extremo a extremo (registro, reserva o compra) sobre modelos Django con admin listo',
            'Cobro con Stripe Checkout + webhooks (recibos automáticos en MXN o USD)',
            'Despliegue en producción sobre PythonAnywhere/Gunicorn con dominio propio y certificado SSL',
            'Capacitación 1 a 1 para que tú administres el Prototipo desde el Django Admin después del lanzamiento',
        ]
        milestones = [
            {'week': '1', 'title': 'Diseño UX + arquitectura de modelos Django'},
            {'week': '2', 'title': 'Desarrollo del flujo funcional principal en Django + Tailwind'},
            {'week': '3', 'title': 'Integración Stripe Checkout + pruebas con Stripe CLI'},
            {'week': '4', 'title': 'Despliegue en producción + capacitación sobre Django Admin'},
        ]
    elif plan_key == 'crecimiento':
        scope = [
            'Todo lo del plan Validación, sin recortes',
            'Hasta 3 flujos principales sobre Django, con login + roles de usuario via Django Auth',
            'Panel de administración con métricas en tiempo real y exportación a CSV (Django Admin extendido)',
            'Asistente de IA integrado en tu sitio con Gemini API (24/7 para tus usuarios, entrenado con tu contenido)',
            'Correos transaccionales automáticos (registro, recuperación, recordatorios) vía Resend',
            'Soporte y ajustes menores por 60 días, con tests automatizados de Django en cada cambio',
        ]
        milestones = [
            {'week': '1', 'title': 'Diseño UX y arquitectura técnica sobre Django'},
            {'week': '2-3', 'title': 'Desarrollo de flujos principales en Django + Django Admin extendido'},
            {'week': '4', 'title': 'Integración del agente IA (Gemini) y flujos de correo Resend'},
            {'week': '5', 'title': 'Pruebas internas, suite de tests automatizados y ajustes finales'},
            {'week': '6', 'title': 'Despliegue en producción sobre PythonAnywhere'},
        ]
    else:  # a_medida
        scope = [
            'Todo lo del plan Crecimiento, escalado a la operación de tu empresa',
            'Integraciones B2B (CRM, ERP, contabilidad o tu API interna) sobre Django REST Framework',
            'Identidad visual y diseño UX completo en Tailwind con componentes propios',
            'Capacitación del equipo interno + documentación técnica (modelos, vistas, deploy)',
            'SLA y soporte prioritario por 90 días, con monitoreo de errores en producción',
            'Opción de contrato de mantenimiento mensual para iterar nuevas features',
        ]
        milestones = [
            {'week': '1-2', 'title': 'Descubrimiento, alcance, identidad visual e ingeniería de datos'},
            {'week': '3-5', 'title': 'Desarrollo de flujos principales y panel de admin sobre Django'},
            {'week': '6-7', 'title': 'Integraciones B2B (CRM, ERP, etc.) vía Django REST Framework'},
            {'week': '8-9', 'title': 'Pruebas con stakeholders + auditoría de seguridad + ajustes'},
            {'week': '10', 'title': 'Despliegue en producción + capacitación del equipo interno'},
        ]

    # Pull a 1-line essence from the idea_summary for the exec summary so it
    # doesn't read as a generic template. Falls back gracefully if empty.
    idea_essence = (inquiry.idea_summary or '').strip()
    if idea_essence:
        first_sentence = idea_essence.split('.')[0].strip()
        if len(first_sentence) > 220:
            first_sentence = first_sentence[:217] + '...'
        idea_clip = f' Tu idea ("{first_sentence}") encaja directamente con lo que YoCode construye semana a semana.'
    else:
        idea_clip = ''

    return {
        'title': f'Propuesta de Prototipo YoCode para {project_label}',
        'executive_summary': (
            f'{inquiry.full_name}, gracias por confiar en YoCode para construir tu Prototipo. '
            f'A partir de los detalles que compartiste te proponemos una solución lista para '
            f'producción en pocas semanas, construida sobre la misma infraestructura Django '
            f'que opera yocode.mx hoy mismo. Te entregamos código de tu propiedad, con tu marca '
            f'y sin sorpresas en el costo.{idea_clip}\n\n'
            f'Esta propuesta resume el alcance, cronograma, inversión y oportunidad de mercado '
            f'estimada para que tomes una decisión con la mayor cantidad de información posible.'
        ),
        'recommended_plan': plan_key,
        'scope_items': scope,
        'timeline_weeks': plan_meta['weeks'],
        'timeline_milestones': milestones,
        'investment_notes': (
            'La inversión cubre diseño UX, desarrollo en Django + Tailwind, integración Stripe, '
            'despliegue en producción y soporte inicial. El stack completo (Django, PostgreSQL, '
            'Tailwind, Stripe, Gemini API, ReportLab) ya está validado en producción en yocode.mx '
            'y es 100% tuyo desde el día 1. Hosting y dominio los contratas tú directamente '
            '($15 a $50 USD/mes). Pasado el periodo de soporte podemos firmar un contrato '
            'mensual de mantenimiento si lo deseas.'
        ),
        'next_steps': [
            'Agendar una llamada de descubrimiento de 30 minutos para afinar el alcance contigo',
            'Confirmar los detalles de la propuesta y resolver tus dudas en la llamada',
            'Definir la fecha de arranque y los términos comerciales que mejor se ajusten a tu caso',
            'Iniciar el cronograma de implementación una vez alineados',
        ],
    }


def _query_gemini(inquiry: MVPInquiry) -> tuple[dict, str, str]:
    """Returns (parsed_data, raw_response_text, model_name).

    Raises any exception so the caller can fall back to defaults.
    """
    api_key = getattr(settings, 'GEMINI_API_KEY', None)
    if not api_key:
        raise RuntimeError('GEMINI_API_KEY not configured')

    from google import genai
    from google.genai import types

    client = genai.Client(api_key=api_key)

    # Lazy-load assistant config so we use the same model the rest of the
    # platform is using right now (avoids drift between assistant + admin).
    from apps.assistant.models import AIAssistantConfig
    config = AIAssistantConfig.get_config()
    model_name = (config.model_name if config else 'gemini-2.0-flash') or 'gemini-2.0-flash'

    prompt = _build_gemini_prompt(inquiry)
    response = client.models.generate_content(
        model=model_name,
        contents=[types.Content(role='user', parts=[types.Part(text=prompt)])],
        config=types.GenerateContentConfig(
            temperature=0.4,
            max_output_tokens=2048,
            top_p=0.95,
            top_k=40,
        ),
    )
    raw = response.text or ''
    parsed = _parse_gemini_json(raw)
    return parsed, raw, model_name


def _build_gemini_refine_prompt(proposal: MVPProposal, instructions: str) -> str:
    """v3.68: build the prompt that asks Gemini to refine an existing MVP
    proposal based on free-form admin instructions.

    The prompt feeds Gemini the original inquiry context + the existing
    proposal JSON + the admin's modification instructions. Gemini returns a
    new JSON in the same schema as `_build_gemini_prompt`, so the caller can
    persist it the same way `generate_mvp_proposal_for_inquiry` does.
    """
    inquiry = proposal.inquiry
    existing = {
        'title': proposal.title,
        'executive_summary': proposal.executive_summary,
        'recommended_plan': proposal.recommended_plan,
        'scope_items': list(proposal.scope_items or []),
        'timeline_weeks': proposal.timeline_weeks,
        'timeline_milestones': list(proposal.timeline_milestones or []),
        'investment_notes': proposal.investment_notes,
        'next_steps': list(proposal.next_steps or []),
    }
    return f"""Eres un consultor de YoCode. Tu tarea es REFINAR una propuesta de Prototipo
existente con base en las instrucciones del admin. La nueva propuesta debe seguir
EXACTAMENTE el mismo esquema JSON que la propuesta original.

PROPUESTA ACTUAL:
```json
{json.dumps(existing, ensure_ascii=False, indent=2)}
```

INSTRUCCIONES DEL ADMIN:
\"\"\"
{instructions.strip()}
\"\"\"

CONTEXTO ORIGINAL DEL FOUNDER (para referencia, no hay que cambiarlo):
- Nombre del founder: {inquiry.full_name}
- Empresa o proyecto: {inquiry.company or '(no especificada)'}
- Etapa actual: {inquiry.get_stage_display()}
- Presupuesto estimado: {inquiry.get_budget_display()}
- La idea: {inquiry.idea_summary or '(sin descripción)'}

REGLAS:
1. Responde SOLO con el JSON refinado, sin texto antes o después.
2. Mantén EXACTAMENTE el mismo esquema: title, executive_summary, recommended_plan,
   scope_items, timeline_weeks, timeline_milestones, investment_notes, next_steps.
3. `recommended_plan` debe ser uno de: "validacion", "crecimiento", "a_medida".
4. `scope_items` debe tener 4 a 6 entregables concretos y verificables.
5. `timeline_milestones` debe sumar a `timeline_weeks` semanas en total.
6. Usa `tú` (informal) en español de México.
7. NO uses em dashes (—). Usa dos puntos, comas o paréntesis.
8. Aplica las instrucciones del admin de manera fiel. Si las instrucciones piden
   bajar el precio, cambia `recommended_plan` a uno más barato. Si piden cambiar
   el tono, ajusta `executive_summary`. Si piden agregar / quitar entregables,
   ajusta `scope_items` y los hitos en consecuencia.
9. EN `next_steps`: NO menciones pagos iniciales, contratos firmados ni montos.
   Los términos comerciales se discuten en la llamada.
"""


def _query_gemini_refine(proposal: MVPProposal, instructions: str) -> tuple[dict, str, str]:
    """v3.68: same shape as `_query_gemini` but uses the refine prompt.

    Returns (parsed_data, raw_response_text, model_name). Raises on any
    failure so the caller can decide whether to fall back (refining without
    Gemini just keeps the existing content + a note saying the refinement
    couldn't be applied).
    """
    api_key = getattr(settings, 'GEMINI_API_KEY', None)
    if not api_key:
        raise RuntimeError('GEMINI_API_KEY not configured')

    from google import genai
    from google.genai import types

    client = genai.Client(api_key=api_key)
    from apps.assistant.models import AIAssistantConfig
    config = AIAssistantConfig.get_config()
    model_name = (config.model_name if config else 'gemini-2.0-flash') or 'gemini-2.0-flash'

    prompt = _build_gemini_refine_prompt(proposal, instructions)
    response = client.models.generate_content(
        model=model_name,
        contents=[types.Content(role='user', parts=[types.Part(text=prompt)])],
        config=types.GenerateContentConfig(
            temperature=0.4,
            max_output_tokens=2048,
            top_p=0.95,
            top_k=40,
        ),
    )
    raw = response.text or ''
    parsed = _parse_gemini_json(raw)
    return parsed, raw, model_name


def refine_mvp_proposal_for_inquiry(
    proposal: MVPProposal,
    instructions: str,
    refined_by=None,
) -> MVPProposal:
    """v3.68: top-level entry point for the "Mejorar propuesta con IA" admin
    action. Takes an existing `MVPProposal` + free-form admin instructions,
    asks Gemini to refine it, and persists a NEW `MVPProposal` row (we never
    overwrite the previous version — keeping history lets the admin compare
    and revert).

    On Gemini failure, raises the underlying exception so the calling view
    can surface a clear admin-facing error (refinement without AI is not
    useful, unlike initial generation where a deterministic fallback works).

    Args:
        proposal: the source MVPProposal to refine.
        instructions: free-form Spanish text from the admin (the "Mejora /
            modifica" textarea on the detail page). Must be non-empty.
        refined_by: optional User who triggered the refinement (logged into
            `generated_by` on the new row).

    Returns:
        the new MVPProposal row.

    Raises:
        ValueError: if instructions is empty.
        Exception: any Gemini / parsing failure bubbles up.
    """
    if not instructions or not instructions.strip():
        raise ValueError('instructions must be a non-empty string')

    inquiry = proposal.inquiry
    data, raw_text, model_name = _query_gemini_refine(proposal, instructions)
    for key in ('title', 'executive_summary', 'recommended_plan',
                'scope_items', 'timeline_weeks', 'timeline_milestones',
                'next_steps'):
        if key not in data:
            raise ValueError(f'Gemini refine response missing required key: {key}')

    plan_key = data.get('recommended_plan', proposal.recommended_plan)
    if plan_key not in PLAN_PRICING:
        plan_key = proposal.recommended_plan if proposal.recommended_plan in PLAN_PRICING else 'crecimiento'
    plan_meta = PLAN_PRICING[plan_key]

    refined = MVPProposal.objects.create(
        inquiry=inquiry,
        title=data['title'][:200],
        executive_summary=data['executive_summary'],
        recommended_plan=plan_key,
        scope_items=list(data.get('scope_items') or []),
        timeline_weeks=int(data.get('timeline_weeks') or plan_meta['weeks']),
        timeline_milestones=list(data.get('timeline_milestones') or []),
        investment_total=plan_meta['total'],
        investment_breakdown=plan_meta['breakdown'],
        investment_notes=data.get('investment_notes', ''),
        next_steps=list(data.get('next_steps') or []),
        generated_by=refined_by,
        gemini_model=model_name,
        raw_gemini_response=raw_text[:10000],
    )
    return refined


def generate_mvp_proposal_for_inquiry(inquiry: MVPInquiry, generated_by=None) -> MVPProposal:
    """Top-level entry point. Calls Gemini, falls back to defaults on failure,
    persists an MVPProposal row and returns it.
    """
    raw_text = ''
    model_name = ''
    used_fallback = False

    try:
        data, raw_text, model_name = _query_gemini(inquiry)
        for key in ('title', 'executive_summary', 'recommended_plan',
                    'scope_items', 'timeline_weeks', 'timeline_milestones',
                    'next_steps'):
            if key not in data:
                raise ValueError(f'Gemini response missing required key: {key}')
    except Exception as exc:
        logger.warning(
            'Gemini MVP proposal generation failed for inquiry %s, using fallback: %s',
            inquiry.id, exc,
        )
        data = _build_fallback_proposal_data(inquiry)
        used_fallback = True

    plan_key = data.get('recommended_plan', 'crecimiento')
    if plan_key not in PLAN_PRICING:
        plan_key = _budget_to_plan(inquiry.budget, inquiry.stage)
    plan_meta = PLAN_PRICING[plan_key]

    proposal = MVPProposal.objects.create(
        inquiry=inquiry,
        title=data['title'][:200],
        executive_summary=data['executive_summary'],
        recommended_plan=plan_key,
        scope_items=list(data.get('scope_items') or []),
        timeline_weeks=int(data.get('timeline_weeks') or plan_meta['weeks']),
        timeline_milestones=list(data.get('timeline_milestones') or []),
        investment_total=plan_meta['total'],
        investment_breakdown=plan_meta['breakdown'],
        investment_notes=data.get('investment_notes', ''),
        next_steps=list(data.get('next_steps') or []),
        generated_by=generated_by,
        gemini_model=('fallback' if used_fallback else model_name),
        raw_gemini_response=raw_text[:10000],
    )
    return proposal
