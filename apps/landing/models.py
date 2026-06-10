"""
Landing app models.

`FranchiseInquiry` (v3.24): captures B2B leads from the franchise contact form
at /franquicia/contacto/. Each row also triggers an email to ADMIN_EMAIL so
the team can respond within 48 hours and book the discovery call.
"""
from django.db import models


class FranchiseInquiry(models.Model):
    """A prospect's interest in licensing the YoCode platform.

    Captured from the public contact form linked from every CTA on
    /franquicia/. The admin gets one email per submission and a row stays in
    the DB for follow-up tracking.
    """

    # Plan they expressed interest in (matches the 3 tiers on the franchise page)
    PLAN_CHOICES = [
        ('lanzamiento', 'Lanzamiento'),
        ('crecimiento', 'Crecimiento'),
        ('medida', 'Plan a la Medida'),
        ('no_seguro', 'No estoy seguro'),
    ]

    # Type of organization (helps us pre-research before the call)
    ORG_TYPE_CHOICES = [
        ('universidad', 'Universidad / escuela'),
        ('empresa', 'Empresa'),
        ('asociacion', 'Asociación profesional'),
        ('capacitador', 'Capacitador / creador de contenido'),
        ('ong_gobierno', 'ONG / gobierno'),
        ('otro', 'Otro'),
    ]

    # When they want to start (sets urgency for our follow-up)
    TIMELINE_CHOICES = [
        ('asap', 'Lo antes posible'),
        ('1_3_meses', 'En 1 a 3 meses'),
        ('3_6_meses', 'En 3 a 6 meses'),
        ('explorando', 'Solo explorando'),
    ]

    # Required contact fields
    full_name = models.CharField(
        max_length=150,
        verbose_name='Nombre completo',
    )
    email = models.EmailField(
        verbose_name='Correo electrónico',
    )

    # Optional context fields (every one helps but none gates the submission)
    organization = models.CharField(
        max_length=200, blank=True,
        verbose_name='Empresa / organización',
    )
    phone = models.CharField(
        max_length=30, blank=True,
        verbose_name='Teléfono / WhatsApp',
    )
    plan_interest = models.CharField(
        max_length=20, choices=PLAN_CHOICES, default='no_seguro',
        verbose_name='Plan de interés',
    )
    organization_type = models.CharField(
        max_length=20, choices=ORG_TYPE_CHOICES, blank=True,
        verbose_name='Tipo de organización',
    )
    timeline = models.CharField(
        max_length=20, choices=TIMELINE_CHOICES, blank=True,
        verbose_name='Cuándo quieren empezar',
    )
    message = models.TextField(
        blank=True,
        verbose_name='Cuéntanos sobre tu proyecto',
        help_text='Tema del curso, número aproximado de alumnos, requerimientos especiales, etc.',
    )

    # Operational metadata
    ip_address = models.GenericIPAddressField(
        null=True, blank=True,
        verbose_name='IP de origen',
    )
    referrer = models.URLField(
        max_length=500, blank=True,
        verbose_name='Página de origen',
    )
    admin_notified = models.BooleanField(
        default=False,
        verbose_name='Admin notificado por correo',
    )
    handled = models.BooleanField(
        default=False,
        verbose_name='Atendido',
        help_text='Marca cuando ya hayas contactado al lead.',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Solicitud de licencia'
        verbose_name_plural = 'Solicitudes de licencia'

    def __str__(self):
        return f'{self.full_name} ({self.email}) — {self.get_plan_interest_display()}'


class FranchiseProposal(models.Model):
    """v3.26: AI-generated business proposal for a FranchiseInquiry.

    The admin clicks "Generar propuesta con IA" on the inquiry detail page;
    we send the inquiry's data to Gemini, get back a structured proposal,
    and persist the result here so it's not regenerated on every download.
    """

    inquiry = models.ForeignKey(
        'FranchiseInquiry',
        on_delete=models.CASCADE,
        related_name='proposals',
        verbose_name='Solicitud',
    )

    # Structured proposal content (Gemini fills these in)
    title = models.CharField(
        max_length=200,
        verbose_name='Título de la propuesta',
        help_text='Ej: "Propuesta YoCode para Universidad Ejemplo"',
    )
    executive_summary = models.TextField(
        verbose_name='Resumen ejecutivo',
        help_text='1-2 párrafos que resumen el proyecto y el valor para el cliente.',
    )
    recommended_plan = models.CharField(
        max_length=20,
        choices=FranchiseInquiry.PLAN_CHOICES,
        verbose_name='Plan recomendado',
    )
    scope_items = models.JSONField(
        default=list,
        verbose_name='Alcance del proyecto',
        help_text='Lista de strings: lo que entregamos al cliente.',
    )
    timeline_weeks = models.PositiveIntegerField(
        default=6,
        verbose_name='Cronograma estimado (semanas)',
    )
    timeline_milestones = models.JSONField(
        default=list,
        verbose_name='Hitos del cronograma',
        help_text='Lista de dicts: [{"week": "1-2", "title": "Diseño"}, ...]',
    )
    investment_setup = models.CharField(
        max_length=50,
        verbose_name='Inversión inicial',
        help_text='Ej: "$1,499 USD" o "Cotización a la medida".',
    )
    investment_monthly = models.CharField(
        max_length=50,
        verbose_name='Inversión mensual',
        help_text='Ej: "$349 USD/mes" o "A negociar".',
    )
    investment_notes = models.TextField(
        blank=True,
        verbose_name='Notas sobre la inversión',
    )
    next_steps = models.JSONField(
        default=list,
        verbose_name='Siguientes pasos',
        help_text='Lista de strings: lo que el cliente debe hacer ahora.',
    )

    # Operational metadata
    generated_by = models.ForeignKey(
        'auth.User', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='generated_proposals',
        verbose_name='Generada por',
    )
    gemini_model = models.CharField(
        max_length=100, blank=True,
        verbose_name='Modelo Gemini usado',
    )
    raw_gemini_response = models.TextField(
        blank=True,
        verbose_name='Respuesta cruda de Gemini',
        help_text='JSON original devuelto por Gemini, para auditoría.',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Propuesta de licencia'
        verbose_name_plural = 'Propuestas de licencia'

    def __str__(self):
        return f'Propuesta para {self.inquiry.full_name} ({self.created_at:%Y-%m-%d})'

    @property
    def filename_slug(self):
        """Filename-safe slug: 'maria-lopez-universidad-ejemplo'."""
        from django.utils.text import slugify
        parts = [self.inquiry.full_name]
        if self.inquiry.organization:
            parts.append(self.inquiry.organization)
        return slugify(' '.join(parts))[:80] or f'propuesta-{self.id}'


class ContactMessage(models.Model):
    """v3.53: a generic contact / feedback / support message from any visitor.

    Captured from the public form at /contacto/ (open to everyone, not just
    paid users) so the platform has a low-friction direct channel for bugs,
    suggestions, and questions. The admin gets one email per submission and
    the row stays in the DB for follow-up tracking. Separate from
    `FranchiseInquiry` (which is B2B leads) and `MVPInquiry` (which is
    startup-stage MVP development leads) because the conversion paths and
    response SLAs are different.
    """

    SUBJECT_CHOICES = [
        ('bug', 'Reporte de error / bug'),
        ('billing', 'Pregunta sobre mi pago o suscripción'),
        ('content', 'Sugerencia sobre el contenido del curso'),
        ('feature', 'Idea / petición de funcionalidad'),
        ('partnership', 'Alianza, prensa o colaboración'),
        ('other', 'Otro'),
    ]

    full_name = models.CharField(
        max_length=150,
        verbose_name='Nombre completo',
    )
    email = models.EmailField(
        verbose_name='Correo electrónico',
    )
    subject = models.CharField(
        max_length=20, choices=SUBJECT_CHOICES, default='other',
        verbose_name='Tema',
    )
    message = models.TextField(
        verbose_name='Tu mensaje',
        help_text='Cuéntanos en detalle qué pasó o qué necesitas.',
    )

    # v3.74: optional 1-5 star rating + admin-controlled testimonial publishing.
    # The user picks a rating when submitting the form (optional). The admin
    # reviews the message and, if it's positive + on-brand, flips
    # `is_testimonial=True` so it shows up on the homepage carousel. The
    # admin can also override the visible name + role + excerpt so private
    # bug reports never accidentally become public testimonials.
    RATING_CHOICES = [
        (5, '5 estrellas · Excelente'),
        (4, '4 estrellas · Muy bueno'),
        (3, '3 estrellas · Bueno'),
        (2, '2 estrellas · Regular'),
        (1, '1 estrella · Malo'),
    ]
    rating = models.PositiveSmallIntegerField(
        null=True, blank=True,
        choices=RATING_CHOICES,
        verbose_name='Calificación (1-5)',
        help_text='Estrellas que el usuario nos dio. Opcional al enviar el formulario.',
    )
    is_testimonial = models.BooleanField(
        default=False,
        verbose_name='Publicar como testimonio',
        help_text='Sólo superusers: si está marcado, el mensaje aparece en el carrusel de testimonios del home.',
    )
    testimonial_excerpt = models.TextField(
        blank=True,
        verbose_name='Texto público del testimonio',
        help_text='Texto que se muestra en el home (puedes acortar / pulir el mensaje original). Si está vacío, se usa el mensaje original.',
    )
    testimonial_role = models.CharField(
        max_length=150, blank=True,
        verbose_name='Rol / ubicación pública',
        help_text='Ej: "Contador Senior, Guadalajara". Se muestra debajo del nombre en el testimonio.',
    )
    testimonial_approved_at = models.DateTimeField(
        null=True, blank=True,
        verbose_name='Fecha de aprobación pública',
    )

    # Operational metadata
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    referrer = models.URLField(max_length=500, blank=True)
    admin_notified = models.BooleanField(default=False)
    handled = models.BooleanField(
        default=False,
        verbose_name='Atendido',
        help_text='Marca cuando hayas respondido al usuario.',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Mensaje de contacto'
        verbose_name_plural = 'Mensajes de contacto'

    def __str__(self):
        return f'{self.full_name} ({self.email}) · {self.get_subject_display()}'

    @property
    def public_text(self) -> str:
        """Text used on the homepage testimonials carousel: prefer the
        admin-curated excerpt, fall back to the full message."""
        return self.testimonial_excerpt.strip() if self.testimonial_excerpt else self.message


class MVPInquiry(models.Model):
    """v3.53: a startup founder's interest in the YoCode MVP-build service.

    Captured from the public form at `/mvp/contacto/`. Each row triggers an
    admin email; later, an admin can generate an AI-powered proposal PDF
    (mirroring the franchise proposal flow) and send it to the prospect.
    Separate from `FranchiseInquiry` because the customer profile and the
    deliverable are different (B2B platform licensing vs. one-off MVP build).
    """

    STAGE_CHOICES = [
        ('idea', 'Solo tengo la idea'),
        ('validating', 'Estoy validando el problema'),
        ('first_users', 'Tengo primeros usuarios manuales'),
        ('mvp_iterating', 'Tengo un Prototipo y quiero iterarlo'),
    ]

    BUDGET_CHOICES = [
        ('lt_5k', 'Menos de $5,000 USD'),
        ('5k_10k', '$5,000 a $10,000 USD'),
        ('10k_25k', '$10,000 a $25,000 USD'),
        ('25k_plus', 'Más de $25,000 USD'),
        ('open', 'Aún no defino el presupuesto'),
    ]

    TIMELINE_CHOICES = [
        ('asap', 'Lo antes posible (4 a 6 semanas)'),
        ('1_3_meses', 'En 1 a 3 meses'),
        ('3_6_meses', 'En 3 a 6 meses'),
        ('explorando', 'Solo explorando'),
    ]

    # Required contact fields
    full_name = models.CharField(max_length=150, verbose_name='Nombre completo')
    email = models.EmailField(verbose_name='Correo electrónico')

    # Optional context fields
    company = models.CharField(
        max_length=200, blank=True,
        verbose_name='Empresa / proyecto',
    )
    phone = models.CharField(
        max_length=30, blank=True,
        verbose_name='Teléfono / WhatsApp',
    )
    stage = models.CharField(
        max_length=20, choices=STAGE_CHOICES, default='idea',
        verbose_name='Etapa actual del proyecto',
    )
    budget = models.CharField(
        max_length=20, choices=BUDGET_CHOICES, default='open',
        verbose_name='Presupuesto estimado',
    )
    timeline = models.CharField(
        max_length=20, choices=TIMELINE_CHOICES, blank=True,
        verbose_name='Cuándo quieres lanzar',
    )
    idea_summary = models.TextField(
        verbose_name='Cuéntanos tu idea',
        help_text='En 3-5 líneas: qué quieres construir, para quién y por qué.',
    )

    # Operational metadata
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    referrer = models.URLField(max_length=500, blank=True)
    admin_notified = models.BooleanField(default=False)
    handled = models.BooleanField(
        default=False,
        verbose_name='Atendido',
        help_text='Marca cuando hayas contactado al prospecto.',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Solicitud de Prototipo'
        verbose_name_plural = 'Solicitudes de Prototipo'

    def __str__(self):
        return f'{self.full_name} ({self.email}) · {self.get_stage_display()}'


class MVPProposal(models.Model):
    """v3.54: AI-generated MVP-build proposal for an `MVPInquiry`.

    Mirrors `FranchiseProposal` but for one-off MVP delivery (vs. franchise
    licensing). The admin clicks "Generar propuesta con IA" on the MVP
    inquiry detail page; we send the inquiry data to Gemini, get back a
    structured proposal, and persist the result here so it's not regenerated
    on every download. The PDF + email flow mirrors the franchise variant.
    """

    # Pricing tiers exposed on /mvp/ (must stay in sync with that page).
    PLAN_CHOICES = [
        ('validacion', 'Validación'),
        ('crecimiento', 'Crecimiento'),
        ('a_medida', 'A medida'),
    ]

    inquiry = models.ForeignKey(
        'MVPInquiry',
        on_delete=models.CASCADE,
        related_name='proposals',
        verbose_name='Solicitud de Prototipo',
    )

    # Structured proposal content (Gemini fills these in)
    title = models.CharField(
        max_length=200,
        verbose_name='Título de la propuesta',
        help_text='Ej: "Propuesta de Prototipo YoCode para Acme Tortillería"',
    )
    executive_summary = models.TextField(
        verbose_name='Resumen ejecutivo',
        help_text='1-2 párrafos que resumen el Prototipo y el valor para el founder.',
    )
    recommended_plan = models.CharField(
        max_length=20,
        choices=PLAN_CHOICES,
        verbose_name='Plan recomendado',
    )
    scope_items = models.JSONField(
        default=list,
        verbose_name='Alcance del Prototipo',
        help_text='Lista de strings: lo que entregamos en producción.',
    )
    timeline_weeks = models.PositiveIntegerField(
        default=4,
        verbose_name='Cronograma estimado (semanas)',
    )
    timeline_milestones = models.JSONField(
        default=list,
        verbose_name='Hitos del cronograma',
        help_text='Lista de dicts: [{"week": "1", "title": "Diseño y arquitectura"}, ...]',
    )
    investment_total = models.CharField(
        max_length=50,
        verbose_name='Inversión total',
        help_text='Ej: "$2,500 USD" o "Cotización a la medida".',
    )
    investment_breakdown = models.CharField(
        max_length=80, blank=True,
        verbose_name='Desglose / forma de pago',
        help_text='Ej: "50% al firmar · 50% al entregar".',
    )
    investment_notes = models.TextField(
        blank=True,
        verbose_name='Notas sobre la inversión',
    )
    next_steps = models.JSONField(
        default=list,
        verbose_name='Siguientes pasos',
        help_text='Lista de strings: lo que el founder debe hacer ahora.',
    )

    # Operational metadata
    generated_by = models.ForeignKey(
        'auth.User', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='generated_mvp_proposals',
        verbose_name='Generada por',
    )
    gemini_model = models.CharField(
        max_length=100, blank=True,
        verbose_name='Modelo Gemini usado',
    )
    raw_gemini_response = models.TextField(
        blank=True,
        verbose_name='Respuesta cruda de Gemini',
        help_text='JSON original devuelto por Gemini, para auditoría.',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Propuesta de Prototipo'
        verbose_name_plural = 'Propuestas de Prototipo'

    def __str__(self):
        return f'Propuesta de Prototipo para {self.inquiry.full_name} ({self.created_at:%Y-%m-%d})'

    @property
    def filename_slug(self):
        """Filename-safe slug: 'maria-lopez-acme-tortilleria'."""
        from django.utils.text import slugify
        parts = [self.inquiry.full_name]
        if self.inquiry.company:
            parts.append(self.inquiry.company)
        return slugify(' '.join(parts))[:80] or f'mvp-propuesta-{self.id}'
