import os

from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils.text import slugify
from django.urls import reverse


# =============================================================================
# FILE UPLOAD VALIDATORS
# =============================================================================

# Allowed file extensions for lesson resources
ALLOWED_RESOURCE_EXTENSIONS = {
    '.pdf', '.doc', '.docx', '.xls', '.xlsx', '.csv',
    '.py', '.js', '.html', '.css', '.json', '.txt', '.md',
    '.zip', '.png', '.jpg', '.jpeg', '.gif', '.svg',
}

# Maximum file size: 20 MB
MAX_RESOURCE_FILE_SIZE = 20 * 1024 * 1024


def validate_resource_file_extension(value):
    """Validate that uploaded file has an allowed extension."""
    ext = os.path.splitext(value.name)[1].lower()
    if ext not in ALLOWED_RESOURCE_EXTENSIONS:
        raise ValidationError(
            f'Tipo de archivo no permitido: {ext}. '
            f'Extensiones permitidas: {", ".join(sorted(ALLOWED_RESOURCE_EXTENSIONS))}'
        )


def validate_resource_file_size(value):
    """Validate that uploaded file does not exceed maximum size."""
    if value.size > MAX_RESOURCE_FILE_SIZE:
        max_mb = MAX_RESOURCE_FILE_SIZE // (1024 * 1024)
        file_mb = round(value.size / (1024 * 1024), 1)
        raise ValidationError(
            f'El archivo es demasiado grande ({file_mb} MB). '
            f'El tamaño máximo permitido es {max_mb} MB.'
        )


class Lesson(models.Model):
    """Course lesson model."""
    
    LESSON_STATUS = [
        ('draft', 'Borrador'),
        ('published', 'Publicado'),
        ('archived', 'Archivado'),
    ]
    
    LESSON_TYPE = [
        ('foundation', 'Fundamentos'),  # Lessons 1-5: Blue color
        ('practical', 'Práctico'),       # Lessons 6-10: Orange/accent color
    ]
    
    # Basic info
    number = models.PositiveIntegerField(
        unique=True,
        verbose_name='Número de Lección'
    )
    title = models.CharField(
        max_length=200,
        verbose_name='Título'
    )
    subtitle = models.CharField(
        max_length=300,
        verbose_name='Subtítulo'
    )
    slug = models.SlugField(
        max_length=200,
        unique=True,
        blank=True
    )
    
    # Content
    description = models.TextField(
        verbose_name='Descripción',
        help_text='Descripción completa de la lección'
    )
    content = models.TextField(
        verbose_name='Contenido',
        help_text='Contenido HTML de la lección (usar CKEditor)'
    )
    video_url = models.URLField(
        blank=True,
        null=True,
        verbose_name='URL del Video',
        help_text='URL de YouTube o Vimeo embebido'
    )
    
    # AI Assistant context - key concepts for this lesson
    ai_context = models.TextField(
        blank=True,
        verbose_name='Contexto para IA',
        help_text='Conceptos clave y resumen para el asistente de IA'
    )
    
    # Classification
    lesson_type = models.CharField(
        max_length=20,
        choices=LESSON_TYPE,
        default='foundation',
        verbose_name='Tipo de Lección'
    )
    status = models.CharField(
        max_length=20,
        choices=LESSON_STATUS,
        default='draft',
        verbose_name='Estado'
    )
    
    # Metadata
    estimated_duration = models.PositiveIntegerField(
        default=30,
        verbose_name='Duración Estimada (minutos)'
    )
    order = models.PositiveIntegerField(
        default=0,
        verbose_name='Orden'
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Fecha de Publicación'
    )
    
    class Meta:
        verbose_name = 'Lección'
        verbose_name_plural = 'Lecciones'
        ordering = ['number', 'order']
    
    def __str__(self):
        return f"Lección {self.number}: {self.title}"
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(f"leccion-{self.number}-{self.title}")
        # v3.16: when `order` is unset (default 0), fall back to `number`. This
        # keeps test fixtures and code that creates lessons without an explicit
        # `order` working unchanged, while letting `seed_lessons` override
        # `order` to insert lessons into a custom navigation flow (e.g. Lesson
        # 21 sits between 11 and 12 in the next/previous nav).
        if not self.order:
            self.order = self.number
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('content:lesson_detail', kwargs={'slug': self.slug})

    @property
    def is_published(self):
        return self.status == 'published'

    def get_next_lesson(self):
        """Get the next lesson in sequence (per `order`, not `number`).

        v3.16: Switched from `number` to `order` so admins can insert a lesson
        between two existing ones without renumbering. `Lesson.save()` defaults
        `order = number` when unset, so the historical 1-N flow is preserved.
        """
        return Lesson.objects.filter(
            order__gt=self.order,
            status='published'
        ).order_by('order').first()

    def get_previous_lesson(self):
        """Get the previous lesson in sequence (per `order`, not `number`)."""
        return Lesson.objects.filter(
            order__lt=self.order,
            status='published'
        ).order_by('-order').first()
    
    def get_ai_context_summary(self):
        """Get summary for AI assistant context."""
        if self.ai_context:
            return self.ai_context
        # Fallback to description if no specific AI context
        return f"Lección {self.number}: {self.title}. {self.description[:500]}"


class LessonResource(models.Model):
    """Downloadable resources for lessons."""
    
    RESOURCE_TYPE = [
        ('pdf', 'PDF'),
        ('code', 'Código'),
        ('template', 'Plantilla'),
        ('dataset', 'Dataset'),
        ('other', 'Otro'),
    ]
    
    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name='resources',
        verbose_name='Lección'
    )
    title = models.CharField(
        max_length=200,
        verbose_name='Título'
    )
    description = models.TextField(
        blank=True,
        verbose_name='Descripción'
    )
    resource_type = models.CharField(
        max_length=20,
        choices=RESOURCE_TYPE,
        default='other',
        verbose_name='Tipo de Recurso'
    )
    file = models.FileField(
        upload_to='lessons/resources/',
        verbose_name='Archivo',
        validators=[validate_resource_file_extension, validate_resource_file_size],
        help_text='Máximo 20 MB. Tipos permitidos: PDF, Office, código, imágenes, ZIP.'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Recurso de Lección'
        verbose_name_plural = 'Recursos de Lecciones'
    
    def __str__(self):
        return f"{self.title} - {self.lesson.title}"


class LessonProgress(models.Model):
    """Track user progress through lessons."""
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='lesson_progress',
        verbose_name='Usuario'
    )
    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name='progress_records',
        verbose_name='Lección'
    )
    
    # Progress tracking
    started_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Iniciado'
    )
    completed_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Completado'
    )
    is_completed = models.BooleanField(
        default=False,
        verbose_name='Completada'
    )
    
    # Engagement tracking
    time_spent_seconds = models.PositiveIntegerField(
        default=0,
        verbose_name='Tiempo Dedicado (segundos)'
    )
    last_accessed = models.DateTimeField(
        auto_now=True,
        verbose_name='Último Acceso'
    )
    
    class Meta:
        verbose_name = 'Progreso de Lección'
        verbose_name_plural = 'Progresos de Lecciones'
        unique_together = ['user', 'lesson']
    
    def __str__(self):
        status = '✓' if self.is_completed else '○'
        return f"{status} {self.user.username} - {self.lesson.title}"
    
    def mark_complete(self):
        """Mark lesson as completed."""
        from django.utils import timezone
        self.is_completed = True
        self.completed_at = timezone.now()
        self.save()


class Certificate(models.Model):
    """Course completion certificate."""

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='certificates',
        verbose_name='Usuario'
    )
    certificate_id = models.CharField(
        max_length=50,
        unique=True,
        verbose_name='ID de Certificado'
    )
    full_name = models.CharField(
        max_length=200,
        verbose_name='Nombre Completo'
    )
    issued_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Fecha de Emision'
    )
    lessons_completed = models.PositiveIntegerField(
        default=0,
        verbose_name='Lecciones Completadas'
    )
    pdf_file = models.FileField(
        upload_to='certificates/',
        blank=True,
        null=True,
        verbose_name='Archivo PDF'
    )

    class Meta:
        verbose_name = 'Certificado'
        verbose_name_plural = 'Certificados'
        ordering = ['-issued_at']

    def __str__(self):
        return f"Certificado {self.certificate_id} - {self.full_name}"

    def save(self, *args, **kwargs):
        if not self.certificate_id:
            import uuid
            self.certificate_id = f"YC-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)
