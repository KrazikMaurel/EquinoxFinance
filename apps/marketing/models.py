"""
Marketing Studio models (Gemini Marketing Engine).

Two models:

- `MarketingStudioConfig` (singleton, mirrors `apps.assistant.models.AIAssistantConfig`):
  admin-editable brand system prompt + model + creative temperature + a daily
  generation cap and a token budget that is ISOLATED from the learner-facing AI
  tutor budget, so marketing generation can never starve the chat assistant.

- `MarketingAsset`: one generated, publish-ready content asset (a TikTok script,
  an Instagram caption, an IG carousel outline, or a LinkedIn post). Stores both
  the structured fields the UI renders (hook / body / cta / hashtags) and the full
  parsed JSON payload + the raw Gemini response for debugging / regeneration.

See `gemini_marketing_studio_plan.md` for the full design rationale.
"""
from django.contrib.auth.models import User
from django.db import models


# --- Choice vocabularies (kept in sync with prompts.py + content_service.py) ---

ASSET_TYPES = [
    ('tiktok_script', 'Guion para TikTok'),
    ('ig_caption', 'Caption de Instagram'),
    ('ig_carousel', 'Carrusel de Instagram'),
    ('linkedin_post', 'Publicación de LinkedIn'),
]

BUSINESS_LINES = [
    ('course', 'Curso ($1,999 MXN)'),
    ('franchise', 'Licencia (B2B)'),
    ('mvp', 'Prototipo / MVP (B2B)'),
    ('general', 'General / Marca'),
]

GOALS = [
    ('awareness', 'Dar a conocer la marca'),
    ('trial_signup', 'Activar la prueba gratis'),
    ('purchase', 'Vender el curso'),
    ('b2b_lead', 'Atraer prospectos B2B'),
]

CONTENT_PILLARS = [
    ('build_in_public', 'Lo construí en X minutos'),
    ('transformation', 'Antes vs. después'),
    ('prompt_drop', 'El prompt que uso'),
    ('student_win', 'Historia de un alumno'),
    ('myth_busting', 'Rompiendo mitos'),
    ('founder_pov', 'Detrás de cámaras (fundador)'),
]

TONES = [
    ('energetico', 'Energético'),
    ('profesional', 'Profesional'),
    ('educativo', 'Educativo'),
    ('inspirador', 'Inspirador'),
]

ASSET_STATUS = [
    ('draft', 'Borrador'),
    ('ready', 'Listo para publicar'),
    ('published', 'Publicado'),
    ('archived', 'Archivado'),
]


DEFAULT_BRAND_PROMPT = (
    "Eres el estratega de marketing de YoCode.mx, una plataforma en español que "
    "enseña a profesionales no técnicos a construir software y herramientas con IA, "
    "sin saber programar. Tu trabajo es crear contenido de marketing LISTO PARA "
    "PUBLICAR, no borradores.\n\n"
    "Posicionamiento (todo el contenido prueba una de estas ideas):\n"
    "1. Sin saber programar: no necesitas ser técnico.\n"
    "2. Lo usas el mismo día: resultado tangible e inmediato.\n"
    "3. En español, para tu trabajo real: facturas, reportes, Excel, WhatsApp.\n\n"
    "Reglas de voz:\n"
    "- Español de México, informal, usa tú (nunca usted).\n"
    "- Engancha en los primeros 2 segundos.\n"
    "- Nada de jerga técnica sin explicarla.\n"
    "- NO uses em dashes (la raya larga). Usa dos puntos, comas o el punto medio.\n"
    "- El contenido debe poder copiarse y publicarse tal cual."
)


class MarketingStudioConfig(models.Model):
    """Singleton configuration for the marketing engine (one row, pk=1)."""

    brand_system_prompt = models.TextField(
        default=DEFAULT_BRAND_PROMPT,
        verbose_name='Prompt de marca (sistema)',
        help_text='Reglas de voz y posicionamiento que se anteponen a cada generación.',
    )
    model_name = models.CharField(
        max_length=100,
        default='gemini-2.0-flash',
        verbose_name='Modelo de Gemini',
        help_text='gemini-2.0-flash (rápido/económico) o gemini-2.5-pro (más creativo).',
    )
    temperature = models.FloatField(
        default=0.9,
        verbose_name='Temperatura',
        help_text='Más alta = más creativo. Marketing usa ~0.9.',
    )
    max_output_tokens = models.PositiveIntegerField(
        default=2048,
        verbose_name='Máximo de tokens de salida',
    )
    daily_generation_limit = models.PositiveIntegerField(
        default=200,
        verbose_name='Límite diario de generaciones',
        help_text='Tope de piezas generadas por día (control de costo).',
    )
    daily_token_budget = models.PositiveIntegerField(
        default=500_000,
        verbose_name='Presupuesto diario de tokens',
        help_text='Aislado del presupuesto del tutor IA. Al agotarse, se bloquea la generación.',
    )
    is_enabled = models.BooleanField(
        default=True,
        verbose_name='Estudio habilitado',
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Configuración del Estudio de Marketing'
        verbose_name_plural = 'Configuración del Estudio de Marketing'

    def __str__(self):
        return f"Marketing Studio Config - {self.model_name}"

    def save(self, *args, **kwargs):
        # Singleton: only one row may exist.
        if not self.pk and MarketingStudioConfig.objects.exists():
            raise ValueError('Solo puede existir una configuración del Estudio de Marketing')
        super().save(*args, **kwargs)

    @classmethod
    def get_config(cls):
        config, _ = cls.objects.get_or_create(pk=1)
        return config


class MarketingAsset(models.Model):
    """A single generated, publish-ready marketing content asset."""

    # --- Inputs (what the super-user asked for) ---
    asset_type = models.CharField(
        max_length=32, choices=ASSET_TYPES, verbose_name='Tipo de contenido',
    )
    business_line = models.CharField(
        max_length=20, choices=BUSINESS_LINES, default='course',
        verbose_name='Línea de negocio',
    )
    goal = models.CharField(
        max_length=20, choices=GOALS, default='trial_signup', verbose_name='Objetivo',
    )
    topic = models.CharField(
        max_length=300, verbose_name='Tema / ángulo',
        help_text='La idea libre del usuario para esta pieza.',
    )
    content_pillar = models.CharField(
        max_length=32, choices=CONTENT_PILLARS, blank=True, verbose_name='Pilar de contenido',
    )
    tone = models.CharField(
        max_length=20, choices=TONES, default='energetico', verbose_name='Tono',
    )
    extra_instructions = models.TextField(
        blank=True, verbose_name='Instrucciones adicionales',
    )

    # --- Output (structured Gemini result) ---
    title = models.CharField(max_length=200, verbose_name='Título interno')
    hook = models.TextField(blank=True, verbose_name='Gancho (primeros 2 segundos)')
    body = models.TextField(blank=True, verbose_name='Cuerpo')
    cta = models.TextField(blank=True, verbose_name='Llamado a la acción')
    hashtags = models.TextField(blank=True, verbose_name='Hashtags')
    structured_payload = models.JSONField(
        default=dict, blank=True, verbose_name='Payload estructurado',
        help_text='JSON completo (incluye slides de carrusel, beats de guion, etc.).',
    )
    raw_gemini_response = models.TextField(
        blank=True, verbose_name='Respuesta cruda de Gemini',
    )

    # --- Metadata ---
    generated_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='marketing_assets', verbose_name='Generado por',
    )
    gemini_model = models.CharField(
        max_length=100, blank=True, verbose_name='Modelo usado',
        help_text="Nombre del modelo o 'fallback' si Gemini no respondió.",
    )
    tokens_used = models.PositiveIntegerField(default=0, verbose_name='Tokens usados')
    status = models.CharField(
        max_length=20, choices=ASSET_STATUS, default='ready', verbose_name='Estado',
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Activo de marketing'
        verbose_name_plural = 'Activos de marketing'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['asset_type', '-created_at']),
            models.Index(fields=['status', '-created_at']),
        ]

    def __str__(self):
        return f"{self.get_asset_type_display()} - {self.title[:40]}"

    @property
    def used_fallback(self):
        return self.gemini_model == 'fallback'

    @property
    def hashtag_list(self):
        """Hashtags as a clean list (the field stores them space-separated)."""
        return [h for h in (self.hashtags or '').split() if h]


# --- Live-events generator (Gemini-powered event kit) ---

EVENT_FORMATS = [
    ('presencial', 'Presencial (en persona)'),
    ('online', 'En línea (Zoom / Meet)'),
    ('hibrido', 'Híbrido (presencial + en línea)'),
]

EVENT_AUDIENCES = [
    ('emprendedores', 'Emprendedores'),
    ('fundadores', 'Fundadores / startups'),
    ('duenos_negocio', 'Dueños de negocio'),
    ('estudiantes', 'Estudiantes'),
    ('profesionales', 'Profesionales / oficina'),
    ('mixto', 'Público mixto'),
]

EVENT_GOALS = [
    ('awareness', 'Dar a conocer YoCode'),
    ('signups', 'Registrar gente a la prueba'),
    ('sales', 'Vender el curso en el evento'),
    ('b2b', 'Generar prospectos B2B (licencia / MVP)'),
]


class EventKit(models.Model):
    """A complete, Gemini-generated kit to plan and promote a live YoCode training event.

    One row holds the whole kit: the event plan (summary, agenda, demos, logistics)
    plus all the invitation content (LinkedIn connection note + post, Instagram DM,
    WhatsApp, email) and the campaign timeline + follow-up message. Same generation
    architecture as `MarketingAsset` (structured JSON + deterministic fallback).
    """

    # --- Inputs ---
    event_format = models.CharField(
        max_length=20, choices=EVENT_FORMATS, default='presencial', verbose_name='Formato',
    )
    audience = models.CharField(
        max_length=20, choices=EVENT_AUDIENCES, default='emprendedores', verbose_name='Público',
    )
    business_line = models.CharField(
        max_length=20, choices=BUSINESS_LINES, default='course', verbose_name='Línea de negocio',
    )
    goal = models.CharField(
        max_length=20, choices=EVENT_GOALS, default='signups', verbose_name='Objetivo',
    )
    location = models.CharField(
        max_length=200, blank=True, verbose_name='Lugar o plataforma',
        help_text='Ej: café en CDMX, Zoom, coworking en Guadalajara.',
    )
    target_size = models.CharField(
        max_length=60, blank=True, default='5-10', verbose_name='Tamaño objetivo',
    )
    event_date = models.CharField(
        max_length=120, blank=True, verbose_name='Fecha / horario',
        help_text='Texto libre. Ej: sábado 14 de junio, 11:00 am.',
    )
    topic = models.CharField(max_length=300, verbose_name='Tema o ángulo del evento')
    extra_instructions = models.TextField(blank=True, verbose_name='Instrucciones adicionales')

    # --- Output (structured) ---
    title = models.CharField(max_length=200, verbose_name='Título del evento')
    summary = models.TextField(blank=True, verbose_name='Resumen del concepto')
    value_proposition = models.TextField(blank=True, verbose_name='Propuesta de valor')
    agenda = models.JSONField(default=list, blank=True, verbose_name='Agenda')
    demos = models.JSONField(default=list, blank=True, verbose_name='Demos a presentar')
    audience_sources = models.JSONField(default=list, blank=True, verbose_name='Dónde encontrar invitados')
    invitations = models.JSONField(default=dict, blank=True, verbose_name='Mensajes de invitación')
    campaign_timeline = models.JSONField(default=list, blank=True, verbose_name='Cronograma de campaña')
    follow_up = models.TextField(blank=True, verbose_name='Mensaje de seguimiento')
    logistics_checklist = models.JSONField(default=list, blank=True, verbose_name='Checklist de logística')
    structured_payload = models.JSONField(default=dict, blank=True, verbose_name='Payload completo')
    raw_gemini_response = models.TextField(blank=True, verbose_name='Respuesta cruda de Gemini')

    # --- Metadata ---
    generated_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='event_kits', verbose_name='Generado por',
    )
    gemini_model = models.CharField(max_length=100, blank=True, verbose_name='Modelo usado')
    tokens_used = models.PositiveIntegerField(default=0, verbose_name='Tokens usados')
    status = models.CharField(max_length=20, choices=ASSET_STATUS, default='ready', verbose_name='Estado')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Kit de evento'
        verbose_name_plural = 'Kits de evento'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['status', '-created_at']),
        ]

    def __str__(self):
        return f"Evento - {self.title[:40]}"

    @property
    def used_fallback(self):
        return self.gemini_model == 'fallback'


# --- Sales material: PDF one-pager + social image ---

SALES_FOCUS = [
    ('overview', 'YoCode en general'),
    ('course', 'Curso ($1,999 MXN)'),
    ('franchise', 'Licencia (B2B)'),
    ('mvp', 'Prototipo / MVP (B2B)'),
    ('event', 'Evento o taller en vivo'),
]


class SalesSheet(models.Model):
    """A Gemini-drafted one-page sales PDF (a selling tool with YoCode's key
    details). The structured copy is stored here; the PDF is rendered on demand
    by `apps.marketing.sales_pdf.render_sales_sheet_pdf` (per pdf_desing.md)."""

    focus = models.CharField(max_length=20, choices=SALES_FOCUS, default='overview', verbose_name='Enfoque')
    audience = models.CharField(max_length=200, blank=True, verbose_name='Para quién')
    topic = models.CharField(max_length=300, blank=True, verbose_name='Ángulo o notas')

    headline = models.CharField(max_length=200, verbose_name='Titular')
    subheadline = models.CharField(max_length=300, blank=True, verbose_name='Subtítulo')
    intro = models.TextField(blank=True, verbose_name='Introducción')
    value_props = models.JSONField(default=list, blank=True, verbose_name='Propuestas de valor')
    key_points = models.JSONField(default=list, blank=True, verbose_name='Puntos clave')
    who_for = models.JSONField(default=list, blank=True, verbose_name='Para quién es')
    stats = models.JSONField(default=list, blank=True, verbose_name='Cifras')
    testimonials = models.JSONField(default=list, blank=True, verbose_name='Testimonios',
                                    help_text='Snapshot de testimonios reales aprobados al generar.')
    guarantee = models.CharField(max_length=300, blank=True, verbose_name='Garantía')
    cta = models.TextField(blank=True, verbose_name='Llamado a la acción')
    contact_line = models.CharField(max_length=200, blank=True, verbose_name='Contacto')

    structured_payload = models.JSONField(default=dict, blank=True)
    raw_gemini_response = models.TextField(blank=True)

    generated_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='sales_sheets', verbose_name='Generado por',
    )
    gemini_model = models.CharField(max_length=100, blank=True, verbose_name='Modelo usado')
    tokens_used = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=20, choices=ASSET_STATUS, default='ready')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Hoja de ventas (PDF)'
        verbose_name_plural = 'Hojas de ventas (PDF)'
        ordering = ['-created_at']
        indexes = [models.Index(fields=['-created_at'])]

    def __str__(self):
        return f"PDF ventas - {self.headline[:40]}"

    @property
    def used_fallback(self):
        return self.gemini_model == 'fallback'


IMAGE_PURPOSES = [
    ('sales', 'Venta (resalta el valor)'),
    ('cta', 'Llamado a la acción (gana atención)'),
    ('event', 'Invitación a evento'),
]

IMAGE_PLATFORMS = [
    ('ig_post', 'Instagram / feed (cuadrado)'),
    ('ig_story', 'Instagram / story (vertical)'),
    ('linkedin', 'LinkedIn (horizontal)'),
    ('whatsapp', 'WhatsApp / estado (cuadrado)'),
]

IMAGE_THEMES = [
    ('brand', 'Azul YoCode'),
    ('ocean', 'Océano (cian a azul)'),
    ('violet', 'Violeta'),
    ('pink', 'Rosa / eventos'),
    ('accent', 'Atardecer (naranja a rosa)'),
    ('gold', 'Dorado'),
    ('emerald', 'Verde / negocios'),
    ('teal', 'Turquesa'),
    ('graphite', 'Grafito'),
    ('dark', 'Oscuro elegante'),
]

IMAGE_STYLES = [
    ('orbs', 'Orbes suaves'),
    ('spotlight', 'Reflector (brillo)'),
    ('dots', 'Puntos'),
    ('diagonal', 'Diagonal'),
]

# Pixel dimensions per platform (w, h).
IMAGE_PLATFORM_DIMS = {
    'ig_post': (1080, 1080),
    'ig_story': (1080, 1920),
    'linkedin': (1200, 627),
    'whatsapp': (1080, 1080),
}


class MarketingImage(models.Model):
    """A downloadable social-media sales image. Generated with Gemini image
    ("Nano Banana") when available, else composed deterministically on-brand
    with Pillow. Either way a PNG is saved to `image` and the punchy copy
    (headline / subtext / CTA) is drafted by Gemini text with a fallback."""

    purpose = models.CharField(max_length=20, choices=IMAGE_PURPOSES, default='cta', verbose_name='Propósito')
    platform = models.CharField(max_length=20, choices=IMAGE_PLATFORMS, default='ig_post', verbose_name='Plataforma')
    theme = models.CharField(max_length=20, choices=IMAGE_THEMES, default='brand', verbose_name='Tema de color')
    style = models.CharField(max_length=20, choices=IMAGE_STYLES, default='orbs', verbose_name='Estilo visual')
    topic = models.CharField(max_length=300, verbose_name='Tema o mensaje')
    extra_instructions = models.TextField(blank=True, verbose_name='Instrucciones adicionales')

    headline = models.CharField(max_length=200, blank=True, verbose_name='Titular')
    subtext = models.CharField(max_length=300, blank=True, verbose_name='Texto de apoyo')
    cta = models.CharField(max_length=120, blank=True, verbose_name='Llamado a la acción')

    image = models.ImageField(upload_to='marketing/images/', blank=True, null=True, verbose_name='Imagen')
    width = models.PositiveIntegerField(default=1080)
    height = models.PositiveIntegerField(default=1080)
    generation_source = models.CharField(
        max_length=20, blank=True, verbose_name='Origen',
        help_text="'html' (motor de marca HTML/CSS), 'nano_banana' (IA) o "
                  "'composed' (plantilla Pillow).",
    )

    structured_payload = models.JSONField(default=dict, blank=True)
    generated_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='marketing_images', verbose_name='Generado por',
    )
    gemini_model = models.CharField(max_length=100, blank=True)
    tokens_used = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=20, choices=ASSET_STATUS, default='ready')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Imagen de marketing'
        verbose_name_plural = 'Imágenes de marketing'
        ordering = ['-created_at']
        indexes = [models.Index(fields=['-created_at'])]

    def __str__(self):
        return f"Imagen - {self.headline[:40] or self.topic[:40]}"

    @property
    def used_ai_image(self):
        return self.generation_source == 'nano_banana'

    @property
    def used_html_template(self):
        return self.generation_source == 'html'
