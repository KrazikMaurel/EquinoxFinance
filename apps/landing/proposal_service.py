"""
v3.26: Gemini-powered proposal generator for FranchiseInquiry.

`generate_proposal_for_inquiry(inquiry)` returns a fully-populated
`FranchiseProposal` instance (saved to DB) with structured proposal content
ready to render as a PDF. Falls back to a deterministic default proposal
when GEMINI_API_KEY is not configured or Gemini is unreachable, so the
admin tool always works (the fallback is plain text the admin can edit).
"""
import json
import logging
import re

from django.conf import settings

from .models import FranchiseInquiry, FranchiseProposal

logger = logging.getLogger(__name__)


# Anchor pricing per plan (matches /franquicia/ pricing cards as of v3.24)
PLAN_PRICING = {
    'lanzamiento': {
        'setup': '$1,499 USD',
        'monthly': '$349 USD/mes',
        'name': 'Lanzamiento',
    },
    'crecimiento': {
        'setup': '$3,999 USD',
        'monthly': '$899 USD/mes',
        'name': 'Crecimiento',
    },
    'medida': {
        'setup': 'Cotización a la medida',
        'monthly': 'A negociar',
        'name': 'Plan a la Medida',
    },
    'no_seguro': {
        'setup': 'Cotización a la medida',
        'monthly': 'A negociar',
        'name': 'A definir en la llamada',
    },
}


def _build_gemini_prompt(inquiry: FranchiseInquiry) -> str:
    """Build the prompt that asks Gemini for a structured JSON proposal."""
    return f"""Eres un consultor B2B de YoCode, una plataforma de aprendizaje con agente IA.
Acabamos de recibir una solicitud de propuesta. Tu tarea es generar una
propuesta personalizada en JSON con los siguientes campos exactos:

```json
{{
  "title": "Título corto y profesional de la propuesta",
  "executive_summary": "1 a 2 párrafos. Refleja entendimiento del proyecto y por qué YoCode es la opción correcta. Tono institucional pero cercano. Sin em-dashes.",
  "recommended_plan": "lanzamiento | crecimiento | medida",
  "scope_items": ["punto 1", "punto 2", "punto 3", "punto 4", "punto 5"],
  "timeline_weeks": 6,
  "timeline_milestones": [
    {{"week": "1-2", "title": "Diseño y configuración"}},
    {{"week": "3-4", "title": "Carga de contenido"}},
    {{"week": "5", "title": "Pruebas y ajustes"}},
    {{"week": "6", "title": "Lanzamiento"}}
  ],
  "investment_notes": "1 párrafo corto sobre la inversión y qué cubre.",
  "next_steps": ["paso 1", "paso 2", "paso 3"]
}}
```

CONTEXTO DE LA SOLICITUD:
- Nombre del prospecto: {inquiry.full_name}
- Correo: {inquiry.email}
- Organización: {inquiry.organization or '(no especificada)'}
- Tipo de organización: {inquiry.get_organization_type_display() if inquiry.organization_type else '(no especificado)'}
- Plan que solicitó: {inquiry.get_plan_interest_display()}
- Cuándo quieren empezar: {inquiry.get_timeline_display() if inquiry.timeline else '(no especificado)'}
- Mensaje del prospecto: {inquiry.message or '(sin mensaje)'}

REGLAS:
1. Responde SOLO con el JSON. Sin texto antes o después.
2. Usa `tú` (informal) en español de México.
3. NO uses em dashes (—). Usa dos puntos, comas o paréntesis.
4. `recommended_plan` debe ser uno de: "lanzamiento", "crecimiento", "medida".
5. `scope_items` debe tener 4 a 6 ítems concretos.
6. `timeline_milestones` debe sumar a `timeline_weeks` semanas en total.
7. Si el plan solicitado fue "no_seguro" o "medida", recomienda el más adecuado según el contexto.
8. EN `next_steps`: NO menciones pagos iniciales, contratos firmados ni montos. Los términos comerciales se discuten en la llamada. Enfócate en agendar la llamada, confirmar los detalles y arrancar el cronograma.
"""


def _parse_gemini_json(raw_text: str) -> dict:
    """Extract the JSON object from the Gemini response (it may include
    markdown fences ```json ... ``` that we strip)."""
    # Strip markdown fences
    cleaned = raw_text.strip()
    fence_match = re.search(r'```(?:json)?\s*(.+?)\s*```', cleaned, re.DOTALL)
    if fence_match:
        cleaned = fence_match.group(1)
    return json.loads(cleaned)


def _build_fallback_proposal_data(inquiry: FranchiseInquiry) -> dict:
    """When Gemini is unavailable, build a sensible default the admin can edit.
    Uses the inquiry data and the canonical plan pricing."""
    plan_key = inquiry.plan_interest if inquiry.plan_interest in PLAN_PRICING else 'no_seguro'
    plan_meta = PLAN_PRICING[plan_key]
    org_label = inquiry.organization or 'tu organización'

    return {
        'title': f'Propuesta YoCode para {org_label}',
        'executive_summary': (
            f'{inquiry.full_name}, gracias por confiar en YoCode para tu proyecto de aprendizaje '
            f'digital. A partir de los detalles compartidos te proponemos una plataforma con tu '
            f'marca y agente IA, lista para operar en pocas semanas. Esta propuesta resume el '
            f'alcance, cronograma e inversión inicial sugerida.'
        ),
        'recommended_plan': 'crecimiento' if plan_key == 'no_seguro' else plan_key,
        'scope_items': [
            'Plataforma de aprendizaje con tu marca y dominio propio',
            'Agente IA configurado con el contexto de tu material',
            'Panel de administración para gestionar contenido y alumnos',
            'Sistema de pagos integrado con Stripe',
            'Certificados generables para los alumnos',
            'Soporte y mantenimiento durante 12 meses',
        ],
        'timeline_weeks': 6,
        'timeline_milestones': [
            {'week': '1-2', 'title': 'Diseño y configuración inicial'},
            {'week': '3-4', 'title': 'Carga de contenido y entrenamiento del agente IA'},
            {'week': '5', 'title': 'Pruebas internas y ajustes finales'},
            {'week': '6', 'title': 'Lanzamiento al público'},
        ],
        'investment_notes': (
            'El pago inicial cubre desarrollo, branding y configuración del agente IA. La '
            'mensualidad cubre operación, soporte humano y mejoras continuas. Hosting y '
            'dominio los contratas tú directamente.'
        ),
        'next_steps': [
            'Agendar una llamada de 30 minutos para afinar el alcance contigo',
            'Confirmar los detalles de la propuesta y resolver tus dudas en la llamada',
            'Definir los términos comerciales que mejor se ajusten a tu caso',
            'Arrancar el cronograma de implementación una vez alineados',
        ],
    }


def _query_gemini(inquiry: FranchiseInquiry) -> tuple[dict, str, str]:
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


def _build_gemini_refine_prompt(proposal: FranchiseProposal, instructions: str) -> str:
    """v3.68: build the prompt that asks Gemini to refine an existing franchise
    proposal based on free-form admin instructions.

    Mirrors `apps.landing.mvp_proposal_service._build_gemini_refine_prompt`.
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
    return f"""Eres un consultor B2B de YoCode. Tu tarea es REFINAR una propuesta de licencia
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

CONTEXTO ORIGINAL DEL PROSPECTO (para referencia, no hay que cambiarlo):
- Nombre del prospecto: {inquiry.full_name}
- Organización: {inquiry.organization or '(no especificada)'}
- Tipo de organización: {inquiry.get_organization_type_display() if inquiry.organization_type else '(no especificado)'}
- Plan que solicitó: {inquiry.get_plan_interest_display()}
- Mensaje del prospecto: {inquiry.message or '(sin mensaje)'}

REGLAS:
1. Responde SOLO con el JSON refinado, sin texto antes o después.
2. Mantén EXACTAMENTE el mismo esquema: title, executive_summary, recommended_plan,
   scope_items, timeline_weeks, timeline_milestones, investment_notes, next_steps.
3. `recommended_plan` debe ser uno de: "lanzamiento", "crecimiento", "medida".
4. `scope_items` debe tener 4 a 6 ítems concretos.
5. `timeline_milestones` debe sumar a `timeline_weeks` semanas en total.
6. Usa `tú` (informal) en español de México.
7. NO uses em dashes (—). Usa dos puntos, comas o paréntesis.
8. Aplica las instrucciones del admin de manera fiel. Si las instrucciones piden
   bajar / subir el plan, cambia `recommended_plan` en consecuencia. Si piden
   cambiar el tono, ajusta `executive_summary`. Si piden agregar / quitar puntos
   del alcance, ajusta `scope_items` y los hitos en consecuencia.
9. EN `next_steps`: NO menciones pagos iniciales, contratos firmados ni montos.
   Los términos comerciales se discuten en la llamada.
"""


def _query_gemini_refine(proposal: FranchiseProposal, instructions: str) -> tuple[dict, str, str]:
    """v3.68: same shape as `_query_gemini` but uses the refine prompt."""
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


def refine_proposal_for_inquiry(
    proposal: FranchiseProposal,
    instructions: str,
    refined_by=None,
) -> FranchiseProposal:
    """v3.68: refine an existing franchise proposal using Gemini + admin
    instructions. Creates a NEW FranchiseProposal row (preserves history).

    Mirrors `apps.landing.mvp_proposal_service.refine_mvp_proposal_for_inquiry`.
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
        plan_key = proposal.recommended_plan if proposal.recommended_plan in PLAN_PRICING else 'medida'
    plan_meta = PLAN_PRICING[plan_key]

    refined = FranchiseProposal.objects.create(
        inquiry=inquiry,
        title=data['title'][:200],
        executive_summary=data['executive_summary'],
        recommended_plan=plan_key,
        scope_items=list(data.get('scope_items') or []),
        timeline_weeks=int(data.get('timeline_weeks') or 6),
        timeline_milestones=list(data.get('timeline_milestones') or []),
        investment_setup=plan_meta['setup'],
        investment_monthly=plan_meta['monthly'],
        investment_notes=data.get('investment_notes', ''),
        next_steps=list(data.get('next_steps') or []),
        generated_by=refined_by,
        gemini_model=model_name,
        raw_gemini_response=raw_text[:10000],
    )
    return refined


def generate_proposal_for_inquiry(inquiry: FranchiseInquiry, generated_by=None) -> FranchiseProposal:
    """Top-level entry point. Calls Gemini, falls back to defaults on failure,
    persists a FranchiseProposal row and returns it.
    """
    raw_text = ''
    model_name = ''
    used_fallback = False

    try:
        data, raw_text, model_name = _query_gemini(inquiry)
        # Validate the required keys are present
        for key in ('title', 'executive_summary', 'recommended_plan',
                    'scope_items', 'timeline_weeks', 'timeline_milestones',
                    'next_steps'):
            if key not in data:
                raise ValueError(f'Gemini response missing required key: {key}')
    except Exception as exc:
        logger.warning(
            'Gemini proposal generation failed for inquiry %s, using fallback: %s',
            inquiry.id, exc,
        )
        data = _build_fallback_proposal_data(inquiry)
        used_fallback = True

    # Resolve recommended plan to canonical pricing
    plan_key = data.get('recommended_plan', 'medida')
    if plan_key not in PLAN_PRICING:
        plan_key = 'medida'
    plan_meta = PLAN_PRICING[plan_key]

    proposal = FranchiseProposal.objects.create(
        inquiry=inquiry,
        title=data['title'][:200],
        executive_summary=data['executive_summary'],
        recommended_plan=plan_key,
        scope_items=list(data.get('scope_items') or []),
        timeline_weeks=int(data.get('timeline_weeks') or 6),
        timeline_milestones=list(data.get('timeline_milestones') or []),
        investment_setup=plan_meta['setup'],
        investment_monthly=plan_meta['monthly'],
        investment_notes=data.get('investment_notes', ''),
        next_steps=list(data.get('next_steps') or []),
        generated_by=generated_by,
        gemini_model=('fallback' if used_fallback else model_name),
        raw_gemini_response=raw_text[:10000],
    )
    return proposal
