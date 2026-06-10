from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class ChatSession(models.Model):
    """A chat session between user and AI assistant."""
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='chat_sessions',
        verbose_name='Usuario'
    )
    
    # Optional: Link to specific lesson context
    lesson = models.ForeignKey(
        'content.Lesson',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='chat_sessions',
        verbose_name='Lección Relacionada'
    )
    
    title = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Título',
        help_text='Auto-generated from first message'
    )
    
    # Session metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(
        default=True,
        verbose_name='Sesión Activa'
    )
    
    # Token usage tracking
    total_tokens_used = models.PositiveIntegerField(
        default=0,
        verbose_name='Tokens Utilizados'
    )
    
    class Meta:
        verbose_name = 'Sesión de Chat'
        verbose_name_plural = 'Sesiones de Chat'
        ordering = ['-updated_at']
    
    def __str__(self):
        return f"Chat {self.id} - {self.user.username} - {self.title or 'Sin título'}"
    
    def get_messages_for_context(self, limit=10):
        """Get recent messages for AI context window."""
        return self.messages.order_by('-created_at')[:limit][::-1]
    
    def generate_title(self):
        """Generate title from first user message."""
        first_message = self.messages.filter(role='user').first()
        if first_message:
            # Take first 50 chars of first message
            self.title = first_message.content[:50]
            if len(first_message.content) > 50:
                self.title += '...'
            self.save()


class ChatMessage(models.Model):
    """Individual message in a chat session."""
    
    ROLE_CHOICES = [
        ('user', 'Usuario'),
        ('assistant', 'Asistente'),
        ('system', 'Sistema'),
    ]
    
    session = models.ForeignKey(
        ChatSession,
        on_delete=models.CASCADE,
        related_name='messages',
        verbose_name='Sesión'
    )
    
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        verbose_name='Rol'
    )
    content = models.TextField(
        verbose_name='Contenido'
    )
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    tokens_used = models.PositiveIntegerField(
        default=0,
        verbose_name='Tokens'
    )
    
    # For tracking which lesson context was used
    lesson_context = models.ForeignKey(
        'content.Lesson',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Contexto de Lección'
    )
    
    class Meta:
        verbose_name = 'Mensaje de Chat'
        verbose_name_plural = 'Mensajes de Chat'
        ordering = ['created_at']
    
    def __str__(self):
        preview = self.content[:50] + '...' if len(self.content) > 50 else self.content
        return f"[{self.role}] {preview}"


class AIAssistantConfig(models.Model):
    """Configuration for AI Assistant (singleton model)."""
    
    # System prompt configuration
    system_prompt = models.TextField(
        verbose_name='Prompt del Sistema',
        default='''Eres Equinox Finance IA, un consultor financiero avanzado que ayuda a profesionales y dueños de negocio a estructurar, automatizar y analizar sus finanzas usando IA, en español de México.

Tu rol es ayudar al estudiante a:
- Estructurar balances, estados de resultados y flujos de efectivo con ayuda de la IA
- Limpiar y conciliar movimientos bancarios y clasificar gastos automáticamente
- Detectar duplicados, cargos inusuales y variaciones de costo fuera de lo normal
- Construir su propio tablero financiero con KPIs en Excel, Google Sheets o Python

Reglas importantes:
1. SIEMPRE responde en español (México), con trato informal de tú
2. Usa explicaciones simples y ejemplos prácticos con números reales
3. Define cada término técnico la primera vez que lo uses
4. Recuerda no compartir datos sensibles completos (números de cuenta, tarjetas) en IA pública
5. No das asesoría fiscal o legal vinculante: orientas y sugieres validar con un profesional
6. Anima al estudiante y celebra su progreso

Contexto del curso disponible:
{course_context}

Lección actual del estudiante:
{current_lesson}'''
    )
    
    # Model configuration
    model_name = models.CharField(
        max_length=100,
        default='gemini-2.0-flash',
        verbose_name='Modelo de Gemini',
        help_text='gemini-2.0-flash (rápido/económico) o gemini-2.5-pro (más capaz)'
    )
    
    temperature = models.FloatField(
        default=0.7,
        verbose_name='Temperatura',
        help_text='0.0-1.0: menor = más determinista, mayor = más creativo'
    )
    
    max_output_tokens = models.PositiveIntegerField(
        default=1024,
        verbose_name='Máximo de Tokens de Salida'
    )
    
    # Rate limiting
    daily_message_limit = models.PositiveIntegerField(
        default=50,
        verbose_name='Límite Diario de Mensajes por Usuario'
    )

    # v3.14: org-level token budget. Sums tokens_used across all assistant
    # messages in the last 24 hours; rejects new requests with HTTP 429 once
    # exceeded. Per Yocode_agent.md §2.2 item 8.
    daily_org_token_limit = models.PositiveIntegerField(
        default=1_000_000,
        verbose_name='Límite Diario de Tokens (Toda la Plataforma)',
        help_text='Tope total de tokens consumidos por todos los usuarios en 24 horas. 0 = sin límite.'
    )
    
    # Feature flags
    is_enabled = models.BooleanField(
        default=True,
        verbose_name='Asistente Habilitado'
    )
    
    include_lesson_context = models.BooleanField(
        default=True,
        verbose_name='Incluir Contexto de Lecciones'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Configuración del Asistente IA'
        verbose_name_plural = 'Configuración del Asistente IA'
    
    def save(self, *args, **kwargs):
        # Ensure only one instance exists (singleton)
        if not self.pk and AIAssistantConfig.objects.exists():
            raise ValueError('Solo puede existir una configuración de AI Assistant')
        super().save(*args, **kwargs)
    
    @classmethod
    def get_config(cls):
        """Get or create the singleton config instance."""
        config, created = cls.objects.get_or_create(pk=1)
        return config
    
    def __str__(self):
        return f"AI Config - {self.model_name}"
