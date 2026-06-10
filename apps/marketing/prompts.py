"""
Prompt builders for the Gemini Marketing Engine.

`build_marketing_prompt(params)` returns the full prompt sent to Gemini: the
admin-editable brand system prompt (from MarketingStudioConfig) followed by a
per-format template that pins the exact JSON structure we want back.

All templates ask for the SAME top-level JSON envelope so the parser and the UI
stay format-agnostic:

    {
      "title":    "<internal label>",
      "hook":     "<scroll-stopping opening / first 2 seconds>",
      "body":     "<script beats / caption / post body, plain text with newlines>",
      "cta":      "<single call to action>",
      "hashtags": ["#uno", "#dos", ...],
      "slides":   [ {"headline": "...", "body": "..."} ]   // carousel only, else []
    }
"""

# Human-readable labels, kept in sync with models.py choice vocabularies.
LINE_LABELS = {
    'course': 'el curso de YoCode ($1,999 MXN, pago único, acceso de por vida) para individuos',
    'franchise': 'el programa de licencia / licencia de marca blanca de YoCode (B2B: universidades, empresas, capacitadores)',
    'mvp': 'el servicio de construcción de prototipos / MVP de YoCode (B2B: fundadores y startups)',
    'general': 'la marca YoCode en general',
}

GOAL_LABELS = {
    'awareness': 'dar a conocer la marca y generar alcance',
    'trial_signup': 'que la persona inicie la prueba gratis de 7 días',
    'purchase': 'que la persona compre el curso',
    'b2b_lead': 'que una organización deje sus datos como prospecto B2B',
}

PILLAR_LABELS = {
    'build_in_public': 'Lo construí en X minutos: muestra un resultado real hecho con IA, primero el resultado y luego el cómo',
    'transformation': 'Antes vs. después: el dolor de hacerlo manual contra la versión automatizada',
    'prompt_drop': 'El prompt que uso: un prompt reutilizable y copiable que logra algo útil',
    'student_win': 'Historia de un alumno: un caso real de alguien que logró algo con YoCode',
    'myth_busting': 'Rompiendo mitos: derriba una objeción común (no necesitas programar, no es caro)',
    'founder_pov': 'Detrás de cámaras: la voz del fundador, por qué existe YoCode, cómo se construye con IA',
}

TONE_LABELS = {
    'energetico': 'energético y rápido',
    'profesional': 'profesional y creíble',
    'educativo': 'educativo y claro',
    'inspirador': 'inspirador y motivador',
}


# Copywriting playbook appended to every prompt so the output sounds engaging
# and attractive, not generic (v3.87). These are concrete, testable principles.
COPYWRITING_GUIDE = (
    "GUÍA DE COPYWRITING (aplícala siempre):\n"
    "- El gancho gana o pierde en 2 segundos: abre con una afirmación específica, una "
    "pregunta punzante, una cifra concreta o un mini caso real. Nada de saludos ni relleno.\n"
    "- Habla del RESULTADO del lector, no de la característica: 'arma tu catálogo de WhatsApp "
    "en una tarde', no 'aprende sobre IA'.\n"
    "- Usa especificidad: ejemplos reales (facturas, reportes, inventario), números y verbos "
    "de acción. Evita lo vago y lo genérico.\n"
    "- Conecta con la emoción y el dolor: el tiempo perdido, la frustración, el miedo a quedarse "
    "atrás, y luego el alivio o el orgullo de lograrlo.\n"
    "- Frases cortas, ritmo, lenguaje cotidiano de México. Que se sienta una persona hablando, "
    "no un folleto.\n"
    "- Incluye una pizca de prueba social o de urgencia honesta cuando encaje.\n"
    "- UN solo llamado a la acción, claro y fácil de seguir.\n"
    "- Emojis: úsalos con medida para dar ritmo (1 a 4), nunca en cada línea, y solo si suman."
)

# Per-format instructions: what the body / slides should contain.
_FORMAT_SPECS = {
    'tiktok_script': (
        "FORMATO: Guion para TikTok (vertical, 15 a 45 segundos), pensado para retención.\n"
        "- 'hook': la primera frase hablada, debe detener el dedo en 2 segundos (un resultado "
        "sorprendente, un 'deja de hacer X', o una cifra). \n"
        "- 'body': el guion en 3 a 5 escenas, una por línea, con el formato "
        "'Escena N: (lo que se dice en voz alta) [texto en pantalla sugerido]'. Cada escena "
        "avanza la historia y mantiene la curiosidad hasta el final.\n"
        "- 'cta': cierre que invita a actuar (comenta, sigue, entra a la prueba gratis).\n"
        "- 'hashtags': 3 a 5 hashtags relevantes en español.\n"
        "- 'slides': deja una lista vacía []."
    ),
    'ig_caption': (
        "FORMATO: Caption (texto) para una publicación de Instagram.\n"
        "- 'hook': la primera línea, debe frenar el scroll antes del 'ver más' (curiosidad o "
        "beneficio concreto).\n"
        "- 'body': 2 a 4 párrafos cortos con saltos de línea para que respire: plantea el dolor, "
        "muestra la transformación con un ejemplo, y refuerza por qué es para el lector.\n"
        "- 'cta': un llamado a la acción claro al final.\n"
        "- 'hashtags': 8 a 12 hashtags relevantes en español.\n"
        "- 'slides': deja una lista vacía []."
    ),
    'ig_carousel': (
        "FORMATO: Carrusel de Instagram (5 a 8 láminas) con arco narrativo.\n"
        "- 'hook': el titular de la portada (lámina 1), tiene que dar ganas de deslizar.\n"
        "- 'body': deja una cadena vacía '' (el contenido va en 'slides').\n"
        "- 'cta': el llamado a la acción de la última lámina.\n"
        "- 'hashtags': 8 a 12 hashtags relevantes en español.\n"
        "- 'slides': lista de 5 a 8 objetos, cada uno {\"headline\": titular corto y con gancho, "
        "\"body\": una línea de apoyo concreta}. Arco: portada que engancha, problema, "
        "transformación paso a paso, prueba o ejemplo, y cierre con CTA en la última lámina."
    ),
    'linkedin_post': (
        "FORMATO: Publicación de LinkedIn (orientada a negocio, tono profesional pero humano).\n"
        "- 'hook': la primera línea (se ve antes del 'ver más'): una observación contraintuitiva, "
        "un aprendizaje o una cifra de negocio.\n"
        "- 'body': historia breve + valor + marco de resultado de negocio (ahorro de tiempo, "
        "costo, ventaja competitiva), en 3 a 6 párrafos cortos y legibles.\n"
        "- 'cta': el llamado a la acción.\n"
        "- 'hashtags': 3 a 5 hashtags profesionales.\n"
        "- 'slides': deja una lista vacía []."
    ),
}


def build_marketing_prompt(*, asset_type, business_line, goal, topic,
                           content_pillar='', tone='energetico',
                           extra_instructions='', brand_system_prompt):
    """Assemble the full prompt: brand system prompt + structured per-format ask."""
    line_label = LINE_LABELS.get(business_line, LINE_LABELS['general'])
    goal_label = GOAL_LABELS.get(goal, GOAL_LABELS['awareness'])
    tone_label = TONE_LABELS.get(tone, TONE_LABELS['energetico'])
    pillar_label = PILLAR_LABELS.get(content_pillar, '')
    format_spec = _FORMAT_SPECS.get(asset_type, _FORMAT_SPECS['ig_caption'])

    pillar_line = f"- Pilar de contenido: {pillar_label}.\n" if pillar_label else ''
    extra_line = (
        f"- Instrucciones adicionales del usuario: {extra_instructions.strip()}\n"
        if extra_instructions and extra_instructions.strip() else ''
    )

    return f"""{brand_system_prompt}

TAREA: Crea UNA pieza de contenido de marketing lista para publicar.

CONTEXTO:
- Producto / línea: {line_label}.
- Objetivo de la pieza: {goal_label}.
- Tema o ángulo del usuario: {topic.strip()}.
{pillar_line}- Tono: {tone_label}.
{extra_line}
{format_spec}

{COPYWRITING_GUIDE}

DEVUELVE SOLO un objeto JSON con EXACTAMENTE estos campos:
```json
{{
  "title": "etiqueta interna corta para identificar esta pieza",
  "hook": "...",
  "body": "...",
  "cta": "...",
  "hashtags": ["#ejemplo", "#otro"],
  "slides": []
}}
```

REGLAS:
1. Responde SOLO con el JSON, sin texto antes ni después.
2. Español de México, informal (tú). NADA de em dashes (la raya larga); usa dos puntos, comas o el punto medio.
3. El contenido debe poder copiarse y publicarse tal cual, sin edición.
4. Respeta el formato indicado arriba para 'body' y 'slides'.
5. 'hashtags' siempre es una lista de cadenas que empiezan con #.
6. Aplica la guía de copywriting: engancha en 2 segundos, vende el resultado, sé específico y humano.
"""


# --- Live-events kit prompt ---

EVENT_FORMAT_LABELS = {
    'presencial': 'presencial (en persona)',
    'online': 'en línea (Zoom o Google Meet)',
    'hibrido': 'híbrido (presencial y en línea a la vez)',
}

EVENT_AUDIENCE_LABELS = {
    'emprendedores': 'emprendedores',
    'fundadores': 'fundadores de startups',
    'duenos_negocio': 'dueños de pequeños y medianos negocios',
    'estudiantes': 'estudiantes',
    'profesionales': 'profesionales de oficina',
    'mixto': 'un público mixto (emprendedores, dueños de negocio, estudiantes)',
}

EVENT_GOAL_LABELS = {
    'awareness': 'dar a conocer YoCode y generar interés',
    'signups': 'que los asistentes inicien la prueba gratis de 7 días',
    'sales': 'vender el curso de $1,999 MXN durante o justo después del evento',
    'b2b': 'generar prospectos B2B (licencia o construcción de MVP)',
}


def build_event_prompt(*, event_format, audience, business_line, goal, location,
                       target_size, event_date, topic, extra_instructions='',
                       brand_system_prompt):
    """Build the prompt that asks Gemini for a complete live-event kit (JSON)."""
    fmt = EVENT_FORMAT_LABELS.get(event_format, EVENT_FORMAT_LABELS['presencial'])
    aud = EVENT_AUDIENCE_LABELS.get(audience, EVENT_AUDIENCE_LABELS['mixto'])
    goal_label = EVENT_GOAL_LABELS.get(goal, EVENT_GOAL_LABELS['signups'])
    line_label = LINE_LABELS.get(business_line, LINE_LABELS['general'])
    extra_line = (
        f"- Instrucciones adicionales: {extra_instructions.strip()}\n"
        if extra_instructions and extra_instructions.strip() else ''
    )

    return f"""{brand_system_prompt}

TAREA: Diseña un KIT COMPLETO para un evento de capacitación en vivo de YoCode,
pequeño e íntimo (5 a 10 personas), donde se muestra cómo cualquier persona con
computadora e internet puede crear cosas increíbles con IA. El kit debe incluir el
plan del evento Y todo el contenido para invitar gente por redes sociales.

CONTEXTO DEL EVENTO:
- Formato: {fmt}.
- Público objetivo: {aud}.
- Línea de negocio a impulsar: {line_label}.
- Objetivo principal: {goal_label}.
- Lugar o plataforma: {location or '(por definir)'}.
- Tamaño objetivo: {target_size or '5-10'} personas.
- Fecha / horario: {event_date or '(por definir)'}.
- Tema o ángulo: {topic.strip()}.
{extra_line}
DEVUELVE SOLO un objeto JSON con EXACTAMENTE estos campos:
```json
{{
  "title": "nombre atractivo del evento",
  "summary": "1 a 2 párrafos que describen el concepto del evento",
  "value_proposition": "por qué vale la pena asistir, en 1 a 2 frases potentes",
  "agenda": [{{"time": "0:00", "activity": "Bienvenida"}}],
  "demos": ["demo 1 concreta hecha con IA", "demo 2"],
  "audience_sources": ["dónde encontrar e invitar a este público (lugares, grupos, comunidades)"],
  "invitations": {{
    "linkedin_connection": "nota corta de conexión en LinkedIn (máx 300 caracteres)",
    "linkedin_post": "publicación de LinkedIn que invita al evento",
    "instagram_dm": "mensaje directo de Instagram, cercano y breve",
    "whatsapp": "mensaje de WhatsApp para invitar",
    "email_subject": "asunto del correo de invitación",
    "email_body": "cuerpo del correo de invitación"
  }},
  "campaign_timeline": [{{"when": "10 días antes", "action": "qué publicar o enviar"}}],
  "follow_up": "mensaje de seguimiento post-evento para convertir asistentes en clientes",
  "logistics_checklist": ["punto de logística 1", "punto 2"]
}}
```

REGLAS:
1. Responde SOLO con el JSON, sin texto antes ni después.
2. Español de México, informal (tú). NADA de em dashes (la raya larga); usa dos puntos, comas o el punto medio.
3. Todo el contenido debe poder copiarse y usarse tal cual.
4. 'agenda' debe tener 4 a 7 pasos con horarios relativos coherentes para un evento de 60 a 90 minutos.
5. 'demos' debe listar 2 a 4 ejemplos concretos y realistas que se construyen con IA en minutos (ej: una página web simple, un automatizador de Excel, un catálogo para WhatsApp).
6. 'audience_sources' debe tener 4 a 6 lugares o canales concretos para encontrar a este público.
7. 'campaign_timeline' debe ir de unos 10 a 14 días antes hasta el día del evento.
8. Los mensajes de invitación deben ser específicos para el público y el objetivo indicados.
"""

