"""
Sales-sheet generator: Gemini drafts the copy for a one-page sales PDF.

`generate_sales_sheet(params)` returns a persisted `SalesSheet`. Same structured
JSON + deterministic fallback architecture as the rest of the marketing engine.
The PDF itself is rendered on demand by `sales_pdf.render_sales_sheet_pdf`.
"""
import logging

from django.conf import settings

from .content_service import _parse_gemini_json, _sanitize_payload
from .models import SalesSheet, MarketingStudioConfig

logger = logging.getLogger(__name__)

FOCUS_LABELS = {
    'overview': 'YoCode en general (la marca y su propuesta completa)',
    'course': 'el curso de YoCode: $1,999 MXN, pago único, acceso de por vida, 14 lecciones + bonus, tutor IA, certificado',
    'franchise': 'el programa de licencia / licencia de marca blanca de YoCode para universidades, empresas y capacitadores',
    'mvp': 'el servicio de construcción de prototipos / MVP de YoCode para fundadores',
    'event': 'un taller o evento en vivo de YoCode',
}

REQUIRED_KEYS = ('headline', 'value_props', 'cta')


def _build_prompt(params):
    focus = FOCUS_LABELS.get(params['focus'], FOCUS_LABELS['overview'])
    extra = params.get('topic', '')
    audience = params.get('audience', '')
    return f"""Eres el estratega de ventas de YoCode.mx, una plataforma en español que enseña
a personas no técnicas a construir software y herramientas con IA, sin programar.

Crea el contenido de UNA hoja de ventas (un PDF de una página) cuyo enfoque es:
{focus}.
{f'Público objetivo: {audience}.' if audience else ''}
{f'Ángulo / notas del admin: {extra}.' if extra else ''}

DEVUELVE SOLO un objeto JSON con EXACTAMENTE estos campos:
```json
{{
  "headline": "titular potente de venta, orientado al resultado del cliente",
  "subheadline": "una frase de apoyo que refuerza el beneficio principal",
  "intro": "1 párrafo que engancha: nombra el dolor del cliente y la transformación que logra",
  "value_props": [{{"title": "beneficio corto y concreto", "body": "1 frase con el resultado tangible, no la característica"}}],
  "key_points": ["qué incluye o qué logra el cliente, punto concreto"],
  "who_for": ["segmento de público concreto (ej: dueños de negocio que pierden horas en Excel)"],
  "stats": [{{"value": "$1,999", "label": "pago único"}}],
  "guarantee": "frase de garantía que reduce el riesgo de comprar (ej: 7 días de garantía)",
  "cta": "llamado a la acción claro con el siguiente paso concreto",
  "contact_line": "línea de contacto, ej: yocode.mx · hola@yocode.mx"
}}
```

REGLAS:
1. Responde SOLO con el JSON, sin texto antes ni después.
2. Español de México, profesional pero cercano (tú). NADA de em dashes (la raya larga); usa dos puntos, comas o el punto medio.
3. Escribe para VENDER: liga cada beneficio a un resultado concreto del cliente (tiempo ahorrado, dinero, tranquilidad), no a una característica técnica. Usa lenguaje claro y emocional, frases cortas.
4. 'value_props': 3 a 5 beneficios orientados al resultado.
5. 'key_points': 3 a 6 puntos concretos (qué incluye, qué logra el cliente).
6. 'who_for': 3 a 4 segmentos de público concretos y reconocibles.
7. 'stats': 2 a 4 cifras de alto impacto (precio, duración, resultados).
8. 'guarantee': una sola frase honesta que reduzca el riesgo percibido.
9. Todo debe servir como herramienta de venta profesional, lista para imprimir o mandar por WhatsApp o correo.
"""


def _query_gemini(params):
    api_key = getattr(settings, 'GEMINI_API_KEY', None)
    if not api_key:
        raise RuntimeError('GEMINI_API_KEY not configured')

    from google import genai
    from google.genai import types

    config = MarketingStudioConfig.get_config()
    model_name = (config.model_name or 'gemini-2.0-flash')

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=model_name,
        contents=[types.Content(role='user', parts=[types.Part(text=_build_prompt(params))])],
        config=types.GenerateContentConfig(
            temperature=config.temperature, max_output_tokens=2048, top_p=0.95, top_k=40,
        ),
    )
    raw = response.text or ''
    parsed = _parse_gemini_json(raw)
    tokens = 0
    usage = getattr(response, 'usage_metadata', None)
    if usage is not None:
        tokens = getattr(usage, 'total_token_count', 0) or 0
    if not tokens:
        tokens = (len(raw) + 800) // 4
    return parsed, raw, model_name, tokens


def _real_testimonials(limit=3):
    """Snapshot up to `limit` REAL approved testimonials (from the homepage pool)
    so the sales PDF carries authentic social proof. Returns a list of dicts."""
    try:
        from apps.landing.models import ContactMessage
        qs = (ContactMessage.objects.filter(is_testimonial=True)
              .order_by('-testimonial_approved_at', '-created_at')[:limit])
        out = []
        for t in qs:
            quote = (t.testimonial_excerpt or t.message or '').strip()
            if not quote:
                continue
            out.append({
                'quote': quote[:400],
                'author': (t.full_name or 'Estudiante de YoCode').strip()[:80],
                'role': (t.testimonial_role or '').strip()[:80],
                'rating': int(t.rating) if t.rating else 5,
            })
        return out
    except Exception as exc:  # pragma: no cover - never break generation on this
        logger.warning('Could not load real testimonials for sales sheet: %s', exc)
        return []


def _build_fallback_sheet(params):
    focus = params.get('focus', 'overview')
    headlines = {
        'overview': 'Construye lo que sea con IA, sin saber programar',
        'course': 'Aprende a crear tu propio software con IA por $1,999 MXN',
        'franchise': 'Lleva YoCode a tu institución con tu propia marca',
        'mvp': 'Convierte tu idea en un producto funcional en semanas',
        'event': 'Vive un taller donde construyes algo real con IA',
    }
    return {
        'headline': headlines.get(focus, headlines['overview']),
        'subheadline': 'En español, paso a paso, y lo usas el mismo día.',
        'intro': ('Todos somos expertos en algo, pero pocos saben cómo escalar esa experiencia. '
                  'Con IA puedes convertir lo que sabes en herramientas reales, sin programar.'),
        'value_props': [
            {'title': 'Sin saber programar', 'body': 'No necesitas ser técnico para empezar.'},
            {'title': 'Lo usas el mismo día', 'body': 'Sales con algo tuyo, listo para usar.'},
            {'title': 'En español, para tu trabajo', 'body': 'Facturas, reportes, Excel, WhatsApp y más.'},
        ],
        'key_points': [
            '14 lecciones estructuradas + 1 lección bonus',
            'Tutor de IA que te acompaña paso a paso',
            'Certificado al terminar el curso',
            'Acceso de por vida con un solo pago',
        ],
        'who_for': [
            'Dueños de negocio que pierden horas en tareas repetitivas',
            'Profesionales que quieren automatizar su trabajo en Excel y reportes',
            'Emprendedores con una idea digital pero sin equipo técnico',
            'Cualquier persona curiosa que quiere aprender a crear con IA',
        ],
        'stats': [
            {'value': '$1,999', 'label': 'pago único (MXN)'},
            {'value': 'De por vida', 'label': 'acceso completo'},
            {'value': '15', 'label': 'lecciones'},
        ],
        'guarantee': 'Garantía de 7 días: si no es para ti, te devolvemos tu dinero.',
        'cta': 'Empieza hoy en yocode.mx con la prueba gratis de 7 días.',
        'contact_line': 'yocode.mx · Construye lo que sea con IA',
    }


def generate_sales_sheet(params, generated_by=None):
    raw_text = ''
    model_name = ''
    tokens_used = 0
    used_fallback = False
    try:
        data, raw_text, model_name, tokens_used = _query_gemini(params)
        for key in REQUIRED_KEYS:
            if key not in data:
                raise ValueError(f'Gemini sales response missing required key: {key}')
    except Exception as exc:
        logger.warning('Gemini sales-sheet generation failed, using fallback: %s', exc)
        data = _build_fallback_sheet(params)
        used_fallback = True

    data = _sanitize_payload(data)

    # Authentic social proof: snapshot real approved testimonials (homepage pool).
    testimonials = _real_testimonials(limit=3)
    guarantee = (data.get('guarantee') or '').strip()
    if not guarantee and params.get('focus') in (None, 'overview', 'course'):
        guarantee = 'Garantía de 7 días: si no es para ti, te devolvemos tu dinero.'

    sheet = SalesSheet.objects.create(
        focus=params.get('focus', 'overview'),
        audience=params.get('audience', '')[:200],
        topic=params.get('topic', '')[:300],
        headline=(data.get('headline') or 'YoCode')[:200],
        subheadline=(data.get('subheadline') or '')[:300],
        intro=data.get('intro', '') or '',
        value_props=data.get('value_props') or [],
        key_points=data.get('key_points') or [],
        who_for=data.get('who_for') or [],
        stats=data.get('stats') or [],
        testimonials=testimonials,
        guarantee=guarantee[:300],
        cta=data.get('cta', '') or '',
        contact_line=(data.get('contact_line') or 'yocode.mx')[:200],
        structured_payload=data,
        raw_gemini_response=(raw_text or '')[:10000],
        generated_by=generated_by,
        gemini_model=('fallback' if used_fallback else model_name),
        tokens_used=tokens_used,
        status='ready',
    )
    return sheet
