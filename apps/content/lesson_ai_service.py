"""
Gemini-powered lesson draft generator (v3.81).

`generate_lesson_draft(params)` asks Gemini for the STRUCTURED prose of a lesson
(title, outcomes, steps, takeaway, etc.) and then assembles the final lesson HTML
in Python, following `lessons_desing.md` exactly. Building the markup ourselves
(instead of asking Gemini for raw HTML) guarantees the design contract: correct
hero gradient per track, `icon-glass` on saturated containers, `stroke-width="1.5"`,
the mandatory block anatomy, and zero em dashes.

Reuses the same Gemini infrastructure as the rest of the platform: the
`google.genai` client and the model name from `AIAssistantConfig` (the canonical
model config also used by `apps.landing.proposal_service`). Falls back to a
deterministic, design-compliant draft when Gemini is unavailable.
"""
import html
import json
import logging
import re

from django.conf import settings

logger = logging.getLogger(__name__)


# Track style contract (mirrors lessons_desing.md §2 + §8).
TRACK_STYLES = {
    'fundamentos': {
        'gradient': 'from-brand-600 via-brand-700 to-indigo-800',
        'light': 'brand', 'accent': 'brand',
        'eyebrow': 'Fundamentos', 'lesson_type': 'foundation',
    },
    'proyectos': {
        'gradient': 'from-accent-500 via-accent-600 to-orange-700',
        'light': 'accent', 'accent': 'accent',
        'eyebrow': 'Proyectos reales', 'lesson_type': 'practical',
    },
    'profesional': {
        'gradient': 'from-indigo-600 via-blue-700 to-cyan-700',
        'light': 'indigo', 'accent': 'indigo',
        'eyebrow': 'Trabajo profesional', 'lesson_type': 'practical',
    },
    'herramientas_vida': {
        'gradient': 'from-purple-600 via-purple-700 to-fuchsia-700',
        'light': 'purple', 'accent': 'purple',
        'eyebrow': 'Herramientas reales · Vida diaria', 'lesson_type': 'practical',
    },
    'herramientas_oficina': {
        'gradient': 'from-purple-600 via-purple-700 to-fuchsia-700',
        'light': 'purple', 'accent': 'purple',
        'eyebrow': 'Herramientas reales · Trabajo y oficina', 'lesson_type': 'practical',
    },
    'herramientas_eventos': {
        'gradient': 'from-pink-600 via-rose-700 to-fuchsia-700',
        'light': 'pink', 'accent': 'pink',
        'eyebrow': 'Herramientas reales · Eventos', 'lesson_type': 'practical',
    },
    'herramientas_negocios': {
        'gradient': 'from-emerald-600 via-green-700 to-teal-700',
        'light': 'emerald', 'accent': 'emerald',
        'eyebrow': 'Herramientas reales · Pequeños negocios', 'lesson_type': 'practical',
    },
    'herramientas_datos': {
        'gradient': 'from-cyan-600 via-blue-700 to-indigo-700',
        'light': 'cyan', 'accent': 'cyan',
        'eyebrow': 'Herramientas reales · Datos y finanzas', 'lesson_type': 'practical',
    },
    'herramientas_texto': {
        'gradient': 'from-amber-600 via-orange-700 to-red-700',
        'light': 'amber', 'accent': 'amber',
        'eyebrow': 'Herramientas reales · Texto y comunicación', 'lesson_type': 'practical',
    },
}

TRACK_CHOICES = [
    ('herramientas_vida', 'Herramientas reales · Vida diaria'),
    ('herramientas_oficina', 'Herramientas reales · Trabajo y oficina'),
    ('herramientas_eventos', 'Herramientas reales · Eventos'),
    ('herramientas_negocios', 'Herramientas reales · Pequeños negocios'),
    ('herramientas_datos', 'Herramientas reales · Datos y finanzas'),
    ('herramientas_texto', 'Herramientas reales · Texto y comunicación'),
    ('fundamentos', 'Fundamentos (curso 1-5)'),
    ('proyectos', 'Proyectos reales (curso 6-10)'),
    ('profesional', 'Trabajo profesional'),
]

# Sparkles icon (Heroicons v2) for the AI-authored hero + step badge.
_SPARKLES_PATH = ('M9.813 15.904L9 18.75l-.813-2.846a4.5 4.5 0 00-3.09-3.09L2.25 12l2.846-.813a4.5 4.5 '
                  '0 003.09-3.09L9 5.25l.813 2.846a4.5 4.5 0 003.09 3.09L15.75 12l-2.846.813a4.5 4.5 '
                  '0 00-3.09 3.09zM18.259 8.715L18 9.75l-.259-1.035a3.375 3.375 0 00-2.456-2.456L14.25 '
                  '6l1.035-.259a3.375 3.375 0 002.456-2.456L18 2.25l.259 1.035a3.375 3.375 0 002.456 '
                  '2.456L21.75 6l-1.035.259a3.375 3.375 0 00-2.456 2.456z')

REQUIRED_KEYS = ('title', 'teaser', 'outcomes', 'steps', 'takeaway')


def _strip_em_dashes(text):
    if not isinstance(text, str):
        return text
    text = text.replace(' — ', ', ').replace(' – ', ', ')
    return text.replace('—', ', ').replace('–', ', ')


def _esc(text):
    """Escape a plain-text string for safe insertion as an HTML text node."""
    return html.escape(_strip_em_dashes(str(text or '')).strip())


def _sanitize(data):
    if isinstance(data, dict):
        return {k: _sanitize(v) for k, v in data.items()}
    if isinstance(data, list):
        return [_sanitize(v) for v in data]
    return _strip_em_dashes(data)


def _parse_gemini_json(raw_text):
    cleaned = (raw_text or '').strip()
    fence = re.search(r'```(?:json)?\s*(.+?)\s*```', cleaned, re.DOTALL)
    if fence:
        cleaned = fence.group(1)
    return json.loads(cleaned)


def _clamp_duration(value):
    try:
        n = int(value)
    except (TypeError, ValueError):
        n = 30
    return max(25, min(50, n))


# --- HTML assembly (lessons_desing.md compliant) ---

def _hero_html(style, title, teaser, minutes):
    light = style['light']
    return f'''<div class="bg-gradient-to-br {style['gradient']} text-white rounded-2xl p-5 md:p-8 mb-8 shadow-xl relative overflow-hidden">
    <div aria-hidden="true" class="absolute inset-0 opacity-10">
        <div class="absolute top-4 right-4 w-32 h-32 border border-white/30 rounded-full"></div>
        <div class="absolute bottom-4 left-4 w-20 h-20 border border-white/20 rounded-full"></div>
    </div>
    <div class="relative">
        <div class="flex items-center gap-3 mb-4">
            <div class="icon-glass w-10 h-10 md:w-12 md:h-12 bg-white/20 rounded-xl flex items-center justify-center backdrop-blur-sm">
                <svg class="w-5 h-5 md:w-7 md:h-7 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="{_SPARKLES_PATH}"/>
                </svg>
            </div>
            <div>
                <span class="text-{light}-200 text-base font-medium uppercase tracking-wider">{_esc(style['eyebrow'])}</span>
            </div>
        </div>
        <h2 class="text-2xl md:text-3xl lg:text-4xl font-bold mb-3 leading-tight">{_esc(title)}</h2>
        <p class="text-{light}-100 text-base md:text-lg leading-relaxed max-w-2xl">{_esc(teaser)}</p>
        <div class="mt-4 inline-flex items-center gap-2 bg-white/15 backdrop-blur-sm rounded-lg px-3 py-1.5">
            <svg class="w-4 h-4 text-{light}-200" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"/>
            </svg>
            <span class="text-{light}-100 text-base font-medium">Tiempo estimado: {minutes} minutos</span>
        </div>
    </div>
</div>'''


def _outcomes_html(outcomes):
    items = []
    for outcome in outcomes[:4]:
        items.append(f'''        <li class="flex items-start gap-3">
            <span class="icon-glass w-6 h-6 rounded-full bg-gradient-to-br from-green-500 to-green-600 flex items-center justify-center flex-shrink-0 mt-0.5">
                <svg class="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M5 13l4 4L19 7"/>
                </svg>
            </span>
            <span>{_esc(outcome)}</span>
        </li>''')
    inner = '\n'.join(items)
    return f'''<div class="bg-white rounded-2xl shadow-lg border border-slate-200 p-5 md:p-7 mb-8">
    <div class="flex items-center gap-3 mb-5">
        <span class="inline-flex items-center gap-2 bg-brand-100 text-brand-700 text-base font-bold px-4 py-1.5 rounded-full border border-brand-200">
            <svg class="w-4 h-4 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"/>
            </svg>
            Lo que vas a tener al final
        </span>
    </div>
    <ul class="space-y-3 text-slate-700">
{inner}
    </ul>
</div>'''


def _prompt_block_html(prompt_text):
    return f'''    <div class="bg-slate-900 rounded-xl overflow-hidden ml-0 md:ml-16 mt-4">
        <div class="px-4 py-2 bg-slate-800 text-slate-300 text-base font-mono">PROMPT</div>
        <pre class="p-4 overflow-x-auto"><code class="text-green-400 font-mono text-base leading-relaxed">{_esc(prompt_text)}</code></pre>
    </div>'''


def _tip_block_html(tip_text):
    return f'''    <div class="bg-amber-50 border border-amber-200 rounded-xl p-4 ml-0 md:ml-16 mt-4">
        <p class="text-amber-900 text-base md:text-lg leading-relaxed">
            <strong>Tip:</strong> {_esc(tip_text)}
        </p>
    </div>'''


def _step_html(style, n, step):
    accent = style['accent']
    heading = step.get('heading', '') if isinstance(step, dict) else ''
    body = step.get('body', '') if isinstance(step, dict) else str(step)
    extra = ''
    if isinstance(step, dict):
        if step.get('prompt'):
            extra += '\n' + _prompt_block_html(step['prompt'])
        if step.get('tip'):
            extra += '\n' + _tip_block_html(step['tip'])
    return f'''<div class="bg-white rounded-2xl shadow-lg border border-slate-200 p-5 md:p-7 mb-6">
    <div class="flex items-start gap-4 mb-4">
        <div class="icon-glass w-12 h-12 rounded-xl bg-gradient-to-br from-{accent}-500 to-{accent}-600 flex items-center justify-center flex-shrink-0 shadow-lg shadow-{accent}-500/30">
            <span class="text-white font-bold text-lg">{n}</span>
        </div>
        <div>
            <h3 class="text-xl md:text-2xl font-bold text-slate-900 mb-1">{_esc(heading)}</h3>
        </div>
    </div>
    <p class="text-slate-600 text-base md:text-lg ml-0 md:ml-16">{_esc(body)}</p>{extra}
</div>'''


def _warning_html(warning_text):
    return f'''<div class="bg-red-50 border border-red-200 rounded-xl p-4 mb-6">
    <p class="text-red-900 text-base md:text-lg leading-relaxed">
        <strong>Cuidado:</strong> {_esc(warning_text)}
    </p>
</div>'''


def _takeaway_html(style, takeaway):
    light = style['light']
    return f'''<div class="bg-gradient-to-br {style['gradient']} text-white rounded-2xl p-5 md:p-8 shadow-xl">
    <h3 class="text-xl md:text-2xl font-bold mb-3">Lo que aprendiste hoy</h3>
    <p class="text-{light}-100 text-base md:text-lg leading-relaxed">{_esc(takeaway)}</p>
</div>'''


def assemble_lesson_html(data, track):
    """Build the full, design-compliant lesson HTML from structured prose."""
    style = TRACK_STYLES.get(track, TRACK_STYLES['herramientas_vida'])
    minutes = _clamp_duration(data.get('time_minutes', 30))
    parts = ['<div class="prose prose-slate max-w-none">']
    parts.append(_hero_html(style, data.get('title', ''), data.get('teaser', ''), minutes))
    outcomes = [o for o in (data.get('outcomes') or []) if o][:4]
    if outcomes:
        parts.append(_outcomes_html(outcomes))
    steps = [s for s in (data.get('steps') or []) if s][:6]
    for i, step in enumerate(steps, start=1):
        parts.append(_step_html(style, i, step))
    if data.get('warning'):
        parts.append(_warning_html(data['warning']))
    parts.append(_takeaway_html(style, data.get('takeaway', '')))
    parts.append('</div>')
    return '\n\n'.join(parts)


# --- Gemini call + fallback ---

def _build_prompt(params):
    track = params['track']
    style = TRACK_STYLES.get(track, TRACK_STYLES['herramientas_vida'])
    return f"""Eres el autor de lecciones de YoCode, una plataforma en español (México) que
enseña a personas NO técnicas a construir herramientas con IA, sin programar.

Escribe el contenido de UNA lección sobre este tema:
\"\"\"{params['topic'].strip()}\"\"\"

Pista de pista / track: {style['eyebrow']}.

DEVUELVE SOLO un objeto JSON con EXACTAMENTE estos campos:
```json
{{
  "title": "título corto y atractivo de la lección",
  "subtitle": "subtítulo de una línea",
  "description": "descripción de 2 a 3 frases para el catálogo",
  "ai_context": "resumen de 2 a 3 frases del tema, para el tutor IA",
  "teaser": "una frase gancho que va bajo el título en el hero",
  "time_minutes": 30,
  "outcomes": ["resultado concreto 1", "resultado concreto 2", "resultado concreto 3"],
  "steps": [
    {{"heading": "Verbo + acción (ej: Abre ChatGPT y pega este prompt)", "body": "1 a 3 frases de qué hacer", "prompt": "(opcional) un prompt copiable", "tip": "(opcional) un tip"}}
  ],
  "warning": "(opcional) una advertencia de algo que podría salir mal",
  "takeaway": "el aprendizaje transferible, no solo el artefacto"
}}
```

REGLAS:
1. Responde SOLO con el JSON, sin texto antes ni después.
2. Español de México, informal (tú, nunca usted). NADA de em dashes (la raya larga); usa dos puntos, comas o el punto medio.
3. 'outcomes': 2 a 4 resultados, cada uno un artefacto o habilidad concreta (ej: "un PDF listo para mandar"), nunca algo vago.
4. 'steps': 3 a 6 pasos. Cada 'heading' empieza con un verbo. Solo 1 o 2 pasos llevan 'prompt'.
5. 'time_minutes' entre 25 y 50.
6. No uses jerga técnica sin explicarla en una frase la primera vez.
7. Solo herramientas permitidas: ChatGPT, Claude, Gemini, VS Code, Excel, Google Sheets, Word, Google Docs, WhatsApp, Netlify Drop, Squoosh, Python.
"""


def _query_gemini(params):
    api_key = getattr(settings, 'GEMINI_API_KEY', None)
    if not api_key:
        raise RuntimeError('GEMINI_API_KEY not configured')

    from google import genai
    from google.genai import types

    from apps.assistant.models import AIAssistantConfig
    config = AIAssistantConfig.get_config()
    model_name = (config.model_name if config else 'gemini-2.0-flash') or 'gemini-2.0-flash'

    prompt = _build_prompt(params)
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=model_name,
        contents=[types.Content(role='user', parts=[types.Part(text=prompt)])],
        config=types.GenerateContentConfig(
            temperature=0.7, max_output_tokens=3072, top_p=0.95, top_k=40,
        ),
    )
    raw = response.text or ''
    parsed = _parse_gemini_json(raw)
    return parsed, raw, model_name


def _build_fallback_draft(params):
    topic = (params.get('topic') or 'crear algo con IA').strip()
    return {
        'title': topic[:80].capitalize(),
        'subtitle': f'Aprende a {topic[:120]} con IA, paso a paso.',
        'description': f'En esta lección aprendes a {topic[:200]} usando IA, sin saber programar.',
        'ai_context': f'La lección enseña a {topic[:200]} con ayuda de un asistente de IA, paso a paso y en español.',
        'teaser': f'Hoy construyes algo real: {topic[:120]}.',
        'time_minutes': 30,
        'outcomes': [
            'Una herramienta lista para usar el mismo día',
            'Un prompt reutilizable que puedes adaptar',
            'La confianza de que puedes hacerlo solo',
        ],
        'steps': [
            {'heading': 'Abre tu asistente de IA y descríbele tu meta',
             'body': 'Dile en español qué quieres lograr, con tus palabras.',
             'prompt': f'Ayúdame a {topic}. Explícame paso a paso, en español sencillo.'},
            {'heading': 'Pega el resultado y pruébalo',
             'body': 'Copia lo que te dio la IA y úsalo. Si algo no sirve, pídele que lo corrija.',
             'tip': 'Si no entiendes una palabra, pídele a la IA que te la explique como si tuvieras 10 años.'},
            {'heading': 'Ajusta el resultado a tu caso',
             'body': 'Cámbiale los datos para que quede a tu medida y guárdalo para reusarlo.'},
        ],
        'warning': 'No compartas datos sensibles (contraseñas, datos bancarios) con la IA.',
        'takeaway': 'Aprendiste a darle a la IA tres cosas: contexto, datos y el formato de salida que quieres.',
    }


def generate_lesson_draft(params):
    """Top-level entry point. Returns a dict of Lesson fields, including the
    assembled `content` HTML, ready to pre-fill the create-lesson form.

    params: {topic, track, duration?}
    """
    track = params.get('track')
    if track not in TRACK_STYLES:
        track = 'herramientas_vida'
        params['track'] = track

    used_fallback = False
    model_name = ''
    try:
        data, _raw, model_name = _query_gemini(params)
        for key in REQUIRED_KEYS:
            if key not in data:
                raise ValueError(f'Gemini lesson response missing required key: {key}')
    except Exception as exc:
        logger.warning('Gemini lesson generation failed, using fallback: %s', exc)
        data = _build_fallback_draft(params)
        used_fallback = True

    data = _sanitize(data)
    style = TRACK_STYLES[track]

    # Duration: explicit form value wins, else AI value, clamped to [25, 50].
    minutes = _clamp_duration(params.get('duration') or data.get('time_minutes', 30))
    data['time_minutes'] = minutes

    content_html = assemble_lesson_html(data, track)

    return {
        'title': (data.get('title') or '')[:200],
        'subtitle': (data.get('subtitle') or '')[:300],
        'description': data.get('description') or '',
        'ai_context': data.get('ai_context') or '',
        'content': content_html,
        'lesson_type': style['lesson_type'],
        'estimated_duration': minutes,
        'track': track,
        'gemini_model': ('fallback' if used_fallback else model_name),
        'used_fallback': used_fallback,
    }
