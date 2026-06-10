"""
Gemini Marketing Engine: live-event kit generator.

`generate_event_kit(params, generated_by)` asks Gemini for a complete, structured
event kit (plan + invitations + campaign), validates it, falls back to a
deterministic on-brand kit when Gemini is unavailable, sanitizes em dashes, and
persists an `EventKit` row.

Reuses the sanitization + parsing helpers from `content_service` and the same
`MarketingStudioConfig` budget so events and posts share one isolated budget.
"""
import logging

from django.conf import settings

from .content_service import _parse_gemini_json, _sanitize_payload
from .models import EventKit, MarketingStudioConfig
from .prompts import build_event_prompt

logger = logging.getLogger(__name__)

REQUIRED_KEYS = ('title', 'summary', 'agenda', 'invitations')


def _build_fallback_kit(params):
    """Deterministic on-brand event kit when Gemini is unavailable."""
    topic = (params.get('topic') or 'crear cosas increíbles con IA').strip()
    location = params.get('location') or 'el lugar del evento'
    size = params.get('target_size') or '5-10'

    return {
        'title': f'Taller YoCode: {topic}',
        'summary': (
            f'Un taller práctico e íntimo para {size} personas donde mostramos, en vivo, '
            f'cómo cualquiera con computadora e internet puede construir herramientas reales '
            f'con IA, sin saber programar. Tema central: {topic}.'
        ),
        'value_proposition': 'Sales del taller con una herramienta hecha por ti, el mismo día.',
        'agenda': [
            {'time': '0:00', 'activity': 'Bienvenida y presentación de YoCode'},
            {'time': '0:10', 'activity': 'Demo en vivo: de una idea a una herramienta con IA'},
            {'time': '0:35', 'activity': 'Construye contigo: cada quien crea algo propio'},
            {'time': '1:05', 'activity': 'Casos reales y resultados'},
            {'time': '1:20', 'activity': 'Cierre, preguntas y siguiente paso (prueba gratis)'},
        ],
        'demos': [
            'Una página web sencilla creada con IA en minutos',
            'Un automatizador de Excel que ordena datos solo',
            'Un catálogo de productos listo para WhatsApp',
        ],
        'audience_sources': [
            'Grupos locales de emprendedores y cámaras de comercio',
            'Coworkings y cafés de negocios de tu ciudad',
            'Comunidades de Facebook y WhatsApp de tu sector',
            'Tu propia red de LinkedIn e Instagram',
            'Universidades y centros de capacitación cercanos',
        ],
        'invitations': {
            'linkedin_connection': (
                'Hola, organizo un taller pequeño donde enseño a crear herramientas con IA '
                'sin programar. Me encantaría invitarte, ¿te comparto los detalles?'
            ),
            'linkedin_post': (
                f'Estoy organizando un taller práctico para {size} personas: {topic}.\n\n'
                'En 90 minutos construyes tu propia herramienta con IA, sin saber programar.\n\n'
                'Cupos limitados. ¿Te interesa? Escríbeme y te paso los detalles.'
            ),
            'instagram_dm': (
                f'Hola! Voy a hacer un taller chiquito de IA ({topic}). Se construye algo '
                'real el mismo día, sin programar. ¿Te late que te pase los detalles?'
            ),
            'whatsapp': (
                f'Hola! Te invito a un taller en vivo: {topic}. Es para pocas personas y '
                'sales con una herramienta hecha por ti. ¿Te aparto un lugar?'
            ),
            'email_subject': f'Te invito a un taller en vivo: {topic}',
            'email_body': (
                f'Hola,\n\nEstoy organizando un taller práctico e íntimo en {location} donde '
                f'aprenderás a crear herramientas con IA sin saber programar. Sales con algo '
                f'tuyo, hecho el mismo día.\n\nCupos limitados a {size} personas. Si te interesa, '
                'respóndeme este correo y te aparto un lugar.\n\nNos vemos,\nEl equipo de YoCode'
            ),
        },
        'campaign_timeline': [
            {'when': '14 días antes', 'action': 'Publica el anuncio del taller en LinkedIn e Instagram'},
            {'when': '10 días antes', 'action': 'Envía invitaciones personales por DM y WhatsApp'},
            {'when': '5 días antes', 'action': 'Comparte un testimonio o demo corta para generar interés'},
            {'when': '2 días antes', 'action': 'Recuerda a los confirmados e invita a los indecisos'},
            {'when': 'Día del evento', 'action': 'Envía recordatorio con hora y ubicación o liga'},
        ],
        'follow_up': (
            'Gracias por venir al taller. Aquí está tu acceso a la prueba gratis de 7 días '
            'para que sigas construyendo. Si te gustó, el curso completo te da acceso de por vida.'
        ),
        'logistics_checklist': [
            'Confirmar lugar o liga de videollamada',
            'Probar internet, proyector o pantalla compartida',
            'Tener listas las demos y los prompts de ejemplo',
            'Llevar una hoja de registro para correos y WhatsApp',
            'Preparar el siguiente paso (liga a la prueba gratis)',
        ],
    }


def _query_gemini(params):
    """Returns (parsed_data, raw_text, model_name, tokens_used). Raises on failure."""
    api_key = getattr(settings, 'GEMINI_API_KEY', None)
    if not api_key:
        raise RuntimeError('GEMINI_API_KEY not configured')

    from google import genai
    from google.genai import types

    config = MarketingStudioConfig.get_config()
    model_name = (config.model_name or 'gemini-2.0-flash')

    prompt = build_event_prompt(
        event_format=params['event_format'],
        audience=params['audience'],
        business_line=params.get('business_line', 'course'),
        goal=params['goal'],
        location=params.get('location', ''),
        target_size=params.get('target_size', ''),
        event_date=params.get('event_date', ''),
        topic=params['topic'],
        extra_instructions=params.get('extra_instructions', ''),
        brand_system_prompt=config.brand_system_prompt,
    )

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=model_name,
        contents=[types.Content(role='user', parts=[types.Part(text=prompt)])],
        config=types.GenerateContentConfig(
            temperature=config.temperature,
            max_output_tokens=max(config.max_output_tokens, 3072),
            top_p=0.95,
            top_k=40,
        ),
    )
    raw = response.text or ''
    parsed = _parse_gemini_json(raw)

    tokens = 0
    usage = getattr(response, 'usage_metadata', None)
    if usage is not None:
        tokens = getattr(usage, 'total_token_count', 0) or 0
    if not tokens:
        tokens = (len(prompt) + len(raw)) // 4

    return parsed, raw, model_name, tokens


def generate_event_kit(params, generated_by=None):
    """Top-level entry point. Returns a persisted EventKit."""
    raw_text = ''
    model_name = ''
    tokens_used = 0
    used_fallback = False

    try:
        data, raw_text, model_name, tokens_used = _query_gemini(params)
        for key in REQUIRED_KEYS:
            if key not in data:
                raise ValueError(f'Gemini event response missing required key: {key}')
    except Exception as exc:
        logger.warning('Gemini event generation failed, using fallback: %s', exc)
        data = _build_fallback_kit(params)
        used_fallback = True

    data = _sanitize_payload(data)
    invitations = data.get('invitations') or {}
    if not isinstance(invitations, dict):
        invitations = {}

    kit = EventKit.objects.create(
        event_format=params.get('event_format', 'presencial'),
        audience=params.get('audience', 'emprendedores'),
        business_line=params.get('business_line', 'course'),
        goal=params.get('goal', 'signups'),
        location=params.get('location', '')[:200],
        target_size=params.get('target_size', '')[:60],
        event_date=params.get('event_date', '')[:120],
        topic=params.get('topic', '')[:300],
        extra_instructions=params.get('extra_instructions', '') or '',
        title=(data.get('title') or params.get('topic') or 'Evento YoCode')[:200],
        summary=data.get('summary', '') or '',
        value_proposition=data.get('value_proposition', '') or '',
        agenda=data.get('agenda') or [],
        demos=data.get('demos') or [],
        audience_sources=data.get('audience_sources') or [],
        invitations=invitations,
        campaign_timeline=data.get('campaign_timeline') or [],
        follow_up=data.get('follow_up', '') or '',
        logistics_checklist=data.get('logistics_checklist') or [],
        structured_payload=data,
        raw_gemini_response=(raw_text or '')[:10000],
        generated_by=generated_by,
        gemini_model=('fallback' if used_fallback else model_name),
        tokens_used=tokens_used,
        status='ready',
    )
    return kit
