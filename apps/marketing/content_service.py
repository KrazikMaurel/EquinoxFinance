"""
Gemini Marketing Engine: content generation service.

`generate_marketing_asset(params, generated_by)` is the top-level entry point.
It asks Gemini for a structured JSON marketing asset, validates it, falls back to
a deterministic on-brand template when GEMINI_API_KEY is missing or Gemini is
unreachable, sanitizes em dashes, persists a `MarketingAsset` row and returns it.

Mirrors the architecture of `apps.landing.proposal_service` (the proven,
battle-tested structured-generation + fallback pattern in this codebase).
"""
import json
import logging
import re

from django.conf import settings
from django.utils import timezone

from .models import MarketingAsset, MarketingStudioConfig
from .prompts import build_marketing_prompt

logger = logging.getLogger(__name__)

REQUIRED_KEYS = ('title', 'hook', 'body', 'cta', 'hashtags')


def _strip_em_dashes(text):
    """Brand rule: no em dashes anywhere. Replace U+2014 / U+2013 with ', '.

    Collapses an em dash used as a parenthetical (' — ') into ', ' and a bare
    em dash into ', ' so the result still reads cleanly in Spanish.
    """
    if not isinstance(text, str):
        return text
    text = text.replace(' — ', ', ').replace(' – ', ', ')
    text = text.replace('—', ', ').replace('–', ', ')
    return text


def _sanitize_payload(data):
    """Recursively strip em dashes from every string in the parsed payload."""
    if isinstance(data, dict):
        return {k: _sanitize_payload(v) for k, v in data.items()}
    if isinstance(data, list):
        return [_sanitize_payload(v) for v in data]
    return _strip_em_dashes(data)


def _parse_gemini_json(raw_text):
    """Extract the JSON object from the Gemini response (strips ```json fences)."""
    cleaned = (raw_text or '').strip()
    fence_match = re.search(r'```(?:json)?\s*(.+?)\s*```', cleaned, re.DOTALL)
    if fence_match:
        cleaned = fence_match.group(1)
    return json.loads(cleaned)


def _normalize_hashtags(value):
    """Return a clean, space-joined hashtag string from a list or string."""
    if isinstance(value, list):
        tags = [str(t).strip() for t in value if str(t).strip()]
    else:
        tags = str(value or '').split()
    norm = []
    for t in tags:
        t = t.strip()
        if not t:
            continue
        if not t.startswith('#'):
            t = '#' + t.lstrip('#')
        norm.append(t)
    return ' '.join(norm)


def _build_fallback_asset(params):
    """Deterministic on-brand asset when Gemini is unavailable. Always works."""
    topic = (params.get('topic') or 'construir software con IA').strip()
    asset_type = params.get('asset_type', 'ig_caption')

    base_hashtags = ['#YoCode', '#IA', '#SinSaberProgramar', '#Automatiza', '#EnEspañol']
    cta = 'Empieza tu prueba gratis de 7 días en yocode.mx'

    slides = []
    if asset_type == 'tiktok_script':
        body = (
            f'Escena 1: (muestras el resultado terminado) [{topic}]\n'
            'Escena 2: (cuentas cuánto tardaba antes) [Antes: horas]\n'
            'Escena 3: (lo haces con IA en español) [Con YoCode: minutos]\n'
            'Escena 4: (invitas a probar) [Pruébalo gratis]'
        )
        hook = f'Esto lo hice con IA en minutos: {topic}'
    elif asset_type == 'ig_carousel':
        body = ''
        slides = [
            {'headline': f'{topic}', 'body': 'Hoy lo construyes tú, con IA y en español.'},
            {'headline': 'El problema', 'body': 'Tienes el conocimiento, pero no sabes programar.'},
            {'headline': 'La solución', 'body': 'La IA convierte tu idea en una herramienta real.'},
            {'headline': 'Lo usas el mismo día', 'body': 'Sin esperar a un programador.'},
            {'headline': 'Tu turno', 'body': cta},
        ]
        hook = f'{topic}: paso a paso'
    elif asset_type == 'linkedin_post':
        body = (
            f'Todos somos expertos en algo, pero pocos saben cómo escalar esa experiencia.\n\n'
            f'Con IA hoy puedes convertir tu conocimiento sobre {topic} en una herramienta '
            f'que otros pagan por usar, sin saber programar.\n\n'
            f'En YoCode enseñamos exactamente eso, en español y con resultados el mismo día.'
        )
        hook = f'Tu conocimiento sobre {topic} puede convertirse en software.'
    else:  # ig_caption
        body = (
            f'Todos somos expertos en algo. La diferencia es quién sabe escalar esa experiencia.\n\n'
            f'Con IA puedes convertir lo que sabes sobre {topic} en una herramienta real, '
            f'en español y sin saber programar.'
        )
        hook = f'Convierte tu conocimiento en software: {topic}'

    return {
        'title': f'{topic[:60]}',
        'hook': hook,
        'body': body,
        'cta': cta,
        'hashtags': base_hashtags,
        'slides': slides,
    }


def _query_gemini(params):
    """Returns (parsed_data, raw_text, model_name, tokens_used).

    Raises on any failure so the caller can fall back to defaults.
    """
    api_key = getattr(settings, 'GEMINI_API_KEY', None)
    if not api_key:
        raise RuntimeError('GEMINI_API_KEY not configured')

    from google import genai
    from google.genai import types

    config = MarketingStudioConfig.get_config()
    model_name = (config.model_name or 'gemini-2.0-flash')

    prompt = build_marketing_prompt(
        asset_type=params['asset_type'],
        business_line=params['business_line'],
        goal=params['goal'],
        topic=params['topic'],
        content_pillar=params.get('content_pillar', ''),
        tone=params.get('tone', 'energetico'),
        extra_instructions=params.get('extra_instructions', ''),
        brand_system_prompt=config.brand_system_prompt,
    )

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=model_name,
        contents=[types.Content(role='user', parts=[types.Part(text=prompt)])],
        config=types.GenerateContentConfig(
            temperature=config.temperature,
            max_output_tokens=config.max_output_tokens,
            top_p=0.95,
            top_k=40,
        ),
    )
    raw = response.text or ''
    parsed = _parse_gemini_json(raw)

    # Token usage: prefer Gemini's metadata, fall back to a char-based estimate.
    tokens = 0
    usage = getattr(response, 'usage_metadata', None)
    if usage is not None:
        tokens = getattr(usage, 'total_token_count', 0) or 0
    if not tokens:
        tokens = (len(prompt) + len(raw)) // 4

    return parsed, raw, model_name, tokens


def generate_marketing_asset(params, generated_by=None):
    """Top-level entry point. Returns a persisted MarketingAsset.

    `params` keys: asset_type, business_line, goal, topic, content_pillar,
    tone, extra_instructions.
    """
    raw_text = ''
    model_name = ''
    tokens_used = 0
    used_fallback = False

    try:
        data, raw_text, model_name, tokens_used = _query_gemini(params)
        for key in REQUIRED_KEYS:
            if key not in data:
                raise ValueError(f'Gemini response missing required key: {key}')
    except Exception as exc:
        logger.warning(
            'Gemini marketing generation failed (type=%s), using fallback: %s',
            params.get('asset_type'), exc,
        )
        data = _build_fallback_asset(params)
        used_fallback = True

    # Brand-safety: strip em dashes from everything before persisting.
    data = _sanitize_payload(data)

    hashtags = _normalize_hashtags(data.get('hashtags'))
    title = (data.get('title') or params.get('topic') or 'Pieza de marketing')[:200]

    asset = MarketingAsset.objects.create(
        asset_type=params['asset_type'],
        business_line=params.get('business_line', 'course'),
        goal=params.get('goal', 'trial_signup'),
        topic=params.get('topic', '')[:300],
        content_pillar=params.get('content_pillar', '') or '',
        tone=params.get('tone', 'energetico'),
        extra_instructions=params.get('extra_instructions', '') or '',
        title=title,
        hook=data.get('hook', '') or '',
        body=data.get('body', '') or '',
        cta=data.get('cta', '') or '',
        hashtags=hashtags,
        structured_payload=data,
        raw_gemini_response=(raw_text or '')[:10000],
        generated_by=generated_by,
        gemini_model=('fallback' if used_fallback else model_name),
        tokens_used=tokens_used,
        status='ready',
    )
    return asset


# --- Daily budget / limit helpers (enforced in the view before generating) ---

def _today_assets():
    today = timezone.localdate()
    return MarketingAsset.objects.filter(created_at__date=today)


def _today_event_kits():
    from .models import EventKit
    today = timezone.localdate()
    return EventKit.objects.filter(created_at__date=today)


def generations_today():
    """How many pieces have been generated today (posts + event kits, incl. fallback)."""
    return _today_assets().count() + _today_event_kits().count()


def tokens_used_today():
    """Total Gemini tokens spent on marketing today (posts + event kits; fallbacks cost 0)."""
    from django.db.models import Sum
    asset_tokens = _today_assets().aggregate(t=Sum('tokens_used'))['t'] or 0
    kit_tokens = _today_event_kits().aggregate(t=Sum('tokens_used'))['t'] or 0
    return asset_tokens + kit_tokens


def budget_status():
    """Return a dict the view + template use to show remaining budget."""
    config = MarketingStudioConfig.get_config()
    gens = generations_today()
    toks = tokens_used_today()
    return {
        'enabled': config.is_enabled,
        'generations_today': gens,
        'generation_limit': config.daily_generation_limit,
        'generations_remaining': max(0, config.daily_generation_limit - gens),
        'tokens_today': toks,
        'token_budget': config.daily_token_budget,
        'tokens_remaining': max(0, config.daily_token_budget - toks),
        'generation_limit_reached': gens >= config.daily_generation_limit,
        'token_budget_reached': toks >= config.daily_token_budget,
    }
