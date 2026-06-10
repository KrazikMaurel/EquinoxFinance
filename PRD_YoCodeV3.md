# Program Requirements Document (PRD) — Essentials (V3)
# YoCode - Plataforma de Aprendizaje de Automatización con IA

**Project Name:** YoCode.mx
**Version:** 3.87
**Last Updated:** May 31, 2026
**Status:** Production Ready - All Tests Passing
**Language:** Spanish (Mexico) - Frontend Only
**Production Host:** PythonAnywhere Pro

> **About this document.** `PRD_YoCodeV3.md` is the streamlined, changelog-free PRD.
> It carries only the project's living essentials: architecture, data models, the AI
> system, auth, settings, deployment, and operational reference. The full per-release
> changelog (versions through v3.78) remains in `PRD_YoCode.md` for historical lookup.
> Keep this file the source of truth for *what the platform is*; keep `PRD_YoCode.md`
> for *how it got here*.

---

## 1. Executive Summary

YoCode.mx es una plataforma de aprendizaje en español diseñada para enseñar a profesionales no técnicos a construir herramientas digitales y soluciones propias usando agentes de inteligencia artificial. La plataforma ofrece 14 lecciones estructuradas + 1 lección bonus que llevan al usuario desde principiante total hasta crear páginas web, herramientas y soluciones corporativas reales, todo con un modelo de pago único de $1,999 MXN con acceso de por vida.

---

### 1.1 Technology Stack

| Component | Technology |
|-----------|------------|
| Backend | Python 3.11+, Django 6.x |
| Frontend | HTML5, CSS3, Tailwind CSS 3.x, JavaScript |
| Database | PostgreSQL 14+ (PythonAnywhere) / SQLite (dev) |
| DB Adapter | psycopg2-binary 2.9+ |
| Payment Processing | Stripe (checkout sessions) |
| AI Assistant | Google Gemini 1.5 Flash |
| Social Authentication | django-allauth (Google, GitHub OAuth) |
| Email | Django Email Backend + SMTP |
| Environment | python-dotenv |
| Production Host | PythonAnywhere Pro |
| Static Files | whitenoise |

### 1.2 Core Dependencies

```txt
# requirements.txt
Django>=6.0,<7.0
psycopg2-binary>=2.9.10
python-dotenv>=1.0.0
stripe>=8.0.0
whitenoise>=6.6.0
django-ckeditor>=6.5.0
Pillow>=10.0.0
reportlab>=4.0.0  # PDF certificate generation

# AI Assistant
google-generativeai>=0.5.0

# Social Authentication
django-allauth>=65.0.0
PyJWT>=2.8.0

# PythonAnywhere doesn't need gunicorn (uses its own WSGI)
# gunicorn>=21.0.0  # Only for other hosting
```

### 1.3 Business Model

- **Price:** $1,999 MXN one-time payment
- **Access:** Lifetime access to all content + AI Assistant
- **Refund Policy:** 7-day money-back guarantee (PROFECO compliant)
- **Legal Compliance:** LFPDPPP (privacy), PROFECO (consumer rights)
- **Target Audience:** Spanish-speaking professionals who want to automate work without programming experience
- **B2B lines:** the white-label licensing program (user-facing name **"Programa de Licencia"**, formerly "Franquicia" — renamed platform-wide in v3.83 for clarity) and the MVP-build service. **Note:** code identifiers, URL route names, and the `/franquicia/` paths keep the English "franchise"/Spanish slug for stability; only user-facing copy says "Licencia".

---

## 2. Project File Structure

### 2.1 Complete File Tree

```
yocode/
├── .env                          # Environment variables (NOT in git)
├── .env.example                  # Environment template (in git)
├── .gitignore
├── manage.py
├── requirements.txt
├── README.md
├── PRD_YoCode_v2.md              # This document (technical specs)
├── Runapp_Readme.md              # Setup and usage guide
├── nextsteps.md                  # Launch checklist and deployment steps
├── bugs.md                       # Bug tracking and feature status
├── design_rules.md               # Comprehensive design system & brand guidelines (audit reference)
│
├── yocode/                       # Main Django project folder
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py               # Unified settings with env detection
│   ├── urls.py                   # Root URL configuration
│   └── wsgi.py
│
├── apps/                         # All Django apps
│   ├── __init__.py
│   │
│   ├── accounts/                 # Authentication & User Management
│   │   ├── __init__.py
│   │   ├── adapters.py           # Custom allauth adapters for social login
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── forms.py
│   │   ├── models.py             # User, UserProfile, PaymentStatus
│   │   ├── urls.py
│   │   ├── views.py
│   │   ├── tests.py
│   │   ├── signals.py            # Auto-create UserProfile
│   │   └── templates/
│   │       └── accounts/
│   │           ├── login.html
│   │           ├── register.html
│   │           ├── logout.html
│   │           ├── password_reset.html
│   │           ├── password_reset_done.html
│   │           ├── password_reset_confirm.html
│   │           ├── password_reset_complete.html
│   │           └── email/
│   │               ├── password_reset_email.html
│   │               ├── password_reset_email.txt
│   │               └── password_reset_subject.txt
│   │
│   ├── core/                     # Core/shared functionality
│   │   ├── __init__.py
│   │   ├── apps.py
│   │   ├── mixins.py             # LoginRequiredMixin, AdminRequiredMixin, PaidUserMixin
│   │   ├── utils.py              # Shared utilities
│   │   ├── context_processors.py # Global template context
│   │   └── management/
│   │       └── commands/
│   │           ├── __init__.py
│   │           ├── check_database.py
│   │           ├── setup_initial_data.py
│   │           ├── seed_lessons.py
│   │           └── general_test.py
│   │
│   ├── landing/                  # Public landing page
│   │   ├── __init__.py
│   │   ├── apps.py
│   │   ├── urls.py
│   │   ├── views.py
│   │   └── templates/
│   │       └── landing/
│   │           └── index.html    # Main landing page (provided HTML)
│   │
│   ├── content/                  # Course content & lessons
│   │   ├── __init__.py
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── forms.py
│   │   ├── models.py             # Lesson, LessonProgress, LessonResource, Certificate
│   │   ├── urls.py
│   │   ├── views.py
│   │   ├── tests.py
│   │   └── templates/
│   │       └── content/
│   │           ├── dashboard.html
│   │           ├── lesson_detail.html
│   │           ├── lesson_list.html
│   │           ├── progress_summary.html
│   │           ├── certificate_request.html   # Certificate generation - NEW
│   │           └── certificate_verify.html    # Public verification - NEW
│   │
│   ├── payments/                 # Stripe payment processing
│   │   ├── __init__.py
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── models.py             # Payment, PaymentLog
│   │   ├── urls.py
│   │   ├── views.py
│   │   ├── stripe_service.py     # Stripe integration logic
│   │   ├── tests.py
│   │   └── templates/
│   │       └── payments/
│   │           ├── checkout.html
│   │           ├── success.html
│   │           ├── cancelled.html
│   │           └── payment_required.html
│   │
│   ├── administration/           # Admin panel for content management
│   │   ├── __init__.py
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── forms.py
│   │   ├── models.py
│   │   ├── urls.py
│   │   ├── views.py
│   │   ├── tests.py
│   │   └── templates/
│   │       └── administration/
│   │           ├── dashboard.html
│   │           ├── lesson_create.html
│   │           ├── lesson_edit.html
│   │           ├── lesson_list.html
│   │           ├── user_list.html
│   │           ├── user_detail.html
│   │           └── analytics.html
│   │
│   ├── notifications/            # Email notification system
│   │   ├── __init__.py
│   │   ├── apps.py
│   │   ├── models.py             # EmailNotification, NotificationLog
│   │   ├── email_service.py      # Email sending logic
│   │   ├── tests.py
│   │   └── templates/
│   │       └── notifications/
│   │           └── emails/
│   │               ├── base_email.html
│   │               ├── welcome.html
│   │               ├── payment_confirmation.html
│   │               ├── new_content.html
│   │               └── password_reset.html
│   │
│   └── assistant/                # AI Assistant (Gemini) - NEW
│       ├── __init__.py
│       ├── admin.py
│       ├── apps.py
│       ├── models.py             # ChatSession, ChatMessage
│       ├── urls.py
│       ├── views.py
│       ├── gemini_service.py     # Gemini API integration
│       ├── context_builder.py    # Build context from course content
│       ├── tests.py
│       └── templates/
│           └── assistant/
│               ├── chat.html           # Main chat interface
│               ├── chat_widget.html    # Embeddable chat widget
│               └── chat_history.html   # View past conversations
│
│   ├── marketing/                # Gemini Marketing Engine (admin-only studio)
│   │   ├── __init__.py
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── models.py             # MarketingAsset, EventKit, MarketingStudioConfig (singleton)
│   │   ├── prompts.py            # Brand system prompt + per-format + event templates
│   │   ├── content_service.py    # generate_marketing_asset() + budget helpers
│   │   ├── event_service.py      # generate_event_kit() + Gemini + fallback
│   │   ├── event_pdf.py          # render_event_brochure_pdf() (attendee invitation)
│   │   ├── sales_service.py      # generate_sales_sheet() (sales-PDF copy)
│   │   ├── sales_pdf.py          # render_sales_sheet_pdf() (reuses lesson_pdf blocks)
│   │   ├── image_service.py      # generate_marketing_image() (Nano Banana + Pillow)
│   │   ├── urls.py               # namespace 'marketing'
│   │   ├── views.py              # Studio + Asset + Event + Sales + Image views
│   │   ├── tests.py
│   │   └── templates/marketing/
│   │       ├── _studio_nav.html        # Shared 6-tab sub-nav
│   │       ├── studio.html             # Social-content form (mobile-first)
│   │       ├── asset_detail.html       # Result + copy-per-block + regenerate
│   │       ├── asset_list.html         # Asset library (per-card delete)
│   │       ├── event_studio.html       # Live-event kit form
│   │       ├── event_kit_detail.html   # Event kit + copy-per-block
│   │       ├── event_kit_list.html     # Event library (per-card delete)
│   │       ├── sales_studio.html       # Sales-PDF form + recent
│   │       ├── sales_sheet_detail.html # Sales sheet + Descargar PDF
│   │       ├── image_studio.html       # Image form + recent grid
│   │       └── image_detail.html       # Image preview + download
│   │
│   └── quiz/                     # Quiz functionality - NEW in v2.2
│       ├── __init__.py
│       ├── admin.py
│       ├── apps.py
│       ├── models.py             # Quiz, Question, Answer, QuizAttempt, UserAnswer
│       ├── urls.py
│       ├── views.py
│       ├── tests.py
│       └── templates/
│           └── quiz/
│               ├── quiz_take.html      # Quiz taking interface
│               ├── quiz_results.html   # Results display
│               └── quiz_history.html   # Attempt history
│
├── templates/                    # Global templates
│   ├── base.html                 # Master template with Tailwind
│   ├── home.html                 # Redirect or alias
│   ├── 404.html
│   └── 500.html
│
├── static/                       # Static files (dev)
│   ├── css/
│   │   └── custom.css            # Tailwind customizations
│   ├── js/
│   │   ├── custom.js             # Global JavaScript
│   │   └── chat.js               # Chat widget JavaScript
│   └── img/
│       ├── logo.png
│       └── favicon.ico
│
├── staticfiles/                  # Collected static (production)
│
├── media/                        # User uploads
│   └── lessons/                  # Lesson resources/files
│
├── logs/                         # Application logs
│   ├── debug.log
│   ├── info.log
│   ├── error.log
│   └── security.log
│
└── backups/                      # Database backups
    └── [backup_files]
```

---

## 3. Data Models

### 3.1 User & Profile Models

**File: `apps/accounts/models.py`**

```python
from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone


class UserProfile(models.Model):
    """Extended user profile with payment and course access information."""
    
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )
    is_admin = models.BooleanField(
        default=False,
        verbose_name='Administrador'
    )
    has_paid = models.BooleanField(
        default=False,
        verbose_name='Ha Pagado'
    )
    payment_date = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Fecha de Pago'
    )
    stripe_customer_id = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name='ID Cliente Stripe'
    )
    
    # Notification preferences
    email_notifications = models.BooleanField(
        default=True,
        verbose_name='Notificaciones por Email'
    )
    
    # Tracking
    last_lesson_viewed = models.ForeignKey(
        'content.Lesson',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='last_viewed_by',
        verbose_name='Última Lección Vista'
    )
    
    # AI Assistant usage tracking
    ai_messages_today = models.PositiveIntegerField(
        default=0,
        verbose_name='Mensajes IA Hoy'
    )
    ai_messages_reset_date = models.DateField(
        null=True,
        blank=True,
        verbose_name='Fecha Reset Mensajes IA'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Perfil de Usuario'
        verbose_name_plural = 'Perfiles de Usuarios'
    
    def __str__(self):
        return f"{self.user.username} - {'Admin' if self.is_admin else 'Estudiante'}"
    
    def grant_access(self):
        """Grant course access after successful payment."""
        self.has_paid = True
        self.payment_date = timezone.now()
        self.save()
    
    @property
    def can_access_content(self):
        """Check if user can access paid content."""
        return self.has_paid or self.is_admin
    
    def can_use_ai_assistant(self):
        """Check if user can use AI assistant (daily limit: 50 messages)."""
        from datetime import date
        today = date.today()
        
        # Reset counter if new day
        if self.ai_messages_reset_date != today:
            self.ai_messages_today = 0
            self.ai_messages_reset_date = today
            self.save()
        
        # Admins have unlimited access
        if self.is_admin:
            return True
        
        # Check daily limit (50 messages per day)
        return self.ai_messages_today < 50
    
    def increment_ai_usage(self):
        """Increment AI message counter."""
        from datetime import date
        today = date.today()
        
        if self.ai_messages_reset_date != today:
            self.ai_messages_today = 1
            self.ai_messages_reset_date = today
        else:
            self.ai_messages_today += 1
        
        self.save()


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """Auto-create UserProfile when User is created."""
    if created:
        UserProfile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """Auto-save UserProfile when User is saved."""
    if hasattr(instance, 'profile'):
        instance.profile.save()
```

### 3.2 Content Models

**File: `apps/content/models.py`**

```python
from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify
from django.urls import reverse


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
        super().save(*args, **kwargs)
    
    def get_absolute_url(self):
        return reverse('content:lesson_detail', kwargs={'slug': self.slug})
    
    @property
    def is_published(self):
        return self.status == 'published'
    
    def get_next_lesson(self):
        """Get the next lesson in sequence."""
        return Lesson.objects.filter(
            number__gt=self.number,
            status='published'
        ).order_by('number').first()
    
    def get_previous_lesson(self):
        """Get the previous lesson in sequence."""
        return Lesson.objects.filter(
            number__lt=self.number,
            status='published'
        ).order_by('-number').first()
    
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
        verbose_name='Archivo'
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
```

### 3.3 AI Assistant Models (NEW)

**File: `apps/assistant/models.py`**

```python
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
        default='''Eres YoCode AI, un asistente de aprendizaje especializado en automatización con Python e IA.

Tu rol es ayudar a estudiantes hispanohablantes que están aprendiendo a:
- Usar asistentes de IA (ChatGPT, Claude, Gemini) para generar código funcional
- Instalar y configurar Python y VS Code
- Automatizar tareas con Python (Excel, reportes, dashboards)
- Entender y modificar código generado por asistentes de IA

Reglas importantes:
1. SIEMPRE responde en español (México)
2. Usa explicaciones simples y ejemplos prácticos
3. Si el estudiante pregunta algo fuera del tema del curso, redirígelo amablemente
4. Proporciona código de ejemplo cuando sea útil
5. Anima al estudiante y celebra su progreso
6. Si no sabes algo, admítelo honestamente

Contexto del curso disponible:
{course_context}

Lección actual del estudiante:
{current_lesson}'''
    )
    
    # Model configuration
    model_name = models.CharField(
        max_length=100,
        default='gemini-1.5-flash',
        verbose_name='Modelo de Gemini',
        help_text='gemini-1.5-flash (rápido/económico) o gemini-1.5-pro (más capaz)'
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
```

### 3.4 Payment Models

**File: `apps/payments/models.py`**

```python
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Payment(models.Model):
    """Payment record for course purchases."""
    
    PAYMENT_STATUS = [
        ('pending', 'Pendiente'),
        ('completed', 'Completado'),
        ('failed', 'Fallido'),
        ('refunded', 'Reembolsado'),
    ]
    
    PAYMENT_METHOD = [
        ('stripe', 'Stripe'),
        ('manual', 'Manual'),
    ]
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='payments',
        verbose_name='Usuario'
    )
    
    # Stripe information
    stripe_payment_intent_id = models.CharField(
        max_length=255,
        unique=True,
        null=True,
        blank=True,
        verbose_name='ID de Payment Intent'
    )
    stripe_checkout_session_id = models.CharField(
        max_length=255,
        unique=True,
        null=True,
        blank=True,
        verbose_name='ID de Checkout Session'
    )
    
    # Payment details
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Monto'
    )
    currency = models.CharField(
        max_length=3,
        default='USD',
        verbose_name='Moneda'
    )
    status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS,
        default='pending',
        verbose_name='Estado'
    )
    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHOD,
        default='stripe',
        verbose_name='Método de Pago'
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Fecha de Completado'
    )
    
    # Metadata
    receipt_email = models.EmailField(
        blank=True,
        verbose_name='Email del Recibo'
    )
    
    class Meta:
        verbose_name = 'Pago'
        verbose_name_plural = 'Pagos'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Pago #{self.id} - {self.user.username} - ${self.amount} {self.currency}"
    
    def complete_payment(self):
        """Mark payment as completed and grant user access."""
        self.status = 'completed'
        self.completed_at = timezone.now()
        self.save()
        
        # Grant access to user
        self.user.profile.grant_access()


class PaymentLog(models.Model):
    """Log of payment-related events for debugging."""
    
    payment = models.ForeignKey(
        Payment,
        on_delete=models.CASCADE,
        related_name='logs',
        null=True,
        blank=True,
        verbose_name='Pago'
    )
    event_type = models.CharField(
        max_length=100,
        verbose_name='Tipo de Evento'
    )
    event_data = models.JSONField(
        default=dict,
        verbose_name='Datos del Evento'
    )
    stripe_event_id = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name='ID de Evento Stripe'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Log de Pago'
        verbose_name_plural = 'Logs de Pagos'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.event_type} - {self.created_at}"
```

### 3.5 Notification Models

**File: `apps/notifications/models.py`**

```python
from django.db import models
from django.contrib.auth.models import User


class EmailNotification(models.Model):
    """Record of sent email notifications."""
    
    NOTIFICATION_TYPE = [
        ('welcome', 'Bienvenida'),
        ('payment_confirmation', 'Confirmación de Pago'),
        ('new_content', 'Nuevo Contenido'),
        ('password_reset', 'Recuperación de Contraseña'),
        ('admin_alert', 'Alerta de Administrador'),
    ]
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='email_notifications',
        null=True,
        blank=True,
        verbose_name='Usuario'
    )
    notification_type = models.CharField(
        max_length=50,
        choices=NOTIFICATION_TYPE,
        verbose_name='Tipo de Notificación'
    )
    recipient_email = models.EmailField(
        verbose_name='Email del Destinatario'
    )
    subject = models.CharField(
        max_length=255,
        verbose_name='Asunto'
    )
    content = models.TextField(
        verbose_name='Contenido'
    )
    
    # Status
    sent = models.BooleanField(
        default=False,
        verbose_name='Enviado'
    )
    sent_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Fecha de Envío'
    )
    error_message = models.TextField(
        blank=True,
        verbose_name='Mensaje de Error'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Notificación por Email'
        verbose_name_plural = 'Notificaciones por Email'
        ordering = ['-created_at']
    
    def __str__(self):
        status = '✓' if self.sent else '✗'
        return f"{status} {self.notification_type} - {self.recipient_email}"
```

---

## 4. AI Assistant System (Gemini Integration)

### 4.1 Gemini Service

**File: `apps/assistant/gemini_service.py`**

```python
"""
Google Gemini AI Integration Service

This module handles all interactions with the Google Gemini API.
It provides a simple interface for the chat functionality.

SETUP REQUIREMENTS:
1. Get API key from: https://makersuite.google.com/app/apikey
2. Add to .env: GEMINI_API_KEY=your_api_key_here
3. Install: pip install google-generativeai
"""

import google.generativeai as genai
from django.conf import settings
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)


class GeminiService:
    """Service class for Google Gemini AI interactions."""
    
    def __init__(self):
        """Initialize Gemini with API key."""
        self.api_key = settings.GEMINI_API_KEY
        
        if not self.api_key:
            raise ValueError(
                "GEMINI_API_KEY not configured. "
                "Get your API key from https://makersuite.google.com/app/apikey"
            )
        
        # Configure the API
        genai.configure(api_key=self.api_key)
        
        # Get config from database
        from .models import AIAssistantConfig
        self.config = AIAssistantConfig.get_config()
        
        # Initialize the model
        self.model = genai.GenerativeModel(
            model_name=self.config.model_name,
            generation_config={
                'temperature': self.config.temperature,
                'max_output_tokens': self.config.max_output_tokens,
                'top_p': 0.95,
                'top_k': 40,
            },
            safety_settings=[
                {
                    "category": "HARM_CATEGORY_HARASSMENT",
                    "threshold": "BLOCK_MEDIUM_AND_ABOVE"
                },
                {
                    "category": "HARM_CATEGORY_HATE_SPEECH",
                    "threshold": "BLOCK_MEDIUM_AND_ABOVE"
                },
                {
                    "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
                    "threshold": "BLOCK_MEDIUM_AND_ABOVE"
                },
                {
                    "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
                    "threshold": "BLOCK_MEDIUM_AND_ABOVE"
                },
            ]
        )
    
    def build_system_prompt(
        self, 
        course_context: str = "", 
        current_lesson: str = ""
    ) -> str:
        """Build the system prompt with context."""
        prompt = self.config.system_prompt
        prompt = prompt.replace('{course_context}', course_context or 'No disponible')
        prompt = prompt.replace('{current_lesson}', current_lesson or 'No especificada')
        return prompt
    
    def format_chat_history(
        self, 
        messages: List[Dict[str, str]]
    ) -> List[Dict[str, str]]:
        """
        Format chat history for Gemini API.
        
        Args:
            messages: List of {'role': 'user'|'assistant', 'content': str}
        
        Returns:
            Formatted messages for Gemini
        """
        formatted = []
        for msg in messages:
            role = 'user' if msg['role'] == 'user' else 'model'
            formatted.append({
                'role': role,
                'parts': [msg['content']]
            })
        return formatted
    
    def chat(
        self,
        user_message: str,
        chat_history: Optional[List[Dict[str, str]]] = None,
        course_context: str = "",
        current_lesson: str = ""
    ) -> Dict:
        """
        Send a message and get a response.
        
        Args:
            user_message: The user's message
            chat_history: Previous messages in the conversation
            course_context: Summary of course content for context
            current_lesson: Current lesson the user is viewing
        
        Returns:
            Dict with 'response', 'tokens_used', 'success'
        """
        try:
            # Build system prompt
            system_prompt = self.build_system_prompt(course_context, current_lesson)
            
            # Start chat with history
            history = []
            
            # Add system context as first exchange
            history.append({
                'role': 'user',
                'parts': [f"[CONTEXTO DEL SISTEMA]\n{system_prompt}\n\n[FIN DEL CONTEXTO]"]
            })
            history.append({
                'role': 'model',
                'parts': ["Entendido. Soy YoCode AI, tu asistente de aprendizaje. ¿En qué puedo ayudarte hoy?"]
            })
            
            # Add chat history
            if chat_history:
                history.extend(self.format_chat_history(chat_history))
            
            # Create chat instance
            chat = self.model.start_chat(history=history)
            
            # Send message and get response
            response = chat.send_message(user_message)
            
            # Extract response text
            response_text = response.text
            
            # Estimate tokens (Gemini doesn't always return exact counts)
            # Rough estimate: 1 token ≈ 4 characters
            tokens_estimate = (len(user_message) + len(response_text)) // 4
            
            logger.info(f"Gemini response generated. Estimated tokens: {tokens_estimate}")
            
            return {
                'response': response_text,
                'tokens_used': tokens_estimate,
                'success': True
            }
            
        except Exception as e:
            logger.error(f"Gemini API error: {str(e)}")
            return {
                'response': self._get_error_message(e),
                'tokens_used': 0,
                'success': False
            }
    
    def _get_error_message(self, error: Exception) -> str:
        """Get user-friendly error message in Spanish."""
        error_str = str(error).lower()
        
        if 'quota' in error_str or 'rate' in error_str:
            return (
                "Lo siento, el servicio está experimentando alta demanda. "
                "Por favor intenta de nuevo en unos minutos."
            )
        elif 'api_key' in error_str or 'authentication' in error_str:
            return (
                "Error de configuración del asistente. "
                "Por favor contacta al soporte técnico."
            )
        elif 'safety' in error_str or 'blocked' in error_str:
            return (
                "No puedo responder a esa pregunta. "
                "¿Puedo ayudarte con algo relacionado al curso?"
            )
        else:
            return (
                "Ocurrió un error al procesar tu mensaje. "
                "Por favor intenta de nuevo."
            )


# Singleton instance
_gemini_service = None

def get_gemini_service() -> GeminiService:
    """Get or create Gemini service singleton."""
    global _gemini_service
    if _gemini_service is None:
        _gemini_service = GeminiService()
    return _gemini_service
```

### 4.2 Context Builder

**File: `apps/assistant/context_builder.py`**

```python
"""
Context Builder for AI Assistant

Builds relevant context from course content to include in AI prompts.
"""

from apps.content.models import Lesson, LessonProgress
from django.contrib.auth.models import User
from typing import Optional


class ContextBuilder:
    """Builds context for AI assistant from course content."""
    
    def __init__(self, user: User):
        self.user = user
    
    def get_course_summary(self) -> str:
        """Get a summary of all course content for context."""
        lessons = Lesson.objects.filter(status='published').order_by('number')
        
        summary_parts = [
            "RESUMEN DEL CURSO YOCODE:",
            "YoCode enseña a automatizar trabajo usando IA y Python.",
            "",
            "LECCIONES DISPONIBLES:"
        ]
        
        for lesson in lessons:
            summary_parts.append(
                f"- Lección {lesson.number}: {lesson.title} - {lesson.subtitle}"
            )
            if lesson.ai_context:
                summary_parts.append(f"  Conceptos: {lesson.ai_context[:200]}")
        
        return "\n".join(summary_parts)
    
    def get_user_progress_context(self) -> str:
        """Get user's progress context."""
        progress = LessonProgress.objects.filter(
            user=self.user,
            is_completed=True
        ).select_related('lesson').order_by('lesson__number')
        
        if not progress.exists():
            return "El estudiante aún no ha completado ninguna lección."
        
        completed = [f"Lección {p.lesson.number}" for p in progress]
        return f"Lecciones completadas: {', '.join(completed)}"
    
    def get_current_lesson_context(self, lesson: Optional[Lesson] = None) -> str:
        """Get context for current lesson."""
        if lesson is None:
            # Try to get from user profile
            if hasattr(self.user, 'profile') and self.user.profile.last_lesson_viewed:
                lesson = self.user.profile.last_lesson_viewed
        
        if lesson is None:
            return "No hay lección actual seleccionada."
        
        context_parts = [
            f"LECCIÓN ACTUAL: {lesson.number} - {lesson.title}",
            f"Descripción: {lesson.description}",
        ]
        
        if lesson.ai_context:
            context_parts.append(f"Conceptos clave: {lesson.ai_context}")
        
        return "\n".join(context_parts)
    
    def build_full_context(self, current_lesson: Optional[Lesson] = None) -> dict:
        """Build complete context for AI assistant."""
        return {
            'course_context': self.get_course_summary(),
            'user_progress': self.get_user_progress_context(),
            'current_lesson': self.get_current_lesson_context(current_lesson),
        }
```

### 4.3 Assistant Views

**File: `apps/assistant/views.py`**

```python
from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.http import JsonResponse
from django.contrib import messages
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
import json
import logging

from apps.core.mixins import YoCodeLoginRequiredMixin, PaidUserRequiredMixin
from apps.content.models import Lesson
from .models import ChatSession, ChatMessage, AIAssistantConfig
from .gemini_service import get_gemini_service
from .context_builder import ContextBuilder

logger = logging.getLogger(__name__)


class ChatView(YoCodeLoginRequiredMixin, PaidUserRequiredMixin, View):
    """Main chat interface view."""
    
    def get(self, request, session_id=None):
        """Display chat interface."""
        user = request.user
        
        # Check if AI assistant is enabled
        config = AIAssistantConfig.get_config()
        if not config.is_enabled:
            messages.warning(
                request, 
                'El asistente de IA no está disponible en este momento.'
            )
            return redirect('content:dashboard')
        
        # Get or create chat session
        if session_id:
            session = get_object_or_404(
                ChatSession, 
                id=session_id, 
                user=user
            )
        else:
            # Get most recent active session or create new
            session = ChatSession.objects.filter(
                user=user,
                is_active=True
            ).first()
            
            if not session:
                session = ChatSession.objects.create(user=user)
        
        # Get chat history
        chat_messages = session.messages.all().order_by('created_at')
        
        # Get user's sessions for sidebar
        user_sessions = ChatSession.objects.filter(
            user=user
        ).order_by('-updated_at')[:10]
        
        # Check daily limit
        can_send = user.profile.can_use_ai_assistant()
        remaining_messages = max(0, config.daily_message_limit - user.profile.ai_messages_today)
        
        context = {
            'session': session,
            'messages': chat_messages,
            'user_sessions': user_sessions,
            'can_send': can_send,
            'remaining_messages': remaining_messages,
            'daily_limit': config.daily_message_limit,
        }
        
        return render(request, 'assistant/chat.html', context)


class SendMessageView(YoCodeLoginRequiredMixin, PaidUserRequiredMixin, View):
    """Handle sending messages to AI assistant."""
    
    @method_decorator(csrf_protect)
    def post(self, request):
        """Process user message and get AI response."""
        user = request.user
        
        try:
            data = json.loads(request.body)
            user_message = data.get('message', '').strip()
            session_id = data.get('session_id')
            lesson_id = data.get('lesson_id')  # Optional: current lesson context
            
            if not user_message:
                return JsonResponse({
                    'success': False,
                    'error': 'El mensaje no puede estar vacío.'
                }, status=400)
            
            # Check daily limit
            if not user.profile.can_use_ai_assistant():
                return JsonResponse({
                    'success': False,
                    'error': 'Has alcanzado tu límite diario de mensajes. Intenta mañana.'
                }, status=429)
            
            # Get or create session
            if session_id:
                session = get_object_or_404(
                    ChatSession, 
                    id=session_id, 
                    user=user
                )
            else:
                session = ChatSession.objects.create(user=user)
            
            # Get lesson context if provided
            lesson = None
            if lesson_id:
                lesson = Lesson.objects.filter(id=lesson_id, status='published').first()
                session.lesson = lesson
                session.save()
            
            # Save user message
            user_msg = ChatMessage.objects.create(
                session=session,
                role='user',
                content=user_message,
                lesson_context=lesson
            )
            
            # Build context
            context_builder = ContextBuilder(user)
            context = context_builder.build_full_context(lesson)
            
            # Get chat history for context
            recent_messages = session.messages.exclude(
                id=user_msg.id
            ).order_by('-created_at')[:10]
            
            chat_history = [
                {'role': msg.role, 'content': msg.content}
                for msg in reversed(list(recent_messages))
            ]
            
            # Get AI response
            gemini = get_gemini_service()
            result = gemini.chat(
                user_message=user_message,
                chat_history=chat_history,
                course_context=f"{context['course_context']}\n\n{context['user_progress']}",
                current_lesson=context['current_lesson']
            )
            
            # Save assistant response
            assistant_msg = ChatMessage.objects.create(
                session=session,
                role='assistant',
                content=result['response'],
                tokens_used=result['tokens_used'],
                lesson_context=lesson
            )
            
            # Update session
            session.total_tokens_used += result['tokens_used']
            if not session.title:
                session.generate_title()
            session.save()
            
            # Update user's daily counter
            user.profile.increment_ai_usage()
            
            # Get remaining messages
            config = AIAssistantConfig.get_config()
            remaining = max(0, config.daily_message_limit - user.profile.ai_messages_today)
            
            return JsonResponse({
                'success': True,
                'response': result['response'],
                'session_id': session.id,
                'message_id': assistant_msg.id,
                'remaining_messages': remaining
            })
            
        except json.JSONDecodeError:
            return JsonResponse({
                'success': False,
                'error': 'Formato de solicitud inválido.'
            }, status=400)
        except Exception as e:
            logger.error(f"Chat error: {str(e)}")
            return JsonResponse({
                'success': False,
                'error': 'Error al procesar tu mensaje. Intenta de nuevo.'
            }, status=500)


class NewSessionView(YoCodeLoginRequiredMixin, PaidUserRequiredMixin, View):
    """Create a new chat session."""
    
    def post(self, request):
        """Create new session and redirect."""
        session = ChatSession.objects.create(user=request.user)
        return redirect('assistant:chat', session_id=session.id)


class ChatHistoryView(YoCodeLoginRequiredMixin, PaidUserRequiredMixin, View):
    """View all chat history."""
    
    def get(self, request):
        """Display chat history."""
        sessions = ChatSession.objects.filter(
            user=request.user
        ).order_by('-updated_at')
        
        context = {
            'sessions': sessions,
        }
        
        return render(request, 'assistant/chat_history.html', context)


class DeleteSessionView(YoCodeLoginRequiredMixin, PaidUserRequiredMixin, View):
    """Delete a chat session."""
    
    def post(self, request, session_id):
        """Delete session."""
        session = get_object_or_404(
            ChatSession, 
            id=session_id, 
            user=request.user
        )
        session.delete()
        
        messages.success(request, 'Conversación eliminada.')
        return redirect('assistant:history')
```

### 4.4 Assistant URLs

**File: `apps/assistant/urls.py`**

```python
from django.urls import path
from . import views

app_name = 'assistant'

urlpatterns = [
    # Main chat interface
    path('', views.ChatView.as_view(), name='chat'),
    path('sesion/<int:session_id>/', views.ChatView.as_view(), name='chat'),
    
    # API endpoints
    path('enviar/', views.SendMessageView.as_view(), name='send_message'),
    path('nueva-sesion/', views.NewSessionView.as_view(), name='new_session'),
    
    # History
    path('historial/', views.ChatHistoryView.as_view(), name='history'),
    path('eliminar/<int:session_id>/', views.DeleteSessionView.as_view(), name='delete_session'),
]
```

### 4.5 Chat Template

**File: `apps/assistant/templates/assistant/chat.html`**

```html
{% extends 'base.html' %}
{% load static %}

{% block title %}Asistente IA - YoCode{% endblock %}

{% block content %}
<div class="flex h-screen bg-slate-50">
    <!-- Sidebar - Chat History -->
    <aside class="hidden md:flex md:w-64 flex-col bg-slate-900 text-white">
        <div class="p-4 border-b border-slate-700">
            <a href="{% url 'assistant:new_session' %}" 
               class="flex items-center justify-center gap-2 w-full bg-brand-600 hover:bg-brand-700 text-white font-medium py-2 px-4 rounded-lg transition-colors">
                <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"/>
                </svg>
                Nueva Conversación
            </a>
        </div>
        
        <div class="flex-1 overflow-y-auto p-2">
            <p class="text-xs text-slate-500 uppercase px-2 py-2">Conversaciones Recientes</p>
            {% for sess in user_sessions %}
            <a href="{% url 'assistant:chat' session_id=sess.id %}"
               class="block px-3 py-2 rounded-lg mb-1 text-sm truncate
                      {% if sess.id == session.id %}bg-slate-700 text-white{% else %}text-slate-300 hover:bg-slate-800{% endif %}">
                {{ sess.title|default:"Nueva conversación" }}
            </a>
            {% empty %}
            <p class="text-slate-500 text-sm px-2">No hay conversaciones</p>
            {% endfor %}
        </div>
        
        <div class="p-4 border-t border-slate-700">
            <a href="{% url 'content:dashboard' %}" class="flex items-center gap-2 text-slate-400 hover:text-white text-sm">
                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18"/>
                </svg>
                Volver al Curso
            </a>
        </div>
    </aside>
    
    <!-- Main Chat Area -->
    <main class="flex-1 flex flex-col">
        <!-- Header -->
        <header class="bg-white border-b border-slate-200 px-4 py-3 flex items-center justify-between">
            <div class="flex items-center gap-3">
                <div class="w-10 h-10 bg-brand-100 rounded-full flex items-center justify-center">
                    <svg class="w-6 h-6 text-brand-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"/>
                    </svg>
                </div>
                <div>
                    <h1 class="font-semibold text-slate-900">YoCode AI</h1>
                    <p class="text-xs text-slate-500">Tu asistente de aprendizaje</p>
                </div>
            </div>
            
            <div class="flex items-center gap-4">
                <span class="text-sm text-slate-500">
                    {{ remaining_messages }}/{{ daily_limit }} mensajes hoy
                </span>
                <a href="{% url 'assistant:history' %}" class="text-slate-600 hover:text-slate-900">
                    <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"/>
                    </svg>
                </a>
            </div>
        </header>
        
        <!-- Messages Area -->
        <div id="chat-messages" class="flex-1 overflow-y-auto p-4 space-y-4">
            {% if not messages %}
            <!-- Welcome message -->
            <div class="text-center py-12">
                <div class="w-16 h-16 bg-brand-100 rounded-full flex items-center justify-center mx-auto mb-4">
                    <svg class="w-8 h-8 text-brand-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z"/>
                    </svg>
                </div>
                <h2 class="text-xl font-semibold text-slate-900 mb-2">¡Hola! Soy YoCode AI</h2>
                <p class="text-slate-600 max-w-md mx-auto">
                    Estoy aquí para ayudarte con tus dudas sobre el curso. 
                    Pregúntame sobre Python, automatización, Excel, o cualquier tema de las lecciones.
                </p>
                
                <div class="mt-6 flex flex-wrap justify-center gap-2">
                    <button onclick="sendQuickMessage('¿Cómo instalo Python en mi computadora?')"
                            class="px-4 py-2 bg-slate-100 hover:bg-slate-200 rounded-full text-sm text-slate-700 transition-colors">
                        ¿Cómo instalo Python?
                    </button>
                    <button onclick="sendQuickMessage('¿Qué es pip y para qué sirve?')"
                            class="px-4 py-2 bg-slate-100 hover:bg-slate-200 rounded-full text-sm text-slate-700 transition-colors">
                        ¿Qué es pip?
                    </button>
                    <button onclick="sendQuickMessage('¿Cómo automatizo Excel con Python?')"
                            class="px-4 py-2 bg-slate-100 hover:bg-slate-200 rounded-full text-sm text-slate-700 transition-colors">
                        Automatizar Excel
                    </button>
                </div>
            </div>
            {% else %}
            {% for msg in messages %}
            <div class="flex {% if msg.role == 'user' %}justify-end{% else %}justify-start{% endif %}">
                <div class="max-w-[80%] {% if msg.role == 'user' %}bg-brand-600 text-white{% else %}bg-white border border-slate-200{% endif %} rounded-2xl px-4 py-3 shadow-sm">
                    {% if msg.role == 'assistant' %}
                    <div class="flex items-center gap-2 mb-2">
                        <div class="w-6 h-6 bg-brand-100 rounded-full flex items-center justify-center">
                            <svg class="w-4 h-4 text-brand-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"/>
                            </svg>
                        </div>
                        <span class="text-xs font-medium text-slate-500">YoCode AI</span>
                    </div>
                    {% endif %}
                    <div class="prose prose-sm {% if msg.role == 'user' %}prose-invert{% endif %} max-w-none">
                        {{ msg.content|linebreaks }}
                    </div>
                </div>
            </div>
            {% endfor %}
            {% endif %}
            
            <!-- Loading indicator (hidden by default) -->
            <div id="loading-indicator" class="hidden flex justify-start">
                <div class="bg-white border border-slate-200 rounded-2xl px-4 py-3 shadow-sm">
                    <div class="flex items-center gap-2">
                        <div class="w-6 h-6 bg-brand-100 rounded-full flex items-center justify-center">
                            <svg class="w-4 h-4 text-brand-600 animate-pulse" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"/>
                            </svg>
                        </div>
                        <span class="text-sm text-slate-500">Pensando...</span>
                        <div class="flex space-x-1">
                            <div class="w-2 h-2 bg-slate-400 rounded-full animate-bounce" style="animation-delay: 0ms;"></div>
                            <div class="w-2 h-2 bg-slate-400 rounded-full animate-bounce" style="animation-delay: 150ms;"></div>
                            <div class="w-2 h-2 bg-slate-400 rounded-full animate-bounce" style="animation-delay: 300ms;"></div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        
        <!-- Input Area -->
        <div class="border-t border-slate-200 bg-white p-4">
            <form id="chat-form" class="flex gap-3">
                {% csrf_token %}
                <input type="hidden" id="session-id" value="{{ session.id }}">
                
                <div class="flex-1 relative">
                    <textarea id="message-input"
                              rows="1"
                              placeholder="Escribe tu pregunta..."
                              class="w-full px-4 py-3 border border-slate-300 rounded-xl focus:ring-2 focus:ring-brand-500 focus:border-brand-500 resize-none"
                              {% if not can_send %}disabled{% endif %}></textarea>
                </div>
                
                <button type="submit"
                        id="send-button"
                        {% if not can_send %}disabled{% endif %}
                        class="px-6 py-3 bg-brand-600 hover:bg-brand-700 disabled:bg-slate-300 disabled:cursor-not-allowed text-white font-medium rounded-xl transition-colors flex items-center gap-2">
                    <span>Enviar</span>
                    <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8"/>
                    </svg>
                </button>
            </form>
            
            {% if not can_send %}
            <p class="text-sm text-red-600 mt-2">
                Has alcanzado tu límite diario de {{ daily_limit }} mensajes. Vuelve mañana.
            </p>
            {% endif %}
        </div>
    </main>
</div>

<script>
const chatMessages = document.getElementById('chat-messages');
const chatForm = document.getElementById('chat-form');
const messageInput = document.getElementById('message-input');
const sendButton = document.getElementById('send-button');
const loadingIndicator = document.getElementById('loading-indicator');
const sessionId = document.getElementById('session-id').value;

// Auto-resize textarea
messageInput.addEventListener('input', function() {
    this.style.height = 'auto';
    this.style.height = Math.min(this.scrollHeight, 150) + 'px';
});

// Handle form submission
chatForm.addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const message = messageInput.value.trim();
    if (!message) return;
    
    await sendMessage(message);
});

// Handle Enter key (Shift+Enter for new line)
messageInput.addEventListener('keydown', function(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        chatForm.dispatchEvent(new Event('submit'));
    }
});

async function sendMessage(message) {
    // Add user message to UI
    addMessageToUI(message, 'user');
    
    // Clear input
    messageInput.value = '';
    messageInput.style.height = 'auto';
    
    // Show loading
    loadingIndicator.classList.remove('hidden');
    sendButton.disabled = true;
    scrollToBottom();
    
    try {
        const response = await fetch('{% url "assistant:send_message" %}', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': '{{ csrf_token }}'
            },
            body: JSON.stringify({
                message: message,
                session_id: sessionId
            })
        });
        
        const data = await response.json();
        
        // Hide loading
        loadingIndicator.classList.add('hidden');
        
        if (data.success) {
            addMessageToUI(data.response, 'assistant');
            
            // Update remaining messages counter
            document.querySelector('[class*="remaining"]')?.closest('span')?.
                replaceWith(createTextNode(`${data.remaining_messages}/50 mensajes hoy`));
        } else {
            addMessageToUI(data.error || 'Error al procesar tu mensaje.', 'error');
        }
        
    } catch (error) {
        loadingIndicator.classList.add('hidden');
        addMessageToUI('Error de conexión. Intenta de nuevo.', 'error');
    }
    
    sendButton.disabled = false;
    scrollToBottom();
}

function addMessageToUI(content, role) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `flex ${role === 'user' ? 'justify-end' : 'justify-start'}`;
    
    const isError = role === 'error';
    const bgClass = role === 'user' ? 'bg-brand-600 text-white' : 
                   isError ? 'bg-red-100 border border-red-200 text-red-800' :
                   'bg-white border border-slate-200';
    
    let avatarHTML = '';
    if (role === 'assistant') {
        avatarHTML = `
            <div class="flex items-center gap-2 mb-2">
                <div class="w-6 h-6 bg-brand-100 rounded-full flex items-center justify-center">
                    <svg class="w-4 h-4 text-brand-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"/>
                    </svg>
                </div>
                <span class="text-xs font-medium text-slate-500">YoCode AI</span>
            </div>
        `;
    }
    
    messageDiv.innerHTML = `
        <div class="max-w-[80%] ${bgClass} rounded-2xl px-4 py-3 shadow-sm">
            ${avatarHTML}
            <div class="prose prose-sm ${role === 'user' ? 'prose-invert' : ''} max-w-none">
                ${formatMessage(content)}
            </div>
        </div>
    `;
    
    // Insert before loading indicator
    chatMessages.insertBefore(messageDiv, loadingIndicator);
}

function formatMessage(content) {
    // Basic markdown-like formatting
    return content
        .replace(/\n/g, '<br>')
        .replace(/```(\w+)?\n([\s\S]*?)```/g, '<pre class="bg-slate-800 text-slate-100 p-3 rounded-lg overflow-x-auto"><code>$2</code></pre>')
        .replace(/`([^`]+)`/g, '<code class="bg-slate-100 text-slate-800 px-1 rounded">$1</code>')
        .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
        .replace(/\*([^*]+)\*/g, '<em>$1</em>');
}

function scrollToBottom() {
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function sendQuickMessage(message) {
    messageInput.value = message;
    chatForm.dispatchEvent(new Event('submit'));
}

// Initial scroll
scrollToBottom();
</script>
{% endblock %}
```

### 4.6 Assistant Tests

**File: `apps/assistant/tests.py`**

```python
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from unittest.mock import patch, MagicMock
from .models import ChatSession, ChatMessage, AIAssistantConfig


class ChatSessionTestCase(TestCase):
    """Tests for ChatSession model."""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.user.profile.grant_access()
    
    def test_session_creation(self):
        """Test chat session is created correctly."""
        session = ChatSession.objects.create(user=self.user)
        self.assertEqual(session.user, self.user)
        self.assertTrue(session.is_active)
    
    def test_generate_title(self):
        """Test title generation from first message."""
        session = ChatSession.objects.create(user=self.user)
        ChatMessage.objects.create(
            session=session,
            role='user',
            content='¿Cómo instalo Python en Windows?'
        )
        
        session.generate_title()
        self.assertIsNotNone(session.title)
        self.assertIn('instalo Python', session.title)


class ChatMessageTestCase(TestCase):
    """Tests for ChatMessage model."""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.session = ChatSession.objects.create(user=self.user)
    
    def test_message_creation(self):
        """Test message is created correctly."""
        msg = ChatMessage.objects.create(
            session=self.session,
            role='user',
            content='Test message'
        )
        
        self.assertEqual(msg.session, self.session)
        self.assertEqual(msg.role, 'user')


class AIAssistantConfigTestCase(TestCase):
    """Tests for AI Assistant configuration."""
    
    def test_singleton_config(self):
        """Test that only one config can exist."""
        config1 = AIAssistantConfig.get_config()
        config2 = AIAssistantConfig.get_config()
        
        self.assertEqual(config1.pk, config2.pk)
    
    def test_default_values(self):
        """Test default configuration values."""
        config = AIAssistantConfig.get_config()
        
        self.assertEqual(config.model_name, 'gemini-1.5-flash')
        self.assertEqual(config.daily_message_limit, 50)
        self.assertTrue(config.is_enabled)


class ChatAccessTestCase(TestCase):
    """Tests for chat access control."""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.chat_url = reverse('assistant:chat')
    
    def test_anonymous_user_redirected(self):
        """Test that anonymous users are redirected."""
        response = self.client.get(self.chat_url)
        self.assertEqual(response.status_code, 302)
    
    def test_unpaid_user_redirected(self):
        """Test that unpaid users are redirected."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(self.chat_url)
        self.assertEqual(response.status_code, 302)
    
    def test_paid_user_can_access(self):
        """Test that paid users can access chat."""
        self.user.profile.grant_access()
        self.client.login(username='testuser', password='testpass123')
        
        # Need to mock the config to ensure AI is enabled
        AIAssistantConfig.get_config()
        
        response = self.client.get(self.chat_url)
        self.assertEqual(response.status_code, 200)


class DailyLimitTestCase(TestCase):
    """Tests for daily message limit."""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.user.profile.grant_access()
    
    def test_can_use_ai_within_limit(self):
        """Test user can use AI within daily limit."""
        self.user.profile.ai_messages_today = 10
        self.user.profile.save()
        
        self.assertTrue(self.user.profile.can_use_ai_assistant())
    
    def test_cannot_use_ai_at_limit(self):
        """Test user cannot use AI at daily limit."""
        from datetime import date
        self.user.profile.ai_messages_today = 50
        self.user.profile.ai_messages_reset_date = date.today()
        self.user.profile.save()
        
        self.assertFalse(self.user.profile.can_use_ai_assistant())
    
    def test_admin_unlimited_access(self):
        """Test admin has unlimited access."""
        self.user.profile.is_admin = True
        self.user.profile.ai_messages_today = 100
        self.user.profile.save()
        
        self.assertTrue(self.user.profile.can_use_ai_assistant())
    
    def test_counter_resets_daily(self):
        """Test that counter resets each day."""
        from datetime import date, timedelta
        
        yesterday = date.today() - timedelta(days=1)
        self.user.profile.ai_messages_today = 50
        self.user.profile.ai_messages_reset_date = yesterday
        self.user.profile.save()
        
        # This should reset the counter
        self.assertTrue(self.user.profile.can_use_ai_assistant())
        self.assertEqual(self.user.profile.ai_messages_today, 0)
```

---

## 4B. Marketing Studio (Gemini Marketing Engine)

**App:** `apps/marketing` · **Access:** admin / super-user only (`AdminRequiredMixin`) · **URLs:** namespace `marketing`, mounted at `/administracion/estudio/` · **Discoverability:** "Marketing" tab in both the admin dashboard's inline nav and the shared `administration/_admin_nav.html`, plus two quick-action buttons on the admin dashboard ("Crear Contenido de Marketing", "Planear Evento en Vivo").

An in-platform studio that generates publish-ready marketing content with Gemini, so the operator can create and copy content from any device. It reuses the proven structured-generation pattern of the franchise/MVP proposal generators (`apps/landing/proposal_service.py`): ask Gemini for structured JSON, validate, fall back to a deterministic on-brand template when `GEMINI_API_KEY` is missing or Gemini is unreachable, then persist. Two generators share one studio, one config, and one isolated budget:

**Models** (`apps/marketing/models.py`):
- `MarketingStudioConfig` (singleton, like `AIAssistantConfig`): `brand_system_prompt`, `model_name` (default `gemini-2.0-flash`), `temperature` (0.9, creative), `max_output_tokens`, `daily_generation_limit`, `daily_token_budget`, `is_enabled`. The token budget is **isolated** from the AI tutor's budget (and shared across both generators below), so marketing can never starve the chat assistant.
- `MarketingAsset`: one social-content asset. Inputs (`asset_type`, `business_line`, `goal`, `topic`, `content_pillar`, `tone`, `extra_instructions`) + structured output (`title`, `hook`, `body`, `cta`, `hashtags`, `structured_payload` JSON for carousel slides, `raw_gemini_response`) + metadata (`generated_by`, `gemini_model` or `'fallback'`, `tokens_used`, `status`).
- `EventKit`: one complete live-event kit (the live-training-events generator). Inputs (`event_format`, `audience`, `business_line`, `goal`, `location`, `target_size`, `event_date`, `topic`) + structured output (`summary`, `value_proposition`, `agenda`, `demos`, `audience_sources`, `invitations` for LinkedIn/Instagram/WhatsApp/email, `campaign_timeline`, `follow_up`, `logistics_checklist`).

**Generator 1 — Contenido para redes** (`content_service.py`, `prompts.py`, `StudioView`): TikTok script, Instagram caption, Instagram carousel (per-slide JSON), LinkedIn post. `GenerateAssetView` (rate-limited 20/min + budget check) → `AssetDetailView` (copy-per-block + `RegenerateView`) → `AssetListView`. **v3.87:** every prompt now appends a `COPYWRITING_GUIDE` (hook in 2 seconds, sell the result not the feature, be specific + emotional + human, one CTA, measured emoji use) and the per-format specs carry structure/hook guidance, so the output sounds more engaging and attractive.

**Generator 2 — Eventos en vivo** (`event_service.py`, `EventStudioView`, mounted at `/administracion/estudio/eventos/`): plans a small (5–10 person) live training event and produces the full plan plus all invitation messages. `GenerateEventKitView` → `EventKitDetailView` (copy-per-block) → `EventKitListView`. The detail page also offers a downloadable, attendee-facing **invitation brochure PDF** (`event_pdf.py::render_event_brochure_pdf`, served by `EventBrochurePDFView` at `…/eventos/<pk>/invitacion-pdf/`): a branded, professional flyer (title, value proposition, Fecha/Lugar/Cupo meta pills, summary, agenda time-pill table, "lo que vas a construir" checklist, three-steps + accent CTA bands) built from the `lesson_pdf` blocks per `pdf_desing.md`; only attendee-relevant fields are included. Strategy doc: `live_events_playbook.md`.

**Generator 3 — PDF de ventas** (`sales_service.py` + `sales_pdf.py`, `SalesStudioView`, `/administracion/estudio/ventas/`): Gemini drafts a one-page sales sheet (`SalesSheet`: `headline`, `subheadline`, `intro`, `value_props`, `key_points`, `who_for`, `stats`, `guarantee`, `cta`) and `render_sales_sheet_pdf` renders a branded, downloadable PDF by reusing the `apps/content/lesson_pdf.py` building blocks (header/footer chrome, section headers, three-steps + CTA bands, palette) per `pdf_desing.md`. **v3.87 enrichment** for a stronger sales tool: a result-driven Gemini prompt, a **"Para quién es"** audience card, a **risk-reversal guarantee** callout, and a **testimonials** section built from a snapshot of **real approved testimonials** (`SalesSheet.testimonials`, pulled from the homepage `ContactMessage` pool at generation — author + role + rating, omitted gracefully when none exist; all user-text is escaped + em-dash sanitized). `SalesSheetPDFView` serves it with `Cache-Control: private, no-store`.

**Generator 4 — Imágenes para redes** (`image_service.py`, `ImageStudioView`, `/administracion/estudio/imagenes/`): produces a downloadable social image (`MarketingImage`) with an attention-grabbing CTA. Gemini text drafts the headline/subtext/CTA; the image itself comes from **Gemini image ("Nano Banana", `gemini-2.5-flash-image-preview`)** when available, else a deterministic on-brand **Pillow composer** (`compose_image`), sized per platform (IG post/story, LinkedIn, WhatsApp). The composer renders text with **ReportLab's bundled Bitstream Vera Sans TTF** (`Vera.ttf` / `VeraBd.ttf`) for full Spanish glyph coverage (accents, ¡, ¿, ñ — fixes the "tofu" boxes Pillow's default font produced).

**v3.86 visual engine upgrade:** picked via two selectors on the form. (a) **10 color themes** (`THEME_GRADIENTS` / `IMAGE_THEMES`): brand, ocean, violet, pink, accent (now a sunset orange→rose, not flat orange), gold, emerald, teal, graphite, dark. (b) **4 decorative styles** (`MarketingImage.style` / `IMAGE_STYLES`): orbs, spotlight, dots, diagonal. The brand logo (`static/images/logo-primary-2026-02-13.png`) is pasted top-left **on a dark translucent glass chip**, so the orange logo stays legible on every theme including orange/gold (it used to vanish on the flat-orange background). Each image also gets a brand **accent bar** under the headline, a **dark bottom scrim** so the CTA + footer stay readable on light themes, and a **warm-theme CTA rule** (dark slate pill on orange/gold instead of an orange pill that would blend in). Headline, CTA and footer auto-shrink to fit each platform's width. Either path saves a PNG to the `image` field; `ImageDownloadView` force-downloads it. The image model name is configurable via `settings.GEMINI_IMAGE_MODEL`.

Every generation/deletion across all four generators writes an append-only `AdminAuditLog` row, shares the single tutor-isolated daily budget, is rate-limited, and sanitizes em dashes (brand rule). Every page is mobile-first per `design_rules.md`.

> Build plan and future phases (PDF export, direct-publish, B2B resale): `gemini_marketing_studio_plan.md`. Live-events strategy: `live_events_playbook.md`.

**Studio navigation:** all studio pages share one sub-nav partial (`marketing/_studio_nav.html`, param `studio_active`) with six consistent tabs (Contenido para redes, Eventos en vivo, Biblioteca, Mis eventos, PDF de ventas, Imágenes), so navigation labels are identical on every page. The library/studio pages expose per-item **delete** buttons so the operator can prune old versions.

---

## 4C. AI Lesson Generator (admin create-lesson)

**Service:** `apps/content/lesson_ai_service.py` · **View:** `administration.AdminLessonGenerateView` (`AdminRequiredMixin` + `RateLimitMixin` 15/min, JSON) at `/administracion/lecciones/generar-ia/` · **UI:** "Generar con IA" panel on `lesson_create.html`.

The super-user types a topic, picks a track, and Gemini drafts the whole lesson. `generate_lesson_draft(params)` asks Gemini for the **structured prose** (title, subtitle, description, ai_context, teaser, outcomes, steps, warning, takeaway) and then **assembles the lesson HTML in Python** so the output always satisfies `lessons_desing.md`: the mandatory block anatomy (hero, outcomes, steps, tip/warning, takeaway), the correct track gradient + light shade (the `TRACK_STYLES` map mirrors §2/§8), `icon-glass` on saturated containers, `stroke-width="1.5"`, and zero em dashes. Reuses the platform Gemini infra (`google.genai` client + model name from `AIAssistantConfig`) with a deterministic, design-compliant fallback when `GEMINI_API_KEY` is missing. The draft pre-fills the create-lesson form (title, subtitle, description, content HTML, ai_context, lesson_type, duration) via a small `fetch`; the admin reviews, sets the lesson number/status, and saves. Generations are audit-logged.

---

## 5. Authentication System

**Password recovery (forgot password):** `apps/accounts/views.py::CustomPasswordResetView` (rate-limited 3/min, builds reset links from `settings.SITE_URL`, sends HTML + plain-text email). It uses `accounts/forms.py::CustomPasswordResetForm`, which overrides `get_users()` to **also email accounts without a usable password** (e.g. Google/social-login users). Django's default form silently skips those users, so a Google account requested a reset, saw the "te enviamos un correo" confirmation, but never received anything; the override lets them set a password through the reset link and then sign in with email + password. Inactive accounts remain excluded, and nonexistent emails still return the same success page (no user enumeration). Operational reminder: in production `SITE_URL` must be the real `https://…` host and `EMAIL_HOST_PASSWORD` (Gmail App Password) must be set, or links/delivery break (settings warns on the console backend / empty password).

### 5.1 Authentication Mixins

**File: `apps/core/mixins.py`**

```python
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import redirect
from django.contrib import messages


class YoCodeLoginRequiredMixin(LoginRequiredMixin):
    """Enhanced login required mixin with custom redirect."""
    login_url = '/cuentas/iniciar-sesion/'
    redirect_field_name = 'next'


class AdminRequiredMixin(UserPassesTestMixin):
    """Mixin requiring user to be admin."""
    
    def test_func(self):
        return (
            self.request.user.is_authenticated and
            hasattr(self.request.user, 'profile') and
            self.request.user.profile.is_admin
        )
    
    def handle_no_permission(self):
        messages.error(self.request, 'Se requiere acceso de administrador.')
        return redirect('content:dashboard')


class PaidUserRequiredMixin(UserPassesTestMixin):
    """Mixin requiring user to have paid for course access."""
    
    def test_func(self):
        if not self.request.user.is_authenticated:
            return False
        if hasattr(self.request.user, 'profile'):
            return self.request.user.profile.can_access_content
        return False
    
    def handle_no_permission(self):
        if not self.request.user.is_authenticated:
            messages.info(self.request, 'Por favor inicia sesión para continuar.')
            return redirect('accounts:login')
        messages.warning(
            self.request, 
            'Necesitas completar tu pago para acceder al contenido del curso.'
        )
        return redirect('payments:checkout')
```

---

## 6. Root URL Configuration

**File: `yocode/urls.py`**

```python
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Django admin (optional, but useful)
    path('django-admin/', admin.site.urls),
    
    # Landing page (public)
    path('', include('apps.landing.urls', namespace='landing')),
    
    # Authentication
    path('cuentas/', include('apps.accounts.urls', namespace='accounts')),
    
    # Course content (requires auth + payment)
    path('curso/', include('apps.content.urls', namespace='content')),
    
    # Payments
    path('pagos/', include('apps.payments.urls', namespace='payments')),
    
    # AI Assistant (requires auth + payment)
    path('asistente/', include('apps.assistant.urls', namespace='assistant')),
    
    # Admin panel (requires admin role)
    path('administracion/', include('apps.administration.urls', namespace='administration')),
]

# Static and media files in development
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Custom error handlers
handler404 = 'apps.core.views.handler404'
handler500 = 'apps.core.views.handler500'
```

---

## 7. Settings Configuration

**File: `yocode/settings.py`**

```python
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

# Security
SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-here')
DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
ALLOWED_HOSTS = os.getenv('ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')

# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # Third-party
    'ckeditor',
    
    # Local apps
    'apps.accounts',
    'apps.core',
    'apps.landing',
    'apps.content',
    'apps.payments',
    'apps.administration',
    'apps.notifications',
    'apps.assistant',  # AI Assistant
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'yocode.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'apps.core.context_processors.global_context',
            ],
        },
    },
]

WSGI_APPLICATION = 'yocode.wsgi.application'

# =============================================================================
# DATABASE CONFIGURATION
# =============================================================================

# Check if running on PythonAnywhere (production)
ON_PYTHONANYWHERE = 'PYTHONANYWHERE_DOMAIN' in os.environ

if ON_PYTHONANYWHERE:
    # Production: PythonAnywhere PostgreSQL
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': os.getenv('DB_NAME'),
            'USER': os.getenv('DB_USER'),
            'PASSWORD': os.getenv('DB_PASSWORD'),
            'HOST': os.getenv('DB_HOST'),  # e.g., 'yourusername-1234.postgres.pythonanywhere-services.com'
            'PORT': os.getenv('DB_PORT', '10123'),  # PythonAnywhere uses non-standard port
            'OPTIONS': {
                'sslmode': 'require',
            },
        }
    }
else:
    # Development: SQLite or local PostgreSQL
    DATABASES = {
        'default': {
            'ENGINE': os.getenv('DB_ENGINE', 'django.db.backends.sqlite3'),
            'NAME': os.getenv('DB_NAME', BASE_DIR / 'db.sqlite3'),
            'USER': os.getenv('DB_USER', ''),
            'PASSWORD': os.getenv('DB_PASSWORD', ''),
            'HOST': os.getenv('DB_HOST', ''),
            'PORT': os.getenv('DB_PORT', ''),
        }
    }

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# Internationalization
LANGUAGE_CODE = 'es-mx'
TIME_ZONE = 'America/Mexico_City'
USE_I18N = True
USE_TZ = True

# Static files
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'

# Use whitenoise for static files
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

# Media files
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Authentication
LOGIN_URL = '/cuentas/iniciar-sesion/'
LOGIN_REDIRECT_URL = '/curso/dashboard/'
LOGOUT_REDIRECT_URL = '/'

# =============================================================================
# EMAIL CONFIGURATION
# =============================================================================
EMAIL_BACKEND = os.getenv('EMAIL_BACKEND', 'django.core.mail.backends.console.EmailBackend')
EMAIL_HOST = os.getenv('EMAIL_HOST', 'smtp.gmail.com')
EMAIL_PORT = int(os.getenv('EMAIL_PORT', 587))
EMAIL_USE_TLS = os.getenv('EMAIL_USE_TLS', 'True').lower() == 'true'
EMAIL_HOST_USER = os.getenv('EMAIL_HOST_USER', '')
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD', '')
DEFAULT_FROM_EMAIL = os.getenv('DEFAULT_FROM_EMAIL', 'YoCode <noreply@yocode.com>')
ADMIN_EMAIL = os.getenv('ADMIN_EMAIL', '')

# =============================================================================
# STRIPE CONFIGURATION
# =============================================================================
STRIPE_PUBLIC_KEY = os.getenv('STRIPE_PUBLIC_KEY', '')
STRIPE_SECRET_KEY = os.getenv('STRIPE_SECRET_KEY', '')
STRIPE_WEBHOOK_SECRET = os.getenv('STRIPE_WEBHOOK_SECRET', '')

# =============================================================================
# GOOGLE GEMINI AI CONFIGURATION
# =============================================================================
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')

# =============================================================================
# SITE CONFIGURATION
# =============================================================================
SITE_URL = os.getenv('SITE_URL', 'http://localhost:8000')
PROJECT_NAME = 'YoCode'

# CKEditor configuration
CKEDITOR_CONFIGS = {
    'default': {
        'toolbar': 'full',
        'height': 400,
        'width': '100%',
    },
}

# =============================================================================
# LOGGING CONFIGURATION
# =============================================================================
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
        },
        'file_debug': {
            'level': 'DEBUG',
            'class': 'logging.FileHandler',
            'filename': BASE_DIR / 'logs' / 'debug.log',
            'formatter': 'verbose',
        },
        'file_error': {
            'level': 'ERROR',
            'class': 'logging.FileHandler',
            'filename': BASE_DIR / 'logs' / 'error.log',
            'formatter': 'verbose',
        },
    },
    'root': {
        'handlers': ['console', 'file_debug', 'file_error'] if not ON_PYTHONANYWHERE else ['console'],
        'level': 'INFO',
    },
}

# =============================================================================
# SECURITY SETTINGS (PRODUCTION)
# =============================================================================
if not DEBUG:
    SECURE_BROWSER_XSS_FILTER = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    X_FRAME_OPTIONS = 'DENY'
    
    # PythonAnywhere handles SSL termination
    if ON_PYTHONANYWHERE:
        SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
        SECURE_SSL_REDIRECT = True

# =============================================================================
# CSRF SETTINGS FOR PYTHONANYWHERE
# =============================================================================
if ON_PYTHONANYWHERE:
    CSRF_TRUSTED_ORIGINS = [
        f"https://{host}" for host in ALLOWED_HOSTS if host != 'localhost'
    ]
```

---

## 8. Environment Variables

**File: `.env.example`**

```bash
# =============================================================================
# DJANGO SETTINGS
# =============================================================================
SECRET_KEY=your-super-secret-key-change-this-in-production
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# =============================================================================
# DATABASE - DEVELOPMENT (SQLite)
# =============================================================================
# For development, you can use SQLite (default) or configure PostgreSQL locally
# DB_ENGINE=django.db.backends.sqlite3
# DB_NAME=db.sqlite3

# =============================================================================
# DATABASE - PRODUCTION (PythonAnywhere PostgreSQL)
# =============================================================================
# Get these from PythonAnywhere Dashboard > Databases
DB_ENGINE=django.db.backends.postgresql
DB_NAME=yourusername$yocode
DB_USER=yourusername
DB_PASSWORD=your-postgres-password
DB_HOST=yourusername-1234.postgres.pythonanywhere-services.com
DB_PORT=10123

# =============================================================================
# EMAIL CONFIGURATION
# =============================================================================
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-specific-password
DEFAULT_FROM_EMAIL=YoCode <noreply@yocode.com>
ADMIN_EMAIL=admin@yocode.com

# =============================================================================
# STRIPE PAYMENT PROCESSING - CONFIGURED
# =============================================================================
# Account: <your-stripe-account-id>
# Dashboard: https://dashboard.stripe.com/test/apikeys
# TEST MODE - Switch to LIVE keys for production
STRIPE_PUBLIC_KEY=<your-stripe-test-publishable-key>   # Get from Stripe Dashboard
STRIPE_SECRET_KEY=<your-stripe-test-secret-key>        # NEVER commit a real key; keep it in .env only
STRIPE_WEBHOOK_SECRET=whsec_...  # Create webhook at Dashboard > Webhooks

# =============================================================================
# GOOGLE GEMINI AI
# =============================================================================
# Get from: https://makersuite.google.com/app/apikey
GEMINI_API_KEY=your-gemini-api-key

# =============================================================================
# SITE URL
# =============================================================================
# Development
SITE_URL=http://localhost:8000

# Production (PythonAnywhere)
# SITE_URL=https://yourusername.pythonanywhere.com
```

---

## 9. PythonAnywhere Pro Deployment Guide

### 9.1 Prerequisites

- **PythonAnywhere Pro Account** ($5-12/month for custom domains and more features)
- **PostgreSQL Add-on** (included with paid plans or $7/month extra)
- Domain name (optional, but recommended)

### 9.2 Step-by-Step Deployment

#### Step 1: Create PostgreSQL Database

1. Log into PythonAnywhere Dashboard
2. Go to **Databases** tab
3. Click **Create a PostgreSQL database**
4. Note down:
   - Database name: `yourusername$yocode`
   - Username: `yourusername`
   - Host: `yourusername-1234.postgres.pythonanywhere-services.com`
   - Port: `10123` (or similar)
5. Set a strong password

#### Step 2: Upload Project Code

**Option A: Using Git (Recommended)**

```bash
# In PythonAnywhere Bash console
cd ~
git clone https://github.com/yourusername/yocode.git
cd yocode
```

**Option B: Using Files Tab**
- Zip your project and upload via the Files tab
- Extract in your home directory

#### Step 3: Create Virtual Environment

```bash
# In PythonAnywhere Bash console
cd ~/yocode
mkvirtualenv --python=/usr/bin/python3.11 yocode-venv
pip install -r requirements.txt
```

#### Step 4: Configure Environment Variables

Create `.env` file in project root:

```bash
cd ~/yocode
nano .env
```

Add all environment variables from `.env.example` with production values.

#### Step 5: Configure WSGI

Go to **Web** tab → Click on your WSGI configuration file:

```python
# /var/www/yourusername_pythonanywhere_com_wsgi.py

import os
import sys
from dotenv import load_dotenv

# Add project directory to path
project_home = '/home/yourusername/yocode'
if project_home not in sys.path:
    sys.path.insert(0, project_home)

# Load environment variables
load_dotenv(os.path.join(project_home, '.env'))

# Set Django settings module
os.environ['DJANGO_SETTINGS_MODULE'] = 'yocode.settings'

# Import Django application
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

#### Step 6: Configure Static Files

In **Web** tab, add static files mapping:

| URL | Directory |
|-----|-----------|
| `/static/` | `/home/yourusername/yocode/staticfiles` |
| `/media/` | `/home/yourusername/yocode/media` |

#### Step 7: Run Database Migrations

```bash
# In PythonAnywhere Bash console
cd ~/yocode
workon yocode-venv
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py seed_lessons
python manage.py createsuperuser
```

#### Step 8: Set Up Scheduled Task (Optional)

For daily cleanup or maintenance, go to **Tasks** tab:

```bash
# Daily at 3:00 AM
cd ~/yocode && workon yocode-venv && python manage.py clearsessions
```

#### Step 9: Configure Custom Domain (Pro Feature)

1. Go to **Web** tab
2. Add custom domain (e.g., `yocode.com`)
3. Set up DNS CNAME record pointing to `yourusername.pythonanywhere.com`
4. Enable HTTPS (automatic with Let's Encrypt)

#### Step 10: Reload Application

Click **Reload** button in Web tab.

### 9.3 PythonAnywhere-Specific Settings

**File: `yocode/pythonanywhere_wsgi.py`** (backup WSGI)

```python
"""
WSGI config for YoCode on PythonAnywhere.
"""
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Project paths
PROJECT_DIR = Path(__file__).resolve().parent.parent
BASE_DIR = PROJECT_DIR

# Add to Python path
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

# Load environment variables
env_path = PROJECT_DIR / '.env'
if env_path.exists():
    load_dotenv(env_path)

# Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'yocode.settings')

# Create logs directory if not exists
logs_dir = PROJECT_DIR / 'logs'
logs_dir.mkdir(exist_ok=True)

# WSGI application
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

### 9.4 Stripe Webhook Configuration

1. Go to Stripe Dashboard → Developers → Webhooks
2. Add endpoint: `https://yourdomain.com/pagos/webhook/`
3. Select events:
   - `checkout.session.completed`
   - `payment_intent.payment_failed`
4. Copy signing secret to `.env` as `STRIPE_WEBHOOK_SECRET`

### 9.5 Gemini API Setup

1. Go to https://makersuite.google.com/app/apikey
2. Create new API key
3. Add to `.env` as `GEMINI_API_KEY`

**Important:** Gemini API has generous free tier:
- 60 requests per minute
- 1 million tokens per month free
- Perfect for MVP/small scale

---

## 10. Gemini AI Configuration Guide

### 10.1 Getting Gemini API Key

1. Visit https://makersuite.google.com/app/apikey
2. Sign in with Google account
3. Click "Create API Key"
4. Copy the key (starts with `AIza...`)

### 10.2 Model Options

| Model | Best For | Speed | Cost |
|-------|----------|-------|------|
| `gemini-1.5-flash` | Fast responses, simple queries | ⚡ Very Fast | 💰 Free tier generous |
| `gemini-1.5-pro` | Complex reasoning, longer context | 🐢 Slower | 💰💰 More expensive |

**Recommendation:** Start with `gemini-1.5-flash` for MVP.

### 10.3 Admin Configuration

After deployment, configure AI via Django admin or directly in database:

```python
# In Django shell
from apps.assistant.models import AIAssistantConfig

config = AIAssistantConfig.get_config()
config.model_name = 'gemini-1.5-flash'
config.temperature = 0.7  # 0.0-1.0
config.max_output_tokens = 1024
config.daily_message_limit = 50  # Per user per day
config.is_enabled = True
config.save()
```

### 10.4 Customizing AI Personality

Edit the system prompt in `AIAssistantConfig.system_prompt`:

```python
config.system_prompt = '''Eres YoCode AI, un asistente amigable que ayuda a estudiantes 
hispanohablantes a aprender automatización con Python e IA.

Tu personalidad:
- Amigable y paciente
- Explicas conceptos de forma simple
- Usas analogías del mundo real
- Celebras el progreso del estudiante
- Respondes SIEMPRE en español de México

{course_context}
{current_lesson}
'''
config.save()
```

---

## 11. Testing Suite

### 11.1 Running All Tests

```bash
# Development
python manage.py test

# Specific app
python manage.py test apps.assistant
python manage.py test apps.payments

# With verbosity
python manage.py general_test --verbose
```

### 11.2 Test Coverage Summary

| App | Test File | Coverage |
|-----|-----------|----------|
| accounts | `apps/accounts/tests.py` | User, Profile, Auth |
| content | `apps/content/tests.py` | Lessons, Progress |
| payments | `apps/payments/tests.py` | Checkout, Webhooks |
| assistant | `apps/assistant/tests.py` | Chat, Limits, Gemini |

---

## 12. Production Checklist

### Pre-Launch Tasks

#### PythonAnywhere Setup
- [ ] Create PythonAnywhere Pro account
- [ ] Set up PostgreSQL database
- [ ] Clone/upload project code
- [ ] Create virtual environment with Python 3.11
- [ ] Install all requirements
- [ ] Configure WSGI file
- [ ] Set up static files mapping
- [ ] Configure environment variables

#### Database
- [ ] Run migrations
- [ ] Create superuser
- [ ] Seed initial lessons
- [ ] Configure AI Assistant settings
- [ ] Verify database connections

#### External Services
- [ ] Configure Stripe live keys
- [ ] Set up Stripe webhook endpoint
- [ ] Get Gemini API key
- [ ] Configure email SMTP
- [ ] Test all integrations

#### Security
- [ ] Set `DEBUG=False`
- [ ] Generate strong `SECRET_KEY`
- [ ] Enable HTTPS
- [ ] Configure `ALLOWED_HOSTS`
- [ ] Set `CSRF_TRUSTED_ORIGINS`
- [ ] Review admin passwords

#### Testing
- [ ] Run full test suite
- [ ] Test user registration flow
- [ ] Test payment flow (Stripe test mode first)
- [ ] Test AI assistant responses
- [ ] Test email notifications
- [ ] Test on mobile devices

#### Final Steps
- [ ] Collect static files
- [ ] Configure custom domain (optional)
- [ ] Set up error monitoring
- [ ] Create backup schedule
- [ ] Document admin procedures

---

## 13. AI Agent Instructions

### 13.1 Code Generation Guidelines

When generating code for this project, AI agents should:

1. **Follow the established patterns** in this PRD exactly
2. **Use class-based views** with appropriate mixins
3. **Include proper error handling** and logging
4. **Add CSRF protection** to all forms
5. **Use `select_related()` and `prefetch_related()`** for query optimization
6. **All frontend text must be in Spanish (Mexico)**
7. **Write tests** for new functionality
8. **Ensure mobile responsiveness** using Tailwind CSS
9. **Handle Gemini API errors gracefully** with user-friendly messages

### 13.2 Key Integration Points

```
User registers → Welcome email sent
User pays → Payment confirmation email + Access granted
User accesses chat → Gemini API called with course context
Admin publishes lesson → Email notification to all paid users
```

### 13.3 Spanish (Mexico) Text Guidelines

All user-facing text must be in Spanish (Mexico):

| English | Spanish (MX) |
|---------|--------------|
| AI Assistant | Asistente IA |
| Chat | Chat |
| Send | Enviar |
| New conversation | Nueva conversación |
| Thinking... | Pensando... |
| Daily limit reached | Límite diario alcanzado |
| Messages remaining | Mensajes restantes |

---

## Appendix A: Quick Reference Commands

```bash
# Development
python manage.py runserver
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py shell

# Initial Data
python manage.py seed_lessons

# Testing
python manage.py test
python manage.py test apps.assistant
python manage.py general_test --verbose

# PythonAnywhere Production
workon yocode-venv
python manage.py migrate
python manage.py collectstatic --noinput
# Then reload via Web tab
```

---

## Appendix B: Troubleshooting

### Common PythonAnywhere Issues

**502 Bad Gateway**
- Check WSGI configuration
- Verify virtual environment path
- Check error logs in Web tab

**Static files not loading**
- Run `collectstatic`
- Verify static files mapping in Web tab
- Check `STATIC_ROOT` setting

**Database connection errors**
- Verify PostgreSQL credentials
- Check host and port
- Ensure SSL mode is enabled

### Gemini API Issues

**Rate limiting**
- Implement exponential backoff
- Check daily limits
- Consider upgrading API tier

**Content blocked**
- Adjust safety settings
- Review system prompt
- Handle gracefully in UI

---

## Appendix C: Implementation Status (Updated: February 4, 2026)

### Completed Features

#### Core Infrastructure
- [x] Django 6.x project setup with proper app structure
- [x] Environment configuration with python-dotenv
- [x] SQLite for development / PostgreSQL for production
- [x] WhiteNoise static files handling
- [x] Custom context processors for global template variables
- [x] Error handlers (404, 500)
- [x] Superuser/staff access control for all protected resources

#### Apps Implemented
- [x] **Landing App** - Homepage with hero, features, curriculum, pricing sections
- [x] **Accounts App** - User registration, login, logout, profile management, password reset
- [x] **Content App** - Dashboard, lesson list, lesson detail, progress tracking
- [x] **Payments App** - Stripe checkout integration, webhook handling
- [x] **Assistant App** - AI chat interface with Gemini integration (google.genai)
- [x] **Administration App** - Admin dashboard, lesson management, user management, analytics
- [x] **Notifications App** - Email notification system configured

#### Templates Created
- [x] Base template with Tailwind CSS, responsive navigation, mobile menu
- [x] Landing page (index.html) - Full marketing page (curriculum section: Foundation 1-5, Practical 6-10, Creative 12-15 cards; "Plataforma en crecimiento" banner section at `#creciendo`; pulsing "Nuevas lecciones cada mes" hero trust badge — see §28 of `design_rules.md`)
- [x] Account templates (login, register, profile, password reset flow)
- [x] Content templates (dashboard, lesson_list, lesson_detail, progress_summary)
- [x] Payment templates (checkout, success, cancelled)
- [x] Assistant templates (chat, chat_history)
- [x] Administration templates (dashboard, lesson_list, lesson_create, lesson_edit, user_list, user_detail, analytics)
- [x] Error templates (404, 500)
- [x] Email templates (password reset)

#### Models & Database
- [x] UserProfile with payment status, AI message tracking
- [x] Lesson model with types, status, AI context
- [x] LessonProgress for tracking user completion
- [x] Payment model with Stripe integration
- [x] ChatSession and ChatMessage for AI conversations
- [x] AIAssistantConfig for system settings
- [x] Auto-create UserProfile signal

#### Authentication & Authorization
- [x] Login form accepts both username and email
- [x] Superuser/staff full access to all features
- [x] AdminRequiredMixin checks is_superuser and is_staff
- [x] PaidUserRequiredMixin allows superusers access
- [x] Password reset via email (console backend in dev)

#### Responsive Design
- [x] All templates optimized for mobile and desktop
- [x] Mobile navigation menu
- [x] Responsive grids and layouts
- [x] Touch-friendly interface

### Recent Updates (April 27, 2026 — Franchise page: less text, more visuals + "Tu retorno" section removed)
1. **"Tu retorno con YoCode / Recupera tu inversión en menos de 12 meses." section removed** ([apps/landing/templates/landing/franchise.html](yocode/apps/landing/templates/landing/franchise.html)). Was 218 lines (lines 1198-1415 in the previous file): a dark `bg-slate-900` block containing 3 ROI scenario cards (Starter $50K / Profesional $250K / Empresarial $800K), a 4-tile KPI strip, a 3-year matricula growth chart and a "Solicitar modelo de ROI" CTA. Per the founders, that section duplicated argument already made by the existing pricing tiers and risked overpromising specific revenue numbers without controlled context. The page now flows directly from "Por qué funciona" to "Cómo adquirir la franquicia", which tightens the narrative.
2. **"El concepto" 6 cards: prose descriptions → icon-chip rows.** Each card had a 1-2 sentence description (`text-base md:text-lg text-slate-600 leading-relaxed`). Replaced with a `flex flex-wrap gap-2` row of 3 compact feature chips (`bg-slate-50 text-slate-700 px-3 py-1 rounded-md border border-slate-200` + green checkmark icon). The exact mapping:
   - **Card 1 (La plataforma completa)** chips: `Tu marca · Tu dominio · Django + Stripe`
   - **Card 2 (15 lecciones)** chips: `Python + IA · Proyectos reales · HTML creativo`
   - **Card 3 (Asistente Gemini)** chips: `Marca propia · Prompt editable · Límite por alumno`
   - **Card 4 (Stripe)** chips: `Multi-moneda · Pago único · Sin recurrente`
   - **Card 5 (Panel admin)** chips: `Estudiantes · Contenido · Analíticas`
   - **Card 6 (Soporte continuo)** keeps its existing 2×2 grid of "Patches críticos / Nuevas lecciones / Mejoras de IA / Backups diarios" chips; only the long preamble paragraph was tightened to "Mejoras publicadas en YoCode se propagan automáticamente."
3. **"Por qué funciona" 6 standard reason cards: prose descriptions → big stat chip + 1-line claim.** Each card now leads with a colored stat chip that delivers the key proof at a glance, then the prose is reduced to a single short claim:
   - **01 Costo marginal:** chip `≈0% costo extra` (green) → "Lecciones licenciadas sin límite. Margen casi total."
   - **02 La base técnica:** chip `10 apps modulares` (brand-blue) → "Arquitectura preparada para white-label."
   - **03 El tutor de IA:** chip `Premium incluido` (accent-orange) → "Asistente IA que la competencia cobra aparte."
   - **04 Mercado con hambre:** chip `Primera en LATAM` (emerald) → "Primera franquicia de educación IA en español."
   - **05 Ingresos recurrentes:** chip `MRR compuesto` (purple) → "Cuotas mensuales recurrentes, ingreso predecible."
   - **06 Suite de pruebas:** chip `211 pruebas` (green) → "Verde por cada commit. Cero riesgo en producción."
   The featured 7th card ("Múltiples líneas de monetización") is unchanged — it already uses an 8-tile chip grid which is the visual anchor of the section.
4. **"Para quién es" segment cards: prose sub-blocks → 2-column visual comparisons.** The existing "Argumento de precio" / "Nichos ejemplo" sub-blocks were prose paragraphs inside `bg-slate-50` cards. Replaced with side-by-side compare visuals:
   - **Card 1 (Capacitación Corporativa):** Antes `$50K MXN/año, 25 empleados` (slate) ↔ Con YoCode `$80-150K MXN, ilimitados` (green). Title shortened from "Departamentos de Capacitación Corporativa" → "Capacitación Corporativa".
   - **Card 2 (Universidades):** Construir desde cero `$500K-1M+ MXN` (slate) ↔ Licenciar YoCode `Fracción del costo` (green). Title shortened from "Universidades e Instituciones Educativas" → "Universidades e Instituciones".
   - **Card 3 (Industria):** Prose "Automatización de listados, programación de pacientes..." → 2×2 grid of vertical-icon chips: `Bienes raíces · Salud · Legal · Contabilidad`. Title shortened from "Empresas de Capacitación por Industria" → "Capacitación por Industria".
   - **Card 4 (Socios Regionales):** kept its existing 5-country TAM tile row (Colombia 50M+ / Argentina 45M+ / Chile 19M+ / Perú 33M+ / Brasil 210M+) — already visual.
   - **Card 5 (Sector público):** title shortened from "Programas de Gobierno y Organizaciones No Lucrativas" → "Programas de Gobierno y ONGs". Description trimmed from 2 sentences to 1: "Despliegue rápido para capacitación a gran escala. Cumple adquisición pública y auditoría de seguridad."
5. **Net effect on body text density.** The franchise page's body word count dropped meaningfully (the page now reads as a series of visual moments — icon, chip, stat, headline — rather than a stack of paragraphs). Mobile and desktop both benefit: pills/chips wrap cleanly, the from-to ROI visuals stay legible at all viewport widths because each side uses `text-center` with short single-line numerics.

### Recent Updates (April 27, 2026 — Curriculum closing statement: clean two-row layout with bigger pills)
1. **"Resultados que puedes usar en tu trabajo, tu negocio o tu vida personal." restructured as a clean two-row centered statement** ([apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html), curriculum section, just above the "Implementa soluciones con IA" CTA). The first iteration kept it as a single inline paragraph with chips wrapping into the surrounding text — but the line wrap on desktop produced an orphan "o" at the end of line 1 and pushed "tu vida personal" alone to line 2, which read awkwardly. New layout:
   - **Two stacked rows inside a `max-w-5xl mx-auto text-center` container.**
     - Row 1 — intro paragraph: `Resultados que puedes usar en` at `text-xl md:text-2xl lg:text-3xl font-semibold text-slate-700 leading-relaxed mb-4 md:mb-5`. Owns its own line with no chips inside, so it never wraps awkwardly.
     - Row 2 — pill row: `flex flex-wrap items-center justify-center gap-2 sm:gap-3` containing the three keyword chips with two `·` interpunct dividers (`text-lg md:text-xl text-slate-500 font-medium aria-hidden="true"`) between them.
   - **Pills sized up.** `px-3 py-1` → `px-4 py-2`, `gap-1.5` → `gap-2`, font size up to `text-lg md:text-xl` so the chips feel balanced against the larger intro line. Icons unchanged (`w-5 h-5 md:w-6 md:h-6`) but gained `flex-shrink-0` so they never compress in tight pill widths.
   - **Three keyword pills (unchanged from previous iteration, just enlarged):**
     - **"tu trabajo"** → `bg-brand-50 border-2 border-brand-200 text-brand-800` with a Heroicons v2 briefcase icon (`text-brand-700`).
     - **"tu negocio"** → `bg-accent-50 border-2 border-accent-200 text-accent-800` with a Heroicons v2 building-storefront icon (`text-accent-700`).
     - **"tu vida personal"** → `bg-green-50 border-2 border-green-200 text-green-800` with a Heroicons v2 heart icon (`text-green-700`).
   - **Trailing period removed** since the layout itself communicates closure — the intro plus the three centered pills read as a complete declarative statement without grammatical punctuation.
   - **Mobile behaviour:** the pill row uses `flex-wrap`, so on narrow viewports the three chips stack into 2-3 rows naturally. `justify-center` keeps them centered at every wrap level. Interpunct dividers stay between the chips and float to whichever row they connect, which reads OK because each pill is fully self-describing (every label includes "tu").
   - **No gradients** anywhere in the new block — every pill, divider and intro uses solid color tokens (verified by direct DOM scan).

### Recent Updates (April 27, 2026 — Heroicons v2 standardization across the entire site)
1. **Global stroke-width refinement to Heroicons v2's `1.5` standard.** A Python regex pass on three template files refined every `<path stroke-width="2">` inside `fill="none" stroke="currentColor"` SVGs to `stroke-width="1.5"`:
   - **[apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html)** — 26 paths refined.
   - **[apps/landing/templates/landing/franchise.html](yocode/apps/landing/templates/landing/franchise.html)** — 116 paths refined (on top of 11 already on v2 from the previous icon polish round). Total: 127 v2-style paths.
   - **[templates/base.html](yocode/templates/base.html)** — 21 paths refined (nav user-dropdown, footer "Recursos" links, mobile-menu items, message-toast icons, inactivity-warning modal). Important because base.html renders on every public page, so refining it here propagates the v2 look site-wide (login, register, FAQ, privacy, terms, dashboard, chat, etc.).
   - **Result:** zero `stroke-width="2"` paths remain in any of the three files; the rendered HTML for `/`, `/franquicia/`, `/preguntas-frecuentes/`, `/privacidad/`, `/terminos/` etc. all carry the same refined Heroicons v2 stroke weight.
   - **Why the regex was bounded by `fill="none" stroke="currentColor"` SVGs:** that is the Heroicons signature and ensures filled icons (amber star ratings, social-media glyphs, etc.) and other non-Heroicons SVGs don't get touched. The existing `stroke-width="2.5"` and `stroke-width="3"` on tiny check icons (in green-100 circles, 12-14px size) were also preserved on purpose since those need bolder strokes for legibility at very small sizes.
2. **Two cluttered "Cómo funciona" step icons replaced with cleaner Heroicons v2 paths** ([apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html)):
   - **Step 1 "Describe"** — was a basic v1 chat-bubble (`M21 15a2 2 0 0 1-2 2H7l-4 4V5...` + lines) → v2 `chat-bubble-left-right` outline (`M20.25 8.511c.884.284 1.5 1.128 1.5 2.097v4.286c0 1.136-.847 2.1-1.98 2.193...`). Reads more clearly as a two-sided conversation.
   - **Step 2 "La IA construye"** — was a custom brain/neural-network mash-up (`M12 2a3 3 0 0 1 3 3v1a3 3 0 0 1-3 3...` plus 3 stem paths) which looked busy and unrecognizable → v2 `cpu-chip` outline (`M8.25 3v1.5M4.5 8.25H3m18 0h-1.5...`). Conveys "computer/AI doing the work" much more obviously.
3. **Why this matters for mobile + desktop.** Heroicons v2 was specifically designed so its `stroke-width="1.5"` reads well at every size from 16px up. The previous v1 `stroke-width="2"` looked heavy at large sizes (24-32px hero icons) and inconsistent next to the `stroke-width="1.5"` icons I had added in earlier polish rounds. Standardizing to 1.5 site-wide eliminates that mismatch and makes the iconography feel like a single coherent system on phones, tablets and desktops alike.
4. **No layout changes.** Every icon stays inside its existing container (`w-14 h-14 bg-brand-100 rounded-xl`, `w-12 h-12 bg-brand-100 rounded-lg`, etc.); only the path stroke weight changed (plus the two specific path replacements in §2). Spacing, alignment and per-section visual rhythm are preserved.

### Recent Updates (April 27, 2026 — Index spacing/copy cleanup + franchise icon polish + summary card mimic)
1. **Pricing section padding tightened** ([apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html), `#precio`). Removed the secondary subtitle "Precio simple, sin sorpresas. Sin suscripción mensual." and reduced the spacer from `mb-16` to `mb-8 md:mb-10` so the H2 ("Un solo pago. Acceso de por vida.") sits closer to the price card. Also removed the now-redundant `mb-4` from the H2.
2. **Three section subtitles removed** to tighten the page rhythm:
   - **Cómo funciona** — removed "Tú describes la idea. La IA escribe el código. Tú la usas." Spacer adjusted from `mb-12 md:mb-16` to `mb-10 md:mb-12`.
   - **Plataforma en crecimiento** — removed "YoCode sigue creciendo con nuevas lecciones, proyectos y herramientas..." paragraph. H2 leading-tight kept; spacer `mb-10 md:mb-12` → `mb-8 md:mb-10`. Also removed the `mb-5` between H2 and the (now removed) p.
   - **Testimonios** — removed "Historias reales de personas que llegaron sin experiencia técnica..." Spacer `mb-12` → `mb-8 md:mb-10`. Also removed `mb-4` from H2 since it no longer needs to space a paragraph below it.
   Mobile and desktop both benefit: each section header is shorter and less wordy, headlines reach their cards faster.
3. **"Solo describe lo que quieres y la IA lo construye" card rebuilt to mimic the "TUS IDEAS HECHAS REALIDAD CON IA" two-column gradient card** in [apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html). The previous design was a simple `bg-gradient-to-br from-brand-500/15 via-accent-500/15 to-green-500/15` centered headline-takeaway box with two pill badges. New design adopts the exact same frame as TUS IDEAS:
   - **Outer container:** `bg-gradient-to-r from-accent-500/10 to-brand-500/10 rounded-2xl sm:rounded-3xl p-5 sm:p-8 md:p-12 border border-white/10 backdrop-blur-sm` (same as TUS IDEAS).
   - **Two-column flex layout:** `flex flex-col lg:flex-row items-start lg:items-center gap-6 lg:gap-8`.
   - **Left column:** White inline pill ("Solo describe lo que quieres y la IA lo construye") with lightning icon + 3-row feature list with accent-colored circle-checkmarks (Cualquier idea funciona / Minutos, no semanas / Sin saber programar) — matches the bullet pattern of TUS IDEAS.
   - **Right column:** Solid accent-gradient summary card (`bg-gradient-to-br from-accent-500 to-accent-600 rounded-2xl shadow-2xl shadow-accent-500/30`) containing "EL PROCESO" label, big "3" hero numeral, "pasos simples" subline, and a 3-row 1/2/3-numbered bullet list (Describe tu idea / La IA construye / Tú la usas). This mirrors the right-column pricing card in TUS IDEAS while staying topical to the 3-step flow.
4. **Franchise hero "Respuesta directa de los fundadores en menos de 48 horas hábiles." line removed** ([apps/landing/templates/landing/franchise.html](yocode/apps/landing/templates/landing/franchise.html)). The CTA buttons row now closes the hero copy block directly. Margin between the buttons row and the 4-tile stats grid below was also reduced from `mt-12 md:mt-16` to `mt-10 md:mt-14` so the visual flow stays compact after the line removal.
5. **Franchise major card icons upgraded to a polished Heroicons v2-style set** ([apps/landing/templates/landing/franchise.html](yocode/apps/landing/templates/landing/franchise.html)). The previous icons were Heroicons v1 outline paths with `stroke-width="2"` and varying detail levels. Replaced 11 of the most prominent card icons with v2 paths using `stroke-width="1.5"` for a more refined, modern look:
   - **El concepto (6 cards)**: home/tower → computer-desktop · books → open-book v2 · chat-dots → sparkles · credit-card v1 → credit-card v2 · cog (busy gear with cog teeth) → adjustments-horizontal · no-signal/broadcast → check-badge.
   - **Para quién es (5 segment cards)**: building-office v1 → building-office-2 v2 · academic-cap v1 → academic-cap v2 · person+minus (cluttered) → briefcase · globe-alt v1 → globe-americas · government-columns → building-library v2.
   - **Stroke style standardized:** all 11 upgraded icons now use `stroke-width="1.5"` (Heroicons v2 default) instead of the previous v1 `stroke-width="2"`, giving the entire franchise page a more refined, consultant-grade visual feel.
   - **No layout changes:** every icon stays inside its existing `w-14 h-14 bg-brand-100 rounded-xl` (or accent-tinted variant) container so the spacing, alignment and per-section visual rhythm are identical to before.

### Recent Updates (April 27, 2026 — Index franchise banner copy + franchise "Para quién es" + pricing tiers in index style)
1. **Index.html franchise banner description visually enhanced** ([apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html)). Goal: make the corporate offer text more attractive without breaking the existing light banner aesthetic. Changes inside the banner content column:
   - **Description sized up.** `text-base md:text-lg text-slate-600` → `text-lg md:text-xl text-slate-600 leading-relaxed mb-5` so the sales pitch reads at body-large size per §4.2 of the design rules.
   - **Layered emphasis** on the description. The trio "tu propia marca, dominio y moneda" is wrapped in `<strong class="text-brand-700 font-semibold">` (brand-blue, the page's institutional accent), and the closing line "tu infraestructura educativa con una Franquicia Digital Personalizada" gets `<strong class="text-slate-900 font-bold">` so it lands as the second emphasis beat after the trio.
   - **NEW feature chip row** under the paragraph. Four `bg-white rounded-full border border-slate-200 shadow-sm` pills (Tu marca / Tu dominio / Tu moneda / Listo en 6 semanas), each with a small green check SVG. Visually summarizes the four buyer guarantees in one scannable row, follows §11.1 trust-badge pattern.
2. **Franchise "Para quién es" section polished for both desktop and mobile** ([apps/landing/templates/landing/franchise.html](yocode/apps/landing/templates/landing/franchise.html)). The 5 segment cards already had icons and watermark numbers; this pass added:
   - **Bigger watermark numbers** absolutely positioned in the top-right corner: `text-2xl text-slate-200` → `absolute top-4 right-5 text-5xl md:text-6xl font-bold text-slate-100 leading-none select-none pointer-events-none`. Each card got `relative overflow-hidden` and the inner content got `relative z-10` so the watermark sits behind the content. Lighter (`slate-100` not `slate-200`) so it reads as a wallpaper element, not a competing label.
   - **Color-coded audience tags** matching segment theme. Was uniform `bg-slate-100`. Now: corporate = brand-50/700, university = accent-50/700, industry = purple-50/700, regional = emerald-50/700, government feature card keeps `bg-white/10`. Each tag gained a small left-side icon for visual reinforcement.
   - **Card 4 (Socios Regionales) widened.** Was `md:col-span-2 lg:col-span-2`, leaving an empty column on lg. Now `md:col-span-2 lg:col-span-3` so it spans the full row, giving the 5-tile country grid (`Colombia 50M+ / Argentina 45M+ / Chile 19M+ / Perú 33M+ / Brasil 210M+`) more horizontal room. Country tiles upgraded from flat `bg-slate-50` to `bg-gradient-to-br from-slate-50 to-white` with `text-brand-700 font-semibold` population numbers and `hover:border-brand-300` interaction. New audience tag for this card reads "Latinoamérica · 357M habitantes" (sum of the five populations) so the TAM is immediately legible without scanning the tiles.
   - **Card 5 (Sector público) hardened.** Watermark `05` added in `text-slate-700/50` so it works on the dark surface. Ribbon repositioned to avoid overlap with the watermark (`right-24 md:right-28` instead of `right-6`). Inner content wrapped in `relative z-10`. Three institutional partner tiles (STPS / CONOCER / Programas estatales) gained `hover:bg-white/10` micro-interaction.
3. **Franchise pricing tiers rebuilt to match index.html pricing card style.** Was a 3-card row using `rounded-md border` cards with `bg-brand-700` ribbon header bar on the popular tier and arrow-bullet feature lists. The index pricing card pattern is more visual: `rounded-3xl shadow-2xl border-2 border-brand-500`, top-right corner ribbon, big `text-5xl md:text-6xl` numeric, green-circle checkmark feature list, and an accent-orange gradient CTA. Applied to all three tiers:
   - **Starter (left).** `bg-white rounded-3xl shadow-xl border border-slate-200 p-7 md:p-8 flex flex-col`. Center-aligned tier name + description + green margin pill. Big price `$5,000 USD` + "+ $500 USD/mes" secondary line. Seven feature rows each with `w-6 h-6 bg-green-100 rounded-full` checkmark. CTA: full-width `bg-slate-900 hover:bg-slate-800` with `rounded-xl py-4 font-bold text-lg md:text-xl shadow-lg hover:scale-[1.02]`.
   - **Profesional (center, FEATURED).** `bg-white rounded-3xl shadow-2xl border-2 border-brand-500` exactly matching the index pricing card frame. Top-right corner `MÁS SOLICITADO` ribbon (`absolute top-0 right-0 bg-accent-500 text-white px-4 py-1 rounded-bl-xl`) — same shape as the index "OFERTA ESPECIAL" ribbon. Six feature rows. CTA: same accent gradient `from-accent-500 to-accent-600` with `pulse-glow` animation copied from the index Primary CTA so it reads as the recommended action.
   - **Empresarial (right).** Inverted dark variant: `bg-slate-900 text-white rounded-3xl shadow-xl border border-slate-800`. Big price in white. Green checkmark circles use `bg-green-500/20 border-green-500/30` for the dark surface. Seven features. CTA: white `bg-white text-slate-900 hover:bg-slate-100` so it visually inverts the Starter button.
   - **Container changes.** Grid widened to `gap-6 md:gap-8 max-w-6xl mx-auto` so the three cards have more breathing room. Footnote "Todos los precios en dólares estadounidenses" gained an inline padlock SVG to match the index "Pago seguro con Stripe" footer treatment.
4. **Cleanup.** Two HTML comments on index.html that contained em dashes (`/* "Cómo funciona" — visual enhancements */` and `<!-- Franchise Banner — light B2B CTA strip... -->`) were rewritten without the em dash. The em dashes were not user-visible, but the existing regression test `test_franchise_page_has_no_em_dashes` flags any em dash anywhere in the rendered HTML so they had to go.

### Recent Updates (April 26, 2026 — Franchise page: client-perspective ROI projection + comparison-style Complementos pricing)
1. **"Proyección financiera" rebuilt as a client-facing ROI sales tool** ([apps/landing/templates/landing/franchise.html](yocode/apps/landing/templates/landing/franchise.html)). The previous version showed YoCode's internal franchise pipeline (cohorts of 13/35/70 partners producing $230K → $530K → $980K of YoCode revenue). The founders flagged that this is internal data that doesn't belong on a sales page — the client looking at the page wants to know *what they earn*, not *what we earn from them*. Section retitled and rewritten:
   - **Eyebrow:** "Proyección financiera" → "Tu retorno con YoCode" (accent-orange pill stays).
   - **H2:** "De $230K a $980K en tres años" → "Recupera tu inversión en menos de 12 meses".
   - **Lead paragraph:** rewritten to frame the three cards as Year 1 operating scenarios per licensing tier, basing numbers on conservative LATAM market pricing for AI/automation courses.
   - **3 scenario cards** replace the 3 cohort cards. Each shows: tier label (Escenario Starter / Profesional / Empresarial), big revenue headline ($50K / $250K / $800K USD), CSS progress bar visualising relative scale, student-count assumption ("250 × $200 ticket" / "1,000 × $250" / "4,000 × $200"), then a 4-row breakdown: license cost (Año 1) · break-even alumnos · ganancia neta · **ROI Año 1** highlighted in green (4.5x / 8.5x / 12.3x). The middle Profesional card carries a "Más popular" star ribbon in `bg-brand-600` and a `border-2 border-brand-500/60` outline so the recommended scenario anchors the row.
   - **4 KPI tiles** below were reframed for a buyer's perspective: Recuperación 3-6 meses (was: ARR Año 3 $830K) · Margen por estudiante 75-85% (was: Margen bruto 92-96%) · Crecimiento Año 1 a 3 = 3-5x (was: Punto de equilibrio 3-4 ventas) · SLA de uptime 100% (was: CAPEX inicial $13-19K). Each tile keeps the §8.2 small-icon-container pattern.
   - **2-column callout footer** replaces the single "Potencial combinado $8M-$15M+ MXN" strip. Left card (`lg:col-span-2`) shows a 3-year matricula growth chart for a Profesional-tier example: Año 1 = 1,000 students, Año 2 = 2,500, Año 3 = 5,000+, with the Año-3 tile highlighted in `border-accent-500/40`. Right card has a "Modelo personalizado" CTA (`Solicitar modelo de ROI` mailto with pre-filled subject) inviting clients to share their own ticket and target so we can build a personalised projection.
   - **Disclaimer** added at the bottom in `text-slate-500`: "Las cifras anteriores son escenarios ilustrativos en USD basados en precios de mercado..."
2. **"Complementos" converted from data table to comparison cards with reduced prices.** The previous design was a 7-row USD price table. Now it's a `grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5` grid of 7 comparison cards, each card showing:
   - Topic icon in `bg-brand-100 rounded-xl` (book / globe / lightning / clipboard / refresh / users / shield)
   - **Discount badge** top-right (green, `-XX%`) showing how much the client saves vs market rate
   - Service title + one-line description
   - **Two-row price layout** in the bottom: "YoCode" + new price (large, bold) and "Mercado" + market-rate range with `<span class="line-through">` strikethrough
   - One-line note explaining the comparison ("vs. desarrollador instruccional freelance", "vs. agencia de traducción", etc.)
   - **All 7 prices reduced** (5-25% off):
     - Lección personalizada: $2,000 → **$1,500** (vs $5,000-8,000 mercado, -70%)
     - Traducción: $3,000 → **$2,500** (vs $5,000-7,000, -55%)
     - Entrenamiento IA: $1,500 → **$1,200** (vs $3,500-5,000, -70%)
     - Quiz: $500 → **$400** (vs $1,000-1,500, -65%)
     - Actualizaciones anuales: $5,000 → **$4,000** (vs $15,000-20,000, -75%)
     - Capacitación presencial: $2,000 → **$1,500** (vs $3,000-3,500, -50%)
     - Diseño certificado: $500 → **$400** (vs $1,000-1,500, -65%)
   - H2 retitled "Servicios opcionales con precio fijo" → "Servicios opcionales que ahorran 50-75% vs contratar a tu propio equipo".
   - **Bottom callout strip** in `bg-slate-900 text-white` summarising "Hasta 75% menos que contratar a tu propio equipo o agencia" with a "Cotizar paquete" accent-orange CTA. Frames the savings as a single-contract advantage (no admin overhead, no labour benefits, no vendor management).
3. **Why this matters for the franchise sales context.** The page is now consistently written from the buyer's POV: hero positions the offer, El concepto explains what's licensed, Personalización shows what's customisable, Para quién es maps the segments, Paquetes prices the licence, Complementos shows extra services and their savings, Por qué funciona explains margins for the client's business, **Tu retorno** quantifies their first-year payback**, **Cómo adquirir** shows the 4-step buying path, contact CTA closes. Zero references to YoCode's own franchise pipeline remain on the page — every number now describes what the buyer can earn or save.

### Recent Updates (April 26, 2026 — Franchise page: less text, more visuals, investor-grade financial section added)
1. **Hero gained an investor-thesis chip row** ([apps/landing/templates/landing/franchise.html](yocode/apps/landing/templates/landing/franchise.html)). The "Para empresas y socios" eyebrow now sits in a flex row alongside two new chips: a green "Lista para producción" status with pulsing dot, and an accent-orange "92-96% margen bruto" pill with a trending-up icon. Three glances communicate (a) audience, (b) traction, (c) unit economics — the three things an investor scans for in the first 5 seconds. Hero subtext was tightened from 56 words to 28 words. Stats tiles got small accent icons in the top-right corner (book / shield / grid / lightning) so each KPI is visually anchored.
2. **Personalización section rebuilt as compact icon-chip grids.** The previous design had two cards each containing 6-8 divided rows (`<div class="px-6 py-4">` blocks with title + paragraph). On a long page that section read like a dense legal table. Replaced with a 2-column responsive grid of **14 icon-chip rows total** (`grid-cols-1 sm:grid-cols-2 gap-3` per card, each chip is `flex items-center gap-3 bg-slate-50 border border-slate-200 rounded-md px-3 py-2.5` with a topic-specific SVG and a single-line label). Card headers gained an accent-color icon container next to the H3 plus a sub-label clarifying the count (`8 dimensiones, configuradas para tu marca` / `6 capas de infraestructura, mantenidas por nosotros`). Section text mass dropped roughly 60% while keeping every original concept visible.
3. **Pricing tiers gained margin badges and per-client ARR.** Each of the three tier cards now shows `~92% margen` / `~95% margen` / `~96% margen` as a green pill in the same row as the "Nivel 1/2/3" label, and a "$6,000 / $14,400 / $30,000 ARR por cliente" line below the monthly fee. This converts the cards from a feature comparison into a unit-economics dashboard — exactly what an investor needs to project run-rate from a deal.
4. **NEW section: "Proyección financiera / De $230K a $980K en tres años"** inserted between "Por qué funciona" and "Cómo adquirir la franquicia". This is the financial-pitch slide the page was missing. Stack:
   - **Background:** solid `bg-slate-900` with subtle decorative blurs (`bg-brand-500/5` top-right and `bg-accent-500/5` bottom-left), positioned `pointer-events-none`. Acts as a strong visual divider between two light sections and primes the eye for "investor pitch" mode.
   - **Header:** accent-orange pill badge `bg-accent-500/15 text-accent-300 border border-accent-500/30` with a trending-up icon, plus the H2 stating the 3-year revenue arc and a one-line subtitle citing the 13/35/70 cumulative client cohorts.
   - **3 year cards** in a `grid-cols-1 md:grid-cols-3 gap-6` layout. Y1 and Y2 are standard `bg-slate-800 border-slate-700` dark cards. Y3 has a `border-2 border-accent-500/50` outline plus an "Objetivo" ribbon at the top-left in solid `bg-accent-500`, signalling it as the goal year. Each card contains: cohort tag (e.g. "13 clientes"), large `$XXXK USD` headline, a CSS-only progress bar (`width: 23%/54%/100%`) showing relative scale, and a 3-row breakdown (Instalación / Recurrente / Complementos) with right-aligned dollar amounts.
   - **4-tile KPI strip** below the year cards (`grid-cols-2 lg:grid-cols-4 gap-4`): ARR Año 3 ($830K) / Margen bruto (92-96%) / Punto de equilibrio (3-4 ventas) / CAPEX inicial ($13-19K). Each tile has a small color-coded icon container (brand-blue / green / accent-orange / brand-blue) and a one-line caption.
   - **Bottom callout strip:** a wide `bg-slate-800` card with the headline "Potencial combinado Año 1: $8M – $15M+ MXN" plus an accent-orange CTA `Solicitar modelo completo` linking to a pre-filled mailto. Reinforces that the franchise model is one of eight parallel revenue lines (data sourced from Brand_Franchise_Esp.md §"Resumen de Ingresos: Todas las Líneas de Negocio").
5. **Section header consistency pass.** Three section headers that were still using the early `<p class="text-base font-semibold tracking-wider uppercase text-brand-700">` plain-text pattern (Paquetes de licenciamiento, Complementos, Cómo adquirir la franquicia) were upgraded to the same §5.3 `bg-brand-100 text-brand-700 border-brand-200 rounded-full` pill badge with a topic-specific icon (cube stack / plus / clipboard-check) used by the rest of the page. All eight major sections (Hero, El concepto, Personalización, Para quién es, Paquetes, Complementos, Por qué funciona, Proyección financiera, Cómo adquirir) now share the same eyebrow visual system, giving the page a unified pitch-deck rhythm when read top-to-bottom.

### Recent Updates (April 26, 2026 — Franchise page upgraded for investor-grade pitch: matching design language across "El concepto" and "Para quién es")
1. **"El concepto / Vendemos una plataforma completa, no una plantilla" upgraded to match the "Siete razones" pattern** ([apps/landing/templates/landing/franchise.html](yocode/apps/landing/templates/landing/franchise.html)). Goal: visually unify the section with the rest of the page and read more institutional for investment-banking readers. Specific changes:
   - **Header.** Plain `text-base ... uppercase` eyebrow → §5.3 brand-100 pill badge with a stack/tower icon. Lead paragraph slightly tightened to set up "six components" instead of the original "five".
   - **Card grid.** Six cards keep the `md:grid-cols-2 lg:grid-cols-3` layout. Each card now follows the §8.2 light-icon-container pattern at the larger 14×14 size: `w-14 h-14 bg-brand-100 rounded-xl shadow-sm` with a topic-specific `w-7 h-7 text-brand-700` SVG (home, books, chat, credit-card, gear, broadcast). Watermarked `text-2xl font-bold text-slate-200` number badge sits in the top-right corner. `hover:border-brand-300 hover:shadow-lg transition-all` adds the same subtle interactivity as the Por-qué-funciona grid.
   - **Card 06 ("Soporte continuo") rebuilt as a featured slate-900 card.** Same dark-card pattern as the "Razón clave" card from the Por-qué-funciona section: `absolute top-6 right-6` ribbon (a brand-300 "Sin costo extra" tag with a shield-check icon), `bg-brand-500/20 border-brand-500/30` icon container, and an inline 2×2 chip grid showing the four maintenance categories (Patches críticos, Nuevas lecciones, Mejoras de IA, Backups diarios). Each chip is a glass-morphism `bg-white/5 border-white/10 rounded-md` with a green checkmark — the same pattern as the eight monetisation tags on the featured Por-qué-funciona card. This makes the "Soporte" card explicitly read as a benefit (not just a sixth bullet point).
   - **New tech-stack strip below the grid.** A `grid-cols-2 md:grid-cols-4` row of four tiles below the 6-card grid: Django 6.x · PostgreSQL 14+ · Stripe Checkout · Google Gemini, each in a `bg-slate-50 border-slate-200 rounded-md` chip with a small icon-on-white `bg-white border-slate-200` square. Reinforces "plataforma completa" with a hard data callout right after the cards — speaks the language of a CTO due-diligence reader.
2. **"Para quién es / Cinco segmentos donde la plataforma genera retorno medible" upgraded to match the same pattern.** Goal: present the segment market in a format that surfaces TAM signals and reads like a segmentation slide:
   - **Header.** Same brand-100 pill badge treatment, with a users-group icon.
   - **Card grid.** Switched from `md:grid-cols-2` to `md:grid-cols-2 lg:grid-cols-3` for a tighter, more product-page rhythm. Each segment card now uses the same `w-14 h-14` icon, watermarked number badge top-right, and hover lift as the Por-qué-funciona / El-concepto grids. The audience tag pill (e.g. "200+ empleados", "Educación superior") moved out of the right-rail to a labelled chip below the icon row to give the H3 more horizontal room. Argument-of-price / Nichos-ejemplo sub-blocks kept and lightly retuned (key prices wrapped in `<strong class="text-slate-900 font-semibold">` for skim emphasis).
   - **Card 04 ("Socios Regionales") gained a TAM data row.** Inside the existing card, between the description and the "División clara" sub-block, added a `grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-2` row of five country tiles (Colombia 50M+ · Argentina 45M+ · Chile 19M+ · Perú 33M+ · Brasil 210M+) in `bg-slate-50 border-slate-200 rounded-md` chips. Same layout as the addressable-market slides used in pitch decks. Card spans `md:col-span-2 lg:col-span-2` to fit the wider TAM strip.
   - **Card 05 ("Sector público") rebuilt as a second featured slate-900 card.** Spans `md:col-span-2 lg:col-span-3` (full width on the bottom row). Has an "Sector estratégico" accent-orange ribbon top-right with a lightning bolt, an accent-orange icon container, and a `grid-cols-1 sm:grid-cols-3` row of three institutional partner chips (STPS · CONOCER · Programas estatales) — each rendered as a labelled `bg-white/5 border-white/10` tile with the agency name in white plus a slate-400 sub-label clarifying its mandate. Reads like a "current relationships" panel that signals the franchise can already serve the public sector.
3. **Why this works for the pitch context.** All hover effects use the same `hover:border-brand-300 hover:shadow-lg` (subtle, no scale) instead of the consumer-page `hover:scale-105`. Section backgrounds keep the alternating white / slate-50 / white / slate-50 / white / slate-50 / white rhythm that already runs through the page. Two featured dark cards (Soporte, Sector público) are now **deliberately echoed** by the "Razón clave" featured card in the Por-qué-funciona section, so the page has three dark callout moments at consistent visual weight — exactly the kind of layered hierarchy that lets a reader skim a long sales doc and still pick up the headline argument.
4. **Counts after the change** (verified via smoke test): 0 em dashes site-wide, 15 `w-14 h-14 bg-brand-100 rounded-xl` icon containers (5 + 4 standard + 6 from Por-qué-funciona), 15 `hover:border-brand-300 hover:shadow-lg` cards, 15 watermarked number badges, 3 brand-100 pill badges (one per major section header), 3 dark-feature accent-ribbon cards (Razón clave, Sin costo extra, Sector estratégico).

### Recent Updates (April 26, 2026 — Franchise page visual overhaul: icons, pill nav buttons, no em dashes, featured "Razón clave" card)
1. **Both "Volver al inicio" nav links converted to accent-orange pill CTAs** ([apps/landing/templates/landing/franchise.html](yocode/apps/landing/templates/landing/franchise.html)) so they match the FAQ-page pattern and design rules §6.1: `bg-gradient-to-r from-accent-500 to-accent-600 hover:from-accent-600 hover:to-accent-700 text-white rounded-full font-semibold` with `shadow-lg shadow-accent-500/30 hover:scale-105` and a `group-hover:-translate-x-1` arrow micro-interaction. Top button uses `px-5 py-2.5 mb-8 text-base md:text-lg` (subordinate to the H1 below it); footer button uses `px-6 py-3` so it stands as the page's final CTA.
2. **All 22 em dashes (U+2014) removed.** The founders flagged em dashes as visually distracting on the B2B sales page. Each instance was reviewed and replaced with the contextually correct punctuation:
   - **Title bar separator** "Para Empresas y Socios — Licenciamiento" → "Para Empresas y Socios · Licenciamiento" (interpunct).
   - **List introducers** like "...con tu paleta de colores y tu moneda — sin que tu equipo..." → period + capital ("...y tu moneda. Sin que tu equipo...").
   - **Apposition/parenthetical** "Construida — accidentalmente — para white-labeling" → "Construida, casi por accidente, para white-labeling".
   - **Examples after a noun phrase** ("...automatización con IA — banca, manufactura, retail...") → colon ("...con IA: banca, manufactura, retail...").
   - **Eyebrow numbers** in El concepto cards "01 — Plataforma" were dropped entirely (superseded by the new icon + numeric badge layout described next).
   New regression test `test_franchise_page_has_no_em_dashes` in [apps/landing/tests.py](yocode/apps/landing/tests.py) asserts `—` is absent from the rendered franchise page so the rule cannot drift.
3. **Iconography added across every content section** to replace text density with visual cues, using the §8.2 light-icon-container pattern (`w-12 h-12 bg-brand-100 rounded-xl` + `w-6 h-6 text-brand-700` SVG):
   - **El concepto** (6 cards): each card now opens with an icon (home/building, books, chat, credit-card, gear, support-radio) plus a small numeric tag (01–06). Card 06 keeps its inverted slate-900 treatment with a `bg-brand-500/20` accent container.
   - **Para quién es** (5 segment cards): icon container added to the left of the segment label (building, graduation cap, briefcase-with-people, globe, government columns). Audience tag pill stays on the right of the row. The "Argumento de precio / Nichos ejemplo / División clara" sub-block heading gained a small inline icon for scannability.
   - **Cómo adquirir la franquicia** (4 process steps): each step now shows a step-specific icon (video call, document, contract pen, rocket launch) above its `Paso 0X · Día/Semana N-N` eyebrow. The trailing CTA arrow inherits the same `group-hover:translate-x-1` animation.
4. **"Por qué funciona / Siete razones" section overhauled** as the visual centerpiece per the user's explicit instruction. Changes:
   - **Section header upgrade.** Plain uppercase eyebrow text → §5.1 brand-100 pill badge with a lightning-bolt icon, plus a new lead paragraph that frames the seven reasons before the cards.
   - **Card layout.** Was `md:grid-cols-2`; now `md:grid-cols-2 lg:grid-cols-3` so the first six reasons appear in 6 cells on desktop, leaving the 7th card (with `lg:col-span-3 md:col-span-2`) to anchor the section as a featured summary.
   - **Per-card visual rhythm.** Each of the 6 standard cards now has a `w-14 h-14 bg-brand-100 rounded-xl shadow-sm` icon container with a topic-specific SVG (trending-up, check, sparkle, sparkle, refresh, shield-check) and a watermarked `text-2xl font-bold text-slate-200` number badge in the top-right. Card hover gets `hover:border-brand-300 hover:shadow-lg transition-all` so the grid feels alive without being noisy.
   - **Featured 7th card.** "Múltiples líneas de monetización para el socio" was a flat md:col-span-2 white card; it is now a slate-900 dark feature card with a "Razón clave" accent-500 ribbon (top-right corner) containing a play-icon, a bigger H3 (`text-2xl md:text-3xl`), and a 1×4 / 4×1 responsive `grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3` of all eight monetization tiles (Ventas directas, Corporativo B2B, Licencia de contenido, IA como SaaS, Certificaciones, Consultoría, Programa de afiliados, Bootcamps en vivo) — each rendered as a glass-morphism `bg-white/5 border border-white/10 rounded-md` chip with a green check icon. This converts a long sentence into eight scannable visual badges, which is the strongest persuasion element on the page for sophisticated investors.

### Recent Updates (April 26, 2026 — Franchise page comment-leak fix + responsive polish + new regression test)
1. **Bug fix: multi-line template comments leaking as visible text on `/franquicia/`.** The franchise template ([apps/landing/templates/landing/franchise.html](yocode/apps/landing/templates/landing/franchise.html)) had been authored with Jinja2-style `{# ===... ===  #}` block dividers above each section to make the source readable. Django's template engine only supports `{# ... #}` for **single-line** comments — when a `{#` opens but `#}` doesn't appear before the next newline, the engine treats the whole thing as literal text and the markers render to the user. The result on screen was banners like `========= HERO — solid slate-900, no gradient, institutional posture ========= #}` appearing across the page, breaking the visual design. Fix: stripped all 10 multi-line block dividers and 5 single-line section labels via a Python regex pass on the file. Section H2 headings already announce each block, so the comments were noise — per the project's "default to no comments" convention, none were re-added.
2. **Mobile/desktop responsive polish on pricing tier price numbers.** Added `whitespace-nowrap` to all six `text-4xl md:text-5xl` install-fee headlines (`$5,000 USD`, `$15,000 USD`, `$35,000 USD`) and `text-2xl md:text-3xl` monthly-fee headlines (`$500 USD/mes`, `$1,200 USD/mes`, `$2,500 USD/mes`) inside the three pricing cards. Without this, on the `lg` breakpoint where the cards transition to a 3-column grid (≈ 320 px content width per card), the `$` and currency suffix could break onto a second line and split the price visually. The other responsive patterns on the page were already correct: hero CTA row stacks `flex-col sm:flex-row`, segment cards `grid-cols-1 md:grid-cols-2` with the 5th card spanning both columns at md+, process steps in a 2×2 grid at md+, add-ons table inside `overflow-x-auto` so it scrolls cleanly on phones.
3. **New regression test prevents this bug class from recurring** ([apps/landing/tests.py](yocode/apps/landing/tests.py) — `PublicPageURLReverseTest.test_no_unrendered_template_syntax_leaks`). For each of the 5 public landing URL names (`index`, `privacy`, `terms`, `faq`, `franchise`) the test renders the page and asserts the response body contains zero `{#`, `#}`, `{% ` or `{{ ` literal tokens. Verified the test catches the original bug by re-introducing a multi-line `{# ... #}` divider into franchise.html and observing the test fail with the message `Leaked template comment in landing:franchise`; once the file was restored the test passes again. Test suite total: **216 tests** (was 211 before the franchise sales site, +5 from `PublicPageURLReverseTest` covering URL reverse + comment-leak coverage).

### Recent Updates (April 26, 2026 — Franchise banner switched to light variant with brand-blue CTA)
1. **Index.html franchise banner converted from dark to light** ([apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html)). The previous strip used `bg-slate-900 border-t border-slate-800` with brand-300 eyebrow text and a white outline CTA, which read as a continuation of the dark "Proof of Concept" section above it and lost prominence next to the orange consumer hero. The light variant lifts the section away from that block and lets the franchise CTA breathe. Specific changes (mapped 1:1 to design rules):
   - **Section bg:** `bg-slate-900 border-t border-slate-800` → `bg-slate-50 border-y border-slate-200`. Bracketing the section with top + bottom borders gives it a clear edge against neighbouring sections without needing a heavy color treatment.
   - **Icon container:** dark `bg-slate-800 border border-slate-700` (12-14 size) → light `bg-brand-100 rounded-xl shadow-sm` (14-16 size) with a `text-brand-600` building SVG. Matches §8.2 ("Icon Container — Light Background").
   - **Eyebrow label:** plain uppercase `text-brand-300` text → §5.3 light status badge: `bg-brand-100 text-brand-700 text-base font-bold px-4 py-1.5 rounded-full border border-brand-200`. Reads as a proper section badge instead of a caption.
   - **Headline:** `text-white text-xl md:text-2xl lg:text-3xl` → `text-slate-900 text-2xl md:text-3xl lg:text-4xl`. The closing phrase "**aliado regional?**" now uses the brand gradient text per §4.5: `bg-gradient-to-r from-brand-500 to-brand-700 bg-clip-text text-transparent` — the brand variant rather than accent-orange so it complements the blue CTA instead of competing with it.
   - **Body copy:** `text-slate-300` → `text-slate-600`, with the bold-emphasised phrase recoloured `text-white font-semibold` → `text-slate-900 font-semibold` to keep the inline emphasis pattern but on a light surface.
   - **CTA button:** white outline → §6.3 Solid Brand Button: `bg-brand-600 hover:bg-brand-700 text-white font-bold text-base md:text-lg px-7 py-4 rounded-xl shadow-lg shadow-brand-600/30 hover:shadow-xl hover:shadow-brand-600/40 hover:scale-105`. Adds the §13.1 brand-shadow ramp and §12.2 hover-scale. The arrow SVG sits inside a `group` and gets `group-hover:translate-x-1 transition-transform` per §12.3 for the standard CTA arrow micro-interaction. Border-radius bumped from `rounded-md` (institutional) to `rounded-xl` (consumer landing convention) to match the rest of index.html.
   - **Mobile behaviour preserved:** outer flex still stacks `flex-col lg:flex-row`, the icon container stays hidden below `sm:` (avoiding cramped rendering on phones), and the CTA goes `w-full sm:w-auto` so it fills the column on mobile.

### Recent Updates (April 26, 2026 — Franchise / White-Label sales site for B2B decision-makers)
1. **New public franchise sales page launched at `/franquicia/`** — a standalone B2B sales site targeted at corporate training departments, universities, vertical training companies, regional partners and government/NGO programs. Frontend-only for now; the page does not yet wire into a backend lead-capture flow (per user instruction to focus on design first). Stack:
   - **View** ([apps/landing/views.py](yocode/apps/landing/views.py)) — added `class FranchiseView(TemplateView)` with `template_name = 'landing/franchise.html'`. Public, no auth required — like `PrivacyView`/`TermsView`/`FAQView`.
   - **URL** ([apps/landing/urls.py](yocode/apps/landing/urls.py)) — registered `path('franquicia/', views.FranchiseView.as_view(), name='franchise')` under the `landing` namespace. Slug `franquicia` chosen to match the Spanish-Mexico copy convention used elsewhere (`privacidad`, `terminos`, `preguntas-frecuentes`).
   - **Template** ([apps/landing/templates/landing/franchise.html](yocode/apps/landing/templates/landing/franchise.html)) — extends `base.html`, full-bleed sections, **zero gradient classes anywhere in the template** (per user instruction "Do not use any gradient color on the franchise site"). Solid `bg-slate-900` for hero/contact-CTA + small footer strip, solid `bg-white` for body sections, solid `bg-slate-50` for alternating zebra sections. Brand-blue (`bg-brand-700`) and accent-orange (`bg-accent-500`) used only as solid color blocks (table headers, primary CTA buttons, "Más solicitado" pricing ribbon) — never as gradients.
   - **Sourced from** [Brand_Franchise_Esp.md](yocode/Brand_Franchise_Esp.md) — every claim, price tier, segment description, add-on price and process step is taken verbatim or condensed from that document so the site stays in lock-step with the underlying franchise PRD.
   
2. **Page structure (10 sections, mobile-first responsive):**
   - **Hero** — solid `bg-slate-900` with "Volver al inicio" tertiary link + "Para empresas y socios" eyebrow + H1 "Licencia la plataforma YoCode para tu empresa, universidad o región." + 2-button CTA row (`Solicitar propuesta` accent-orange + `Agendar demostración` white outline). Includes a 4-tile institutional stats row: 15 lecciones, 211 pruebas, 10 apps Django, 100% en español.
   - **El concepto** (white) — 6 cards explaining what's licensed: plataforma, contenido, tutor IA, pagos, administración, soporte. The 6th card uses inverted `bg-slate-900` to break the rhythm.
   - **Personalización** (slate-50) — two-column comparison "Lo que personalizamos para ti" (slate-900 header) vs "Lo que mantenemos invariable" (brand-700 header), each with 6-8 divided rows.
   - **Para quién es** (white) — 5 segment cards (corporativo, universidades, industria, regional, gobierno) with eyebrow numbering, audience tag pill and "Argumento de precio" / "Nichos ejemplo" / "División clara" sub-block per card.
   - **Paquetes de licenciamiento** (slate-50) — 3 pricing tier cards: Starter ($5,000 install + $500/mo, white card with slate-900 CTA), Profesional ($15,000 + $1,200/mo, brand-700 outlined card with "Más solicitado" ribbon and brand-700 CTA), Empresarial ($35,000 + $2,500/mo, fully inverted slate-900 card with accent-500 CTA). Each card lists 6-7 deliverables with brand-700 arrow bullets and a "Solicitar plan X" mailto button with pre-filled subject.
   - **Complementos** (white) — institutional 7-row pricing table styled per design rules §18.1, with right-aligned USD prices.
   - **Por qué funciona** (slate-50) — 7 numbered reason cards in a 2-column grid (the 7th card spans both columns).
   - **Cómo adquirir la franquicia** (white) — 4-step ordered list (`<ol>`) with day/week ranges, deliverable description and per-step mailto CTA chevron link. This is the "buy this franchise service inside the platform" feature requested by the user — frontend-only mailto links since no backend flow exists yet.
   - **Contact banner** (slate-900) — small horizontal CTA strip with H2 "Solicita la oferta de franquicia personalizada para tu organización", explanatory copy mentioning admin@yocode.mx, and dual CTA buttons (`Solicitar oferta` + `Agendar demo`). This is the "small banner mentioning to contact us" requested by the user.
   - **Back to home** (white) — single tertiary link "Volver al inicio".

3. **Index.html Franchise banner added** ([apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html)) — new `<section id="franquicia">` strip placed right after the "Proof of Concept" section and just before `{% endblock %}`. Compact, dark `bg-slate-900` with `border-t border-slate-800` separator, two-column flex layout (icon + headline + paragraph on the left, "Conoce el programa" white CTA button on the right). Headline reads "¿Eres empresa, universidad o aliado regional?" with a subline mentioning "Contáctanos para recibir la oferta de franquicia personalizada". Links to `{% url 'landing:franchise' %}`. Keeps the consumer landing page unchanged in tone (no large interruption) while making the B2B path discoverable.

4. **Site-wide footer link added** ([templates/base.html](yocode/templates/base.html)) — "Para empresas y socios" entry inserted in the footer "Recursos" column, between "Preguntas Frecuentes" and "Aviso de Privacidad". Building icon + label, `hover:text-accent-400` matching the other footer links. Visible on every page so partners can reach the franchise site even from /preguntas-frecuentes/, /privacidad/, etc.

5. **Design-rule compliance (with B2B uplift per user request):**
   - Follows §4 typography (text-base minimum, H1 `text-3xl sm:text-4xl md:text-5xl lg:text-6xl`, leading-relaxed paragraphs).
   - Follows §10 layout (max-w-7xl containers, `py-16 md:py-24` section padding for the long sales page rhythm, mobile-first `grid-cols-1` collapsing at md/lg).
   - Diverges from §6 button radius — the design rules use `rounded-xl` for primary buttons; this page uses `rounded-md` site-wide for a more institutional, sober look (as the user asked: "improve the design to focus on more serious clients and companies"). Same applies to cards: `rounded-md` instead of the consumer `rounded-2xl` / `rounded-3xl` so the page reads as a corporate dataroom rather than a consumer hero.
   - All "Nuevo / Popular / Final" status pill aesthetics from §5.3 are replaced with neutral `bg-slate-100 text-slate-700 border-slate-200` audience tags so nothing looks marketing-heavy.
   - "Más solicitado" ribbon on the Profesional pricing card is the only colored accent — used intentionally to anchor the visual hierarchy of the three tiers.

### Recent Updates (April 25, 2026 — FAQ page typography + nav button polish)
1. **Both "Volver al inicio" navigation links converted to accent-orange pill CTAs** ([apps/landing/templates/landing/faq.html](yocode/apps/landing/templates/landing/faq.html)) — they used to render as plain text links (`text-slate-300 hover:text-white` for the top one, `text-accent-400 hover:text-accent-300` for the bottom one). Both are now full Primary-CTA pills following §6.1 of the design rules, but with `rounded-full` instead of the default `rounded-xl` per the user's "pill button" instruction:
   - **Classes:** `bg-gradient-to-r from-accent-500 to-accent-600 hover:from-accent-600 hover:to-accent-700 text-white rounded-full font-semibold text-base md:text-lg shadow-lg shadow-accent-500/30 hover:shadow-accent-500/40 hover:scale-105 transition-all`.
   - **Sizing:** top button uses `px-5 py-2.5` so it stays visually subordinate to the page H1 below it; bottom button uses `px-6 py-3` since it stands alone as the page's final CTA.
   - **Animated arrow micro-interaction:** the back-arrow SVG now lives inside a `group` button and gains `group-hover:-translate-x-1 transition-transform` so it slides left on hover, reinforcing the "back" direction. Arrow upgraded from `w-4 h-4` to `w-5 h-5` to match the larger button text.
2. **Accordion question and answer typography upgraded for scannability.** All 12 `<details>` cards now use the same uplifted scale:
   - **Question heading** (`<h3>` inside `<summary>`) — `text-base md:text-lg font-semibold` → `text-lg md:text-xl font-bold`. Two replacement passes were needed because the "¿Siguen agregando lecciones nuevas?" card has an extra `flex items-center gap-2` on its h3 to host the green pulse dot.
   - **Chevron icon** — `w-4 h-4` → `w-5 h-5` so it matches the larger heading visual weight.
   - **Summary padding** — `p-4` → `p-5`; **content padding** — `px-4 pb-4` → `px-5 pb-5`. Gives the heavier text room to breathe.
   - **Answer paragraph** — `text-slate-300 text-base leading-relaxed` → `text-slate-200 text-base md:text-lg leading-relaxed`. Brighter (slate-200 vs slate-300) and ~13% larger on desktop.
   - **Bold emphasis added inline** to 1-3 key phrases per answer using `<strong class="text-white font-semibold">` (or `font-bold` for stand-alone "Sí." / "No." lead-ins). Examples: "**No.**", "**desde cero**", "**pago único de $1,999 MXN**", "**acceso de por vida**", "**7 días de garantía**", "**100% de tu dinero**", "**24 horas, los 7 días**", "**asistente de IA disponible 24/7**", "**ChatGPT, Claude o Gemini**". The slate-200 body + white bold creates clear visual contrast inside each answer so users can skim for the key fact without reading the full sentence.
3. **Hero header tuned to match the new visual weight downstream.** Three small adjustments inside the dark hero so it does not feel underweight relative to the now-bolder accordions:
   - **H1** — `text-2xl sm:text-3xl md:text-5xl` → `text-3xl sm:text-4xl md:text-5xl lg:text-6xl` plus `leading-tight`, matching §4.1 H1 spec exactly.
   - **Section badge** — added `md:text-lg` so the "PREGUNTAS FRECUENTES" pill scales with the H1 on desktop.
   - **Subtitle paragraph** — `text-base md:text-lg` → `text-lg md:text-xl leading-relaxed`, with one inline `<strong class="text-white font-semibold">respuestas claras</strong>` to mirror the bold-key-phrase pattern used in the answers below.

### Recent Updates (April 25, 2026 — FAQ moved to standalone page + curriculum lessons toggle)
1. **FAQ section extracted from `index.html` into its own public page at `/preguntas-frecuentes/`.** The "PREGUNTAS FRECUENTES / Resolvemos tus dudas" block (12 accordions covering Spanish-language curriculum, payment, AI assistant access, refund policy, etc.) used to live as the last `<section>` of the landing template. It is now a dedicated public page reachable from the footer "Recursos" column so visitors can deep-link to it and the homepage scroll length is shorter. Stack:
   - **View** ([apps/landing/views.py](yocode/apps/landing/views.py)) — added `class FAQView(TemplateView)` with `template_name = 'landing/faq.html'`. Public, no `LoginRequiredMixin` — anyone can access without registering, matching the user requirement.
   - **URL** ([apps/landing/urls.py](yocode/apps/landing/urls.py)) — registered `path('preguntas-frecuentes/', views.FAQView.as_view(), name='faq')` under the `landing` namespace, so reverse lookups resolve via `{% url 'landing:faq' %}` in templates.
   - **Template** ([apps/landing/templates/landing/faq.html](yocode/apps/landing/templates/landing/faq.html)) — extends `base.html`. Hero header reuses the dark gradient pattern (`bg-gradient-to-br from-slate-900 via-brand-900 to-slate-900` with three `bg-{brand|accent}-500/10` decorative blurs) so the white-on-dark `<details>` accordions still read correctly. Layout:
     - "Volver al inicio" back link at the top of the hero.
     - Section header with the same `PREGUNTAS FRECUENTES` accent pill, the `Resolvemos tus dudas` headline (with `dudas` rendered in the accent gradient text-clip) and a one-line intro paragraph.
     - 2-column responsive grid (`grid-cols-1 md:grid-cols-2 gap-3 md:gap-4`) holding the same 12 `<details>` accordion cards, copied verbatim so messaging stays in sync. Each card keeps the `bg-white/5 backdrop-blur-sm rounded-xl border border-white/10 hover:border-accent-500/50` glass-morphism styling and the chevron `group-open:rotate-180` interaction.
     - Bottom CTA card "¿No encontraste tu respuesta?" with a mailto button to `admin@yocode.mx`, plus a final "Volver al inicio" link.
   - **Index cleanup** ([apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html)) — the entire `<section id="preguntas">` block (the dark FAQ section that used to live just before `{% endblock %}`) was removed.
   - **Footer link** ([templates/base.html](yocode/templates/base.html)) — inserted a new "Preguntas Frecuentes" entry in the footer "Recursos" column between "Asistente IA" and "Aviso de Privacidad", styled to match the icon+label pattern of "Asistente IA" (4×4 outline question-mark SVG + label, hover:text-accent-400). Visible site-wide, so users can reach the FAQ from any page.
2. **Curriculum section gained a hide/reveal toggle to shorten the page on first paint.** The "15 LECCIONES COMPLETAS / De la idea a la creación" section's 3-card lesson breakdown (Fundamentos 1-5, Proyectos reales 6-10, Proyectos creativos 11-15) used to render expanded by default, occupying ~600px of vertical space. To improve scroll navigation, the cards now collapse by default behind a single toggle button. Implementation in [apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html):
   - **Toggle button** placed centered above where the grid was — `<button id="lessons-toggle-btn" aria-expanded="false" aria-controls="lessons-content">` with a label `<span id="lessons-toggle-label">Mostrar las 15 lecciones</span>` and a chevron `<svg id="lessons-toggle-chevron">` that rotates 180° when expanded. Button is styled `bg-white border-2 border-slate-200 hover:border-brand-300` to read clearly against the section's `from-slate-50 to-white` background while staying visually quiet next to the heavier card content.
   - **Content wrapper** — the existing `grid md:grid-cols-2 lg:grid-cols-3 gap-6 md:gap-8` was wrapped in an outer `<div id="lessons-content" class="hidden">` so the lesson cards are hidden on initial load. The outer wrapper holds only the `hidden`/visible state; the inner `grid` element keeps its `display: grid` so toggling does not have to fight Tailwind class-conflict (both `hidden` and `grid` set the `display` property, so they cannot live on the same element).
   - **Toggle script** — small inline `toggleLessonsContent()` function added below the section: flips `.hidden` on the wrapper, updates the button's `aria-expanded` attribute (a11y), swaps the label between "Mostrar las 15 lecciones" / "Ocultar las 15 lecciones" and toggles the `rotate-180` class on the chevron. No external JS file required — matches the inline-script convention used elsewhere on the index template (e.g. the testimonial scroller and the existing modal code).
   - **No layout regressions** for the surrounding content — the bottom 4-card stat tiles ("15 lecciones / 6 resultados / 100% en español / 0 conocimiento previo") and the "Implementa soluciones con IA" CTA still render directly below the toggle, just closer to the section header when the lessons are collapsed. Mobile and desktop both share the same toggle.

### Recent Updates (April 26, 2026 — register page Google-first)
1. **Register page restructured to lead with Google sign-up** ([apps/accounts/templates/accounts/register.html](yocode/apps/accounts/templates/accounts/register.html)) — mirrors the change already shipped on the login page so both auth flows have the same shape. The card on `/cuentas/registro/` now stacks as:
   - **Google "Registrarse con Google" button** (primary path, top of card). Promoted to `py-3.5` so it matches the form's submit-button height, font upgraded to `font-semibold text-base md:text-lg`, and `shadow-sm hover:shadow-md` so the action surfaces clearly as the recommended path.
   - **Divider** with the new label "**o regístrate con tu correo**" (was "O regístrate con") to make it clear the email form below is the alternative path, not the primary one.
   - **Email + password form** (kept exactly as-is — same first/last-name grid, email field, password field with show/hide toggle and strength tip, password-confirm field with matching helper, and the same accent-gradient "Crear Cuenta" submit button).
   - **Terms-acceptance microcopy** and the **"Ya tienes cuenta? / Inicia sesión"** footer link (unchanged).
   The reorder puts the friction-free OAuth path first so returning Google users do not have to scan past the form to find it. Both auth pages now have a consistent visual ordering.

### Recent Updates (April 26, 2026 — stat cards harmonised + "Cómo funciona" light cards)
1. **Bottom stat cards inside the curriculum section now match the "LA ERA DE LOS CREADORES" card format.** The 4 simple white tiles ("15 lecciones", "6 resultados tangibles", "100% en español", "0 conocimiento previo") were rebuilt using the same `.stat-card` pattern used in the Social Proof section: `bg-gradient-to-br from-{c}-50 to-{c2}-50 rounded-2xl p-5 md:p-6 border-2 border-{c}-100 text-center` containers, each with a 14×14 solid `bg-{c}-600` icon tile (with white SVG inside), a big `text-3xl md:text-4xl font-bold text-{c}-600` number, a bold `text-slate-700 text-base` label and a `text-slate-500 text-base` micro-description. Color mapping mirrors the Era de los Creadores section exactly:
   - **15 Lecciones** — brand/blue (`from-brand-50 to-blue-50 / border-brand-100 / bg-brand-600`) — book icon — "paso a paso, en video".
   - **6 Resultados Tangibles** — accent/orange (`from-accent-50 to-orange-50 / border-accent-100 / bg-accent-600`) — toolbox icon — "herramientas reales que usas".
   - **100% En Español** — green (`from-green-50 to-emerald-50 / border-green-100 / bg-green-600`) — globe icon — "sin barreras de idioma".
   - **0 Conocimiento Previo** — purple (`from-purple-50 to-indigo-50 / border-purple-100 / bg-purple-600`) — graduation-cap icon — "arrancas desde cero".
   Container widened from `max-w-3xl` to `max-w-5xl` to give the icons more breathing room. Bottom margin bumped from `mb-6` to `mb-8` to keep the spacing rhythm consistent with the rest of the curriculum section.

2. **"Cómo funciona" cards converted to light backgrounds and hover effects removed.** The three step cards previously sat on the dark section as glass-morphism `bg-white/5 backdrop-blur-sm border-white/10` with hover lift effects. They are now solid `bg-white border-slate-200 shadow-xl` cards that pop against the dark section background. All inner text, panels and chips were retuned for light-on-light contrast:
   - Card backgrounds: `bg-white/5 backdrop-blur-sm border-white/10` → `bg-white border-slate-200 shadow-xl`.
   - Removed all `transition-all duration-300 hover:border-{c}-500/40 hover:bg-white/[0.07] hover:-translate-y-1` hover effects.
   - "PASO 0X" badge text: from `text-{c}-300` (light variant for dark bg) to `text-{c}-600`/`text-{c}-700` (saturated variant for light bg).
   - Headings: `text-white` → `text-slate-900`.
   - Body text: `text-slate-300` → `text-slate-600`.
   - Inner panels (chat bubble / generating-código / resultado listo): `bg-slate-900/70 border-{c}-500/30 shadow-inner` → `bg-slate-50 border-{c}-200`.
   - Step 1 chat avatar: `bg-brand-500/20 text-brand-300` → `bg-brand-100 text-brand-700`. Body text inside bubble: `text-slate-100` → `text-slate-700`.
   - Step 2 thinking dots and section label: `text-accent-300 / bg-accent-300` → `text-accent-700 / bg-accent-600`. Provider chips: `bg-white/10 border-white/15 text-slate-200` → `bg-white border-slate-200 text-slate-700`. Provider dots brightened (e.g. `bg-emerald-400` → `bg-emerald-500`).
   - Step 3 result panel header text: `text-green-300` → `text-green-700`. Output chips: `bg-green-500/15 text-green-200 border-green-500/30` → `bg-white text-green-700 border-green-200`. Step 2 thinking-dot indicator on the icon: border colour switched from `border-slate-900` to `border-white` so it reads correctly against the white card.
   - **Watermark step number colour**: the existing `.step-watermark` class kept its `rgba(255, 255, 255, 0.04)` value for the original use case, and a new `.steps-light .step-watermark` modifier was added that overrides to `rgba(15, 23, 42, 0.05)` (dark on light) so the watermark stays subtle on the new white cards.
   - **Icon halo**: the colored halo behind each icon (`.icon-halo::after`) is hidden on light cards via a new `.steps-light .icon-halo::after { display: none; }` rule — the halo glow does not read well on solid white cards and the gradient-icon shadow already provides enough visual presence. The parent grid carries the `steps-light` class to opt-in.

3. **Bottom takeaway in "Cómo funciona" upgraded with a gradient highlight box** in place of the previous bare badge + paragraph:
   - Wrapper is now a `bg-gradient-to-br from-brand-500/15 via-accent-500/15 to-green-500/15 border border-white/15 rounded-3xl p-6 md:p-10 backdrop-blur-sm` highlight box (per `design_rules.md` §7.7), with two decorative `bg-brand-500/20` and `bg-green-500/20` blur orbs positioned in the top-left and bottom-right corners.
   - Two side-by-side coloured indicator pills sit above the headline: a green "Resultado típico" pill (with the existing pulsing dot) and an accent "Minutos, no semanas" pill (with a lightning-bolt icon).
   - Headline split into two lines: a `text-slate-200` lead "Sin copiar código. Sin entender sintaxis." and a 2xl/3xl/4xl bold gradient-text closer "**Solo describe lo que quieres y la IA lo construye.**" — the gradient runs `from-brand-400 via-accent-400 to-green-400` so it matches the section's three-step colour journey.
   - A small green-check microline at the bottom: "Mismo flujo para Excel, PDF, dashboards o páginas web." — anchors the abstract claim back to the concrete outputs shown in step 3.

### Recent Updates (April 26, 2026 — "Cómo funciona" deep visual upgrade)
1. **Added 6 new CSS animation utilities** to the page `<style>` block in `apps/landing/templates/landing/index.html`, all scoped only to the "Cómo funciona" section. Each respects `prefers-reduced-motion` (a single `@media` block at the bottom disables them):
   - `.step-watermark` — positions a giant `clamp(140px, 22vw, 220px)` step number at the centre of each card with `rgba(255,255,255,0.04)` colour, `pointer-events: none`, `user-select: none`. No animation; just a structural visual.
   - `.icon-halo` + `@keyframes haloPulse` — adds a soft blurred halo behind each step icon, driven by a CSS variable `--halo-color` per icon (brand-blue / accent-orange / green) so each step's halo matches its theme. Pulses gently every 3.5s.
   - `.cursor-blink` + `@keyframes caretBlink` — the blinking caret in the Step 1 chat bubble (1s `steps(2)` blink).
   - `.think-dot` + `@keyframes thinkBounce` — three bouncing dots in Step 2's "Generando código" indicator, with `0.15s` and `0.30s` `animation-delay` offsets on `:nth-child(2)` and `:nth-child(3)` to stagger them.
   - `.draw-check` + `@keyframes drawCheck` — SVG `stroke-dashoffset` animation that "draws" the green check mark in Step 3 once on load (0.4s delay, 1.2s duration, custom cubic-bezier).
   - `.flow-line line` + `@keyframes flowDash` — animates `stroke-dashoffset` on the dashed flow line behind the cards so the dashes appear to flow left-to-right continuously (1.6s linear infinite).

2. **Rewrote the section markup** with a richer visual narrative:
   - **Animated SVG flow line behind the cards** (desktop only). A single full-width SVG `<line>` with a 3-stop linear gradient (brand-blue → accent-orange → green) sits at `top-[44%]` behind all three cards, with the `.flow-line` class providing the moving-dashes animation. This replaces the previous tiny circular arrow connectors.
   - **Big "01 / 02 / 03" watermark numbers** sitting centred behind each card's content via the `.step-watermark` class — gives each card the feel of a numbered chapter.
   - **New "PASO 0X" badge** at the top of every card (themed colour + a short divider line) replaces the previous tiny corner number.
   - **Icon halo** around every step icon (driven by per-step `--halo-color` CSS variable: brand-blue, accent-orange, green) — adds a glowing ring that pulses gently.
   - **Card hover state**: each card gets `hover:border-{theme}-500/40 hover:bg-white/[0.07] hover:-translate-y-1 transition-all duration-300` so hovering nudges the card up and tints its border with its theme colour.
   - **Step 1**: Chat bubble redesigned to feel like a real message — avatar disc with "T" + "Tú" header, then the user's prompt, then a blinking caret at the end of the line.
   - **Step 2**: Replaced the bare AI-provider chip row with a panel that shows "Generando código" + 3 staggered bouncing dots above the same 3 provider chips — gives the step a clear "in-progress" feel.
   - **Step 3**: Drawn-in green check mark inside the icon (via SVG `stroke-dashoffset` animation), plus a "Resultado listo" panel header with a small static check icon above the same PDF / Excel / Dashboard output chips.
   - **Bottom takeaway** wrapped in a small badge ("Resultado típico: minutos, no semanas" with a green pulse dot) above the existing tagline so the section ends with a concrete promise.

3. **Mobile + desktop optimised.** Cards keep `grid md:grid-cols-3` and stack on mobile. The flow-line SVG is `hidden md:block`, so it only appears on tablets and up. Watermark step numbers use `clamp()` for fluid scaling. All text remains ≥ `text-base` per `design_rules.md` §4.3. All animations honour `prefers-reduced-motion` per `design_rules.md` §12.12.

### Recent Updates (April 26, 2026 — visual polish + brand-franchise refresh)
1. **"Cómo funciona / Tres pasos para construir con IA" visually upgraded** in `apps/landing/templates/landing/index.html`. Replaced the previous text-heavy three-card layout with a more visual, less-textual flow that keeps the same dark `from-slate-900 via-brand-900 to-slate-900` background:
   - Each step card now has a 20×20 gradient icon container (brand → accent → green), a one-word/two-word headline (`Describe` / `La IA construye` / `Úsalo`), and one short supporting sentence.
   - **Step 1** ships with a mocked "prompt bubble" inside the card (`bg-slate-900/60` with a `border-brand-500/30`) showing what the user actually types — making the step concrete instead of abstract.
   - **Step 2** ships with three "AI provider" chips (ChatGPT / Claude / Gemini) and a small green pulse on the icon to signal "thinking."
   - **Step 3** ships with three output chips (PDF / Excel / Dashboard) so the user immediately sees the kind of artefact they will produce.
   - Replaced the previous big right-arrow connectors with smaller circular `w-7 h-7 bg-slate-800 border-white/10` chips that sit between cards on `md:` and up.
   - Step number labels moved to subtle `01 / 02 / 03` superscripts in the top-right of each card so they feel like a tour, not a numbered list.
   - Added a one-line takeaway under the grid: "Sin copiar código. Sin entender sintaxis. **Solo describe lo que quieres y la IA lo construye.**"
2. **"Proyectos creativos" card recoloured to a solid green palette (no gradients).** The third curriculum card was previously fuchsia/violet with a multi-stop `from-pink-500 via-fuchsia-500 to-violet-600` group tile. Per `design_rules.md` §1.4 utility colours, switched to:
   - Group tile: `bg-green-600` (solid, no gradient).
   - Lesson 11-14 number tiles: `bg-green-100 text-green-700`.
   - Lesson 11-14 "Nuevo" badges: `bg-green-100 text-green-700`.
   - Lesson 15 highlighted row: `bg-green-50 border-2 border-green-200` with a solid `bg-green-600` numeric tile (was a fuchsia→violet gradient and `from-fuchsia-50 to-violet-50` background).
   The card now reads as a consistent "green = creative HTML projects" story, matching the project's utility-colour usage elsewhere on the page (success / check-marks / "popular" badges).
3. **"15 lecciones, 6 resultados tangibles" tagline replaced with a 4-tile stat row.** Inside the curriculum bottom CTA block, the plain paragraph was replaced with a `grid grid-cols-2 md:grid-cols-4 gap-3 md:gap-4` row of four white stat tiles with shadowed borders: **15 lecciones** (brand-600), **6 resultados tangibles** (accent-600), **100% en español** (green-600), **0 conocimiento previo** (purple-600). A shorter follow-up paragraph remains: "Resultados que puedes usar en tu **trabajo**, tu **negocio** o tu **vida personal**." Mobile collapses cleanly to 2 columns.
4. **Testimonials humanised and aligned with the current 15-lesson platform.** All six testimonial quotes were rewritten from "polished marketing voice" to "real Mexican professional voice" with hesitations, specific lesson numbers, concrete results, and an invitation to others. Each testimonial now ties back to a specific lesson in the live curriculum (L6 Excel automation, L7 PDFs/reports, L9 web scraping, L8 dashboards, L14 portafolio profesional, **L15 catálogo con WhatsApp** — the newest lesson). Added city/region to every role label (CDMX, Guadalajara, Puebla, Monterrey, Querétaro). Updated the testimonials section subtitle to "Historias reales de personas que llegaron sin experiencia técnica y hoy crean sus propias herramientas con IA." Both Set 1 (visible) and Set 2 (scroll-loop duplicate) were updated atomically via `replace_all`.
5. **`Brand_Franchise.md` and `Brand_Franchise_Esp.md` refreshed to v2.0** to reflect the current production state of the platform (15 lessons, 211 tests, 10 Django apps, Django 6.x). Updates applied to both files:
   - Header bumped: version 1.0 → 2.0; date "March 2, 2026" / "2 de marzo de 2026" → "April 26, 2026" / "26 de abril de 2026"; added a "Platform Status / Estado de la plataforma" line.
   - Executive Summary rewritten with a richer architecture description and a new "Current Platform Snapshot / Estado actual de la plataforma" table (lessons, languages, apps, tests, auth, payments, AI, content storage, hosting, mobile/desktop).
   - Added a curriculum table mapping the four blocks of the 15-lesson journey (Foundations / Practical projects / Security / Creative HTML) to outcomes — verbatim alignment with the live curriculum.
   - Updated all "11 lessons" references to "15 lessons" / "15 lecciones" in the body, in the franchise package descriptions, in the premium-content section, and in the "Why this model works" benefits list.
   - Bumped the codebase line from "Django 5.x, 9 apps" to "Django 6.x, 10 apps".
   - **Added a new "Public-Facing Highlights (for the YoCode.mx home site) / Mensajes Públicos (para el sitio YoCode.mx)" section before the Contact block** — five subsections (the product is real / outcomes / Spanish / partner-friendly / risk reversal) plus a "Suggested home-site placements" mapping table. This is the "info to review and then add to the home site" requested in the bug — explicitly framed as drafts to be reviewed by the founders before publishing.

### Recent Updates (April 26, 2026 — login flow + hero pill row)
1. **Login page restructured to lead with Google sign-in** ([apps/accounts/templates/accounts/login.html](yocode/apps/accounts/templates/accounts/login.html)). The card on `/cuentas/iniciar-sesion/` previously placed the email + password form first, then a divider, then the Google button. The new order inside the card is:
   - **Google sign-in button** (primary path, top of card). Promoted to a slightly larger touch target (`py-3.5` matching the form's submit button), upgraded font to `font-semibold text-base md:text-lg`, and added `shadow-sm hover:shadow-md` so the action surfaces clearly as the recommended path.
   - **Divider** with the new label "**o usa tu correo**" (was "O continúa con") to make it clear that the form below is the alternative path, not the primary one.
   - **Email + password form** (kept exactly as-is — same fields, same forgot-password link, same submit button, same password show/hide toggle, same error rendering).
   - **"No tienes cuenta? Regístrate aquí"** footer link (unchanged).
   The move puts the friction-free OAuth path at the top of the card so returning Google users do not have to scan past the form to find it. Mobile and desktop layouts both inherit the change since the card is `max-w-md` and stacks naturally.
2. **Added a "Reportes" pill to the hero pill row** in [apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html). The pill row that follows "El verdadero superpoder hoy es **crear soluciones con IA**" previously had three pills (Dashboards / Páginas web / Automatizaciones); a fourth pill — **Reportes** — was inserted after Automatizaciones using the exact same markup pattern (`inline-flex items-center gap-2 bg-white/10 backdrop-blur-sm px-4 py-2 rounded-full border border-white/15`, accent-400 icon, `text-white font-medium` label). The icon is the document-with-text-lines glyph (`<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M16 13H8M16 17H8M10 9H8"/>`) — same icon family already used in the "Reportes PDF" outcome card. Row uses `flex flex-wrap` so the four pills wrap to two rows on narrow viewports without overflow.

### Recent Updates (April 26, 2026 — homepage section reorder)
1. **Reordered three sections on the landing page** (`apps/landing/templates/landing/index.html`) so the buying-funnel flow leads with course content, follows immediately with the offer/proof block, then the price, then social proof, and closes with FAQ.
   - **"Proof of Concept (LO QUE VAS A CONSTRUIR / TUS IDEAS, HECHAS REALIDAD CON IA)"** moved from after Pricing to **between Curriculum and Pricing**. The bullet block + offer card now appears immediately after the user has seen the lesson breakdown, so the "$1,999 MXN" offer is visible right before the dedicated Pricing section.
   - **"Growing Platform (PLATAFORMA EN CRECIMIENTO / Más contenido. Siempre incluido.)"** moved from the very bottom to **between Pricing and Testimonials**. It now functions as a value-reinforcement bridge after Pricing — "your purchase keeps growing" — before social proof.
   - **"FAQ (PREGUNTAS FRECUENTES / Resolvemos tus dudas)"** moved from between Curriculum and Pricing to the **last section of the page**, just before the footer. Final-objection-handling at the end of the funnel.

   New full order: **Hero → Social Proof → How It Works → Curriculum → Proof of Concept → Pricing → Growing Platform → Testimonials → FAQ**.

   The FAQ entry at `id="preguntas"`, the Growing-Platform entry at `id="creciendo"`, and the Proof-of-Concept entry at `id="prueba-viva"` keep their existing IDs, so any anchor links elsewhere on the site continue to resolve.

### Recent Updates (April 26, 2026 — copy formalization, dash removal, button arrow removal)
1. **Removed every em dash (`—`) and dash-as-separator (`-`) from user-visible copy on the landing page and footer.** All occurrences were rewritten into more formal Spanish using commas, periods, or connectors like "y", "que", "de modo que", "aplicables a", "sin necesidad de". Specific changes:
   - Curriculum subtitle: "construyes 6 herramientas reales con IA — para tu trabajo, tu negocio y tu vida." → "construyes 6 herramientas reales con IA aplicables a tu trabajo, tu negocio y tu vida."
   - Curriculum bottom statement: "que puedes usar en tu trabajo … vida personal — todo en español, sin saber programar." → "… vida personal. Todo en español, sin saber programar."
   - Curriculum bottom CTA microline: "Acceso de por vida — Garantía de 7 días" → "Acceso de por vida. Garantía de 7 días."
   - Offer-list bullets in "TUS IDEAS, HECHAS REALIDAD CON IA": removed em dashes from all four supporting clauses (e.g. "Diseñadas por ti, para ti — y te ahorran horas cada semana." → "Diseñadas por ti, para ti, y te ahorran horas cada semana." / "Listos en minutos — sin pagar a desarrolladores ni esperar a IT." → "Listos en minutos, sin necesidad de pagar a desarrolladores ni esperar a IT." / "El trabajo aburrido lo hace la IA — tú te quedas con lo importante." → "… IA y tú te quedas con lo importante." / "Lleva resultados a tu equipo o clientes — y conviértete en quien crea, no quien espera." → "Lleva resultados a tu equipo o a tus clientes y conviértete en quien crea, no en quien espera.").
   - Offer-card price line: "Pago único - Acceso de por vida" → "Pago único. Acceso de por vida."
   - Plataforma en crecimiento notification box: "No te pierdes nada — y nada te llega antes de tiempo." → "De este modo no te pierdes ninguna novedad y nada llega a tu bandeja antes de tiempo." (rewritten in a more formal register).
   - Footer slogan in `templates/base.html`: "tu copiloto de IA la construye — sin experiencia previa en programación." → "Tú tienes la idea y tu copiloto de IA la construye, sin experiencia previa en programación." (joined with comma + "y" connector).
   Confirmed via `grep` that no em dashes remain in user-visible content (the only remaining hyphens are inside HTML developer comments such as `<!-- Hero Section -->`, which are not rendered).
2. **Removed the right-arrow SVG icons from all four CTA buttons on the landing page.** Each button now uses just text (and the price badge where present), without the decorative `→` icon. Affected buttons:
   - Hero primary "¡Ejecuta tus ideas con IA!" — removed the `M13 7l5 5m0 0l-5 5m5-5H6` arrow + the `group-hover:translate-x-1 transition-transform` SVG wrapper (and the now-unnecessary `group` class on the anchor).
   - Curriculum bottom CTA "Implementa soluciones con IA" — same removal pattern.
   - Pricing card CTA "Crea tu propio software hoy" — removed arrow + the `gap-3` class (no longer needed since the button has a single child).
   - Offer card CTA "¡Materializa tus ideas!" — removed arrow + `gap-3`.
   The two remaining arrow icons in the "How It Works" section (lines ~372 / ~390) are **not** button arrows: they are decorative visual connectors that link the three step cards horizontally on desktop (`absolute top-1/2 -right-4`), so they were intentionally left in place. The hero secondary "Ver cómo funciona" play-icon (triangle inside circle) is also intentionally kept as it is a play indicator, not a directional arrow.

### Recent Updates (April 25, 2026 — copy & CTA conversion polish)
1. **Hero paragraph restructured into a spaced visual hierarchy.** Replaced the dense single-paragraph block ("El verdadero superpoder actual es saber crear soluciones con Inteligencia Artificial...") with a four-block sequence inside a `space-y-5 md:space-y-6` container in `apps/landing/templates/landing/index.html`:
   - **Lead statement** (`text-xl/2xl/3xl font-semibold`): "El verdadero superpoder hoy es **crear soluciones con IA.**" — gradient highlight on the closer per `design_rules.md` §4.5.
   - **Pill row** of three glass-morphism chips (`bg-white/10 border-white/15`) — Dashboards / Páginas web / Automatizaciones — each with an accent-coloured icon, giving the user a tangible visual of *what* they'll create.
   - **Supporting line** (`text-lg/xl/2xl text-slate-200`): "Aprende a **guiar a tu copiloto de IA** para que construya herramientas digitales a la medida de tus necesidades."
   - **Closing call** (`text-lg/xl/2xl font-bold`): "No esperes a que alguien lo programe por ti. **Hazlo tú mismo en YoCode.mx**" — second line uses the accent gradient for emphasis.
2. **"TUS IDEAS, HECHAS REALIDAD CON IA" bullets rewritten for persuasion.** Each of the four bullets in the offer block is now a two-line micro-pitch (bold headline + supporting clause):
   - "**Herramientas hechas a tu medida** — Diseñadas por ti, para ti — y te ahorran horas cada semana."
   - "**Reportes, PDFs y dashboards profesionales** — Listos en minutos, sin pagar a desarrolladores ni esperar a IT."
   - "**Automatizaciones que devuelven tu tiempo** — El trabajo aburrido lo hace la IA, tú te quedas con lo importante."
   - "**Soluciones que te diferencian** — Lleva resultados a tu equipo o clientes y conviértete en quien crea, no quien espera."
   Items are now `flex items-start` (was `items-center`) with the supporting clause in `text-base/lg text-slate-300` below the bold lead.
3. **"Plataforma en crecimiento" section visibility boosted.** Lifted text contrast and section weight throughout: lead paragraph `text-slate-300` → `text-slate-100`; notification highlight box uses `bg-gradient-to-r from-accent-500/20 to-brand-500/20` with `border-accent-500/30` and `shadow-xl shadow-accent-500/10` (was `/10 + /10` with no shadow); body copy inside the box `text-slate-300` → `text-slate-100`, with the "aviso por correo" emphasis switched to `text-accent-300`. The three preview cards now use `bg-white/10 border-white/20` (was `/5 + /10`), icon containers `bg-{c}-500/30` with `text-{c}-300` (brighter than the previous `/20 + 400` pair), and card descriptions are `text-slate-200 text-base md:text-lg leading-relaxed` (was `text-slate-400 text-base`). Card headings bumped from `text-base md:text-lg` to `text-lg md:text-xl`.
4. **Footer slogan updated to match the hero positioning** in `templates/base.html`. Was: "Aprende a automatizar tu trabajo usando inteligencia artificial. Sin experiencia previa en programación." Is now: "**Crea tu propio software con Inteligencia Artificial.** Tú tienes la idea, tu copiloto de IA la construye — sin experiencia previa en programación." Lead phrase wrapped in `text-white` for emphasis; paragraph picks up `leading-relaxed`.
5. **All landing-page CTAs upgraded for conversion.** Applied a consistent enhancement pattern across the four primary `accounts:register` buttons on the page:
   - **Hero primary** ("¡Quiero ser creador!"): added a `bg-white/20` price badge (`$1,999 MXN`, hidden on `<sm` to avoid mobile overflow), `pulse-glow` animation class (already defined in the page `<style>` block), stronger shadow (`shadow-accent-500/40 → /60` on hover), responsive padding (`px-6 sm:px-8`). Below the buttons, added a centered trust-microline ("Pago único · Acceso de por vida · Garantía de 7 días") with a green checkmark.
   - **Curriculum bottom** ("Empieza a crear hoy"): same price badge + pulse-glow + stronger shadow treatment, plus a green-check trust microline ("Acceso de por vida — Garantía de 7 días").
   - **Pricing card** ("Comenzar a construir"): swapped from solid `bg-brand-600` to the accent gradient (`from-accent-500 to-accent-600`) to align with the brand's primary CTA spec (per `design_rules.md` §6.1), added arrow icon with hover translate, `pulse-glow` animation, stronger shadow, and `hover:scale-[1.02]` for the wide button.
   - **Proof of Concept (offer card)** ("¡Quiero empezar a crear!"): kept the white-on-accent treatment (works on the orange offer card background), added arrow + `pulse-glow` + `shadow-2xl`, updated padding to `py-4` for consistency.
   The navbar `Regístrate` buttons in `base.html` were intentionally left as-is — they are nav-level CTAs that should remain subtler than landing-section CTAs per `design_rules.md` §6.9 size reference (sm vs lg).

### Recent Updates (April 25, 2026 — homepage simplification)
1. **Removed "PARA PROFESIONALES COMO TÚ / ¿Quién puede construir con IA?" Personas section.** Deleted the full block from `apps/landing/templates/landing/index.html` (light-bg section that previously sat between How It Works and Curriculum, with three persona cards: Contador / Abogado / Emprendedor). The homepage now goes directly from How It Works into the Curriculum section.
2. **Removed "CONVIÉRTETE EN CREADOR / Tienes las ideas. Ahora aprende a construirlas." Final CTA section.** Deleted the full block at the bottom of the page (dark gradient hero-style section with a primary "¡Quiero ser creador!" CTA and a "Sin riesgos – Garantía de satisfacción de 7 días" note). The "Quiero ser creador" CTA in the hero remains the primary entry point; pricing-section CTAs handle the deeper-funnel conversion.
3. **"Plataforma en crecimiento" section enhanced and moved to the very bottom (last section before the footer).** Replaced the prior simple centered-text version with a richer 3-block layout that follows `design_rules.md` §14.1 (full dark template with the standard 3-blur decoration set):
   - **Header block:** badge with green pulse dot ("PLATAFORMA EN CRECIMIENTO"), H2 with gradient highlight ("Más contenido. *Siempre incluido.*"), and a lead paragraph that emphasises continuous growth and lifetime access — *no specific cadence or dates*.
   - **Notification highlight box** (per `design_rules.md` §7.7): horizontal glass-morphism panel with a 20×20/24×24 accent-gradient bell icon on the left and the commitment text on the right — "Te avisamos cuando hay novedades. Como suscriptor de YoCode recibirás un **aviso por correo** cada vez que publiquemos una nueva lección, herramienta o proyecto." This is the new core message per the bug spec.
   - **3-card preview grid** (`grid-cols-1 md:grid-cols-3`) of glass-morphism cards (per §7.1) with brand/accent/purple icon containers — "Más lecciones / Más proyectos / Más herramientas" — each with a one-line outcome description (no dates).
   - Section uses `id="creciendo"` so the page anchor still resolves; container is `max-w-5xl` so the highlight box and 3-card grid breathe on desktop while collapsing cleanly to a single column on mobile.
4. **Hero "Nuevas lecciones cada mes" link converted into a static trust badge.** Replaced the `<a href="#creciendo">` accent-pulse pill with the standard `<span>` green-check trust-badge format that matches "Pago único / Acceso de por vida / Garantía 7 días" (`bg-white/5`, `border-white/10`, green-checkmark-in-circle, `text-slate-300` label). Text shortened from "Nuevas lecciones cada mes" → "Nuevas lecciones". The badge is no longer clickable — the dedicated section at the bottom of the page is the destination.
5. **"¿Siguen agregando lecciones nuevas?" FAQ rewritten** to align with the no-dates rule: removed "acabamos de sumar la lección 15" and "publicamos contenido nuevo cada mes" wording; new copy emphasises that suscribers receive an email notification when new content is added and that lifetime access covers all future lessons.

### Recent Updates (April 25, 2026 — final polish)
1. **"Plataforma en crecimiento" section recoloured to match the Curriculum palette.** Reverted the indigo/violet/fuchsia palette from the previous pass and aligned the section to the same colour scheme used by the "15 LECCIONES COMPLETAS / De la idea a la creación" curriculum dark header: background is now `bg-gradient-to-br from-slate-900 via-brand-900 to-slate-900` (the standard dark-section gradient per `design_rules.md` §14.1) with the full 3-blur decoration set — `bg-brand-500/10` (top-left, w-72), `bg-accent-500/10` (bottom-right, w-96), `bg-brand-600/5` (centred, w-[600px]). The badge switched from glass-morphism `bg-white/15` to the standard accent pill `bg-accent-500/20 text-accent-400 border border-accent-500/30` and its dot from `bg-fuchsia-300` to the canonical `bg-green-400`. The headline gradient highlight changed from `from-amber-200 via-fuchsia-200 to-white` to the brand-standard `from-accent-400 to-accent-500`, and the paragraph from `text-white/90` to `text-slate-300` (with `text-white` for the bold emphasis). Visually the section now feels like a natural continuation of the Curriculum / FAQ / Final-CTA sections, all of which share the same slate-900-plus-brand/accent-blurs language.
2. **Green pulsing indicator dot added to every top-of-section pill badge across `apps/landing/templates/landing/index.html`.** Updated 8 section badges that were previously plain `inline-block` text pills to the spec "badge-with-indicator" pattern from `design_rules.md` §5.2: `inline-flex items-center gap-2` container + a `<span class="w-2 h-2 bg-green-{400|500|600} rounded-full animate-pulse" aria-hidden="true">` dot directly before the badge text. Updated badges (in source order): `LA ERA DE LOS CREADORES` (Personas, light bg), `CÓMO FUNCIONA` (How It Works), `PARA PROFESIONALES COMO TÚ` (Personas heading, accent-100 bg), `PREGUNTAS FRECUENTES` (FAQ), `PRECIO` (Pricing, light bg), `LO QUE VAS A CONSTRUIR` (Showcase header inside Testimonials zone), `TESTIMONIOS` (Testimonials, green-100 bg — uses a darker `bg-green-600` dot for contrast), `CONVIÉRTETE EN CREADOR` (Final CTA). Dot colour rule: `bg-green-400` on dark backgrounds (matches design rules §5.2 hero badge), `bg-green-500` on light backgrounds (better contrast against light pills), `bg-green-600` when the badge itself is on a green tint. Already-conforming badges (`100% en Español` hero, `15 LECCIONES COMPLETAS` curriculum, `PLATAFORMA EN CRECIMIENTO`) were left as-is — total live indicator-dot pills on the page is now 12.

### Recent Updates (April 25, 2026 — late evening cleanup)
1. **Removed "Vitrina del Creador / Mira lo que puedes construir" section** - Deleted the entire 9-card showcase section from `apps/landing/templates/landing/index.html` (previously sat between Personas and Curriculum). The homepage now goes directly from the persona cards into the Curriculum section. All nine `showcase-card` instances in that block were removed along with the section's header badge, H2, and description.
2. **Curriculum cleanup** - On the "15 LECCIONES + BONUS / De la idea a la creación" section:
   - Removed the entire "LO QUE VAS A CREAR / Resultados reales que te llevas a casa" outcomes-showcase block (header badge + H3 + 6-tile grid). The curriculum light-content area now goes directly from the dark-header into the 3-column lesson breakdown.
   - **Removed all card hover effects from the section.** The unused `.showcase-card` CSS class definition was deleted from the page `<style>` block (the only consumers were the two sections removed above). The remaining 3 lesson cards (Fundamentos, Proyectos reales, Proyectos creativos) have no hover-lift classes and the lesson rows inside them remain static.
   - **Lesson 11 added to "Proyectos creativos" as a regular new lesson, not a bonus.** The Proyectos creativos card now lists lessons **11, 12, 13, 14, 15** (was 12-15), and its group-badge tile reads `11-15`. Lesson 11 row uses the standard slate-50 row pattern with the fuchsia number tile (matching 12-14) and a "Nuevo" badge — title shown as "Seguridad y buenas prácticas con IA".
   - **Removed every "+ BONUS" / "+ bonus" mention from user-facing copy.** The dark-header curriculum badge changed from `15 LECCIONES + BONUS` to `15 LECCIONES COMPLETAS` (kept the green-pulse indicator). The pricing-card line "15 lecciones + bonus de seguridad" became "15 lecciones completas con IA". (The bonus content itself still exists as Lesson 11 in the database — only the marketing label changed.)
3. **"Plataforma en crecimiento" section simplified + recoloured** - Replaced the previous 2-column layout (left stats / right preview cards) with a single centered text block. The new section uses a fresh **`from-indigo-700 via-violet-700 to-fuchsia-800`** gradient background — distinct from the slate-900/brand-900 dark gradient used by every other dark section on the page — plus matching decorative blurs (`bg-white/10`, `bg-fuchsia-400/20`, `bg-indigo-500/10`). Content is just: a `bg-white/15` glass-morphism badge ("PLATAFORMA EN CRECIMIENTO" with a fuchsia-300 pulsing dot), a 3xl/5xl H2 ("Cada mes agregamos *nuevas lecciones*" — gradient-text uses an in-palette `from-amber-200 via-fuchsia-200 to-white`), and one paragraph telling users that more lessons, projects and tools are coming and that lifetime access covers all new content. No stats grid, no preview cards. The hero "Nuevas lecciones cada mes" trust-badge anchor still resolves correctly to `#creciendo`. The section keeps `max-w-4xl` for comfortable centered reading and remains responsive to mobile/desktop per `design_rules.md` §25.

### Recent Updates (April 25, 2026 — evening)
1. **Curriculum section redesigned to be outcome-first** - Restructured the "15 LECCIONES + BONUS / De la idea a la creación" section on `apps/landing/templates/landing/index.html` to lead with **what users will build** instead of what each lesson teaches. Three changes inside the light content area:
   - **New "Lo que vas a crear" outcome showcase grid** placed above the three lesson cards. Six tiles (`grid-cols-2 sm:grid-cols-3 lg:grid-cols-6`), each with a 14×14 gradient icon container, a 1-line label and a 2-3 word micro-description: Excel automatizado (emerald/green), Reportes PDF (rose/red), Dashboards (violet/purple), Datos de la web (sky/cyan), Páginas web (pink/fuchsia), Catálogo WhatsApp (amber/orange). Each tile uses the existing `.showcase-card` lift class. This is the new visual centerpiece — the user sees the *outcomes* before the lesson list.
   - **Lesson rows compressed to a single line each.** Removed the descriptive `<p>` paragraph from every lesson row across all three cards (Fundamentos, Proyectos reales, Proyectos creativos). Rows are now `flex items-center` with `p-3` (was `p-4`), a smaller `w-9 h-9` numeric badge (was `w-10 h-10`), and just the lesson title (no description). Status badges (Popular / Final / Nuevo) shrunk to `py-0.5` to match the tighter row. Some lesson titles were also shortened (e.g. "Introducción a los agentes de IA" → "Agentes de IA en español", "Configurar tu taller digital" → "Tu taller digital listo", "Recetario Familiar en HTML" → "Recetario Familiar"). The cards now fit comfortably without scrolling on tablet/desktop and let users scan all 15 lessons at a glance.
   - **New bottom outcome statement + CTA.** Below the three cards: a centered tagline "**15 lecciones, 6 resultados tangibles** que puedes usar en tu trabajo, tu negocio o tu vida personal — todo en español, sin saber programar." followed by an accent-gradient "Empieza a crear hoy" CTA button (per `design_rules.md` §6.1) that links to the registration flow.
   - The dark-header subtitle was tightened from "Aprende paso a paso a convertir tus ideas en herramientas funcionales usando agentes de IA como tu equipo de desarrollo personal." to "En 15 lecciones **construyes 6 herramientas reales** con IA — para tu trabajo, tu negocio y tu vida." — same word count target, but framed as an outcome promise instead of a process description.
   - Mobile behaviour: outcome grid collapses to 2 columns; lesson cards stack vertically; all interactive elements remain ≥ 44px tap height; all text remains ≥ `text-base` per design rules §4.3.

### Recent Updates (April 25, 2026 — afternoon)
1. **Lesson 15 added — "Catálogo de Productos para tu Negocio con WhatsApp"** - Added a new fourth Creative HTML project to `apps/core/management/commands/seed_lessons.py` (50-min, `lesson_type='practical'`, status `published`). The lesson teaches users to build a single-file HTML product catalog with a WhatsApp pre-filled deep-link button per product (`https://wa.me/52NUMBER?text=...`). Targeted at small business owners (panaderías, joyería, artesanos, vendedores por WhatsApp). The lesson HTML uses an amber/orange/red hero gradient (`from-amber-500 via-orange-600 to-red-700`) — a fresh palette distinct from the existing creative lessons (12 = rose/pink/fuchsia, 13 = violet, 14 = teal/emerald). The lesson follows the established structure: Hero → Before/After → What you'll learn → Who is this for → Anatomy of the page → wa.me trick explainer → AI prompt → 5 step-by-step → Pro tips → Key Concepts. Total course count is now **10 main + 1 bonus + 4 HTML projects = 15 lessons**. Updated the file's docstring, `Command.help`, and stdout success message accordingly. Updated all 13 "Lección X de 14" hero badges across lessons 1-10, 12-14 to "Lección X de 15" with a regex sweep.

2. **"Proyectos creativos" landing card refactored to match the other two curriculum cards** - Reverted the over-decorated third card in `apps/landing/templates/landing/index.html` so it uses the same exact visual pattern as "Fundamentos" (1-5) and "Proyectos reales" (6-10). Removed: decorative gradient blur, fuchsia browser-icon tile in header, HTML/CSS/Sin código manual tech-tag row, per-lesson inline icons (book/envelope/briefcase), and the dark "browser-mockup" highlight footer. The card now uses the standard `bg-slate-50 border border-transparent` row style with single-color `bg-fuchsia-100 / text-fuchsia-600` numeric tiles for lessons 12-14 and a highlighted gradient row (`from-fuchsia-50 to-violet-50 border-2 border-fuchsia-200`) for the new lesson 15 — mirroring how lesson 10 (capstone "Final") is highlighted in the Practical card. The header group tile changed from "12+" to "12-15" for consistency with the other two cards (1-5, 6-10) and keeps the spec creative gradient `from-pink-500 via-fuchsia-500 to-violet-600`. All four creative-lesson rows now show a "Nuevo" badge.

3. **"15 LECCIONES + BONUS" curriculum header** - Updated the section badge above the "De la idea a la creación" headline from `14 LECCIONES + BONUS` to `15 LECCIONES + BONUS`, and added a green pulsing indicator dot (per `design_rules.md` §5.2 hero-badge-with-indicator pattern) to telegraph live/recent additions. Also updated the pricing-card line from "14 lecciones + bonus de seguridad" to "15 lecciones + bonus de seguridad", and the "¿En cuánto tiempo veo resultados?" FAQ from "lecciones 12-14 ... recetarios, invitaciones y portafolios" to "lecciones 12-15 ... recetarios, invitaciones, portafolios profesionales y catálogos de productos con WhatsApp".

4. **New "Plataforma en crecimiento" banner section + on-page reinforcements** - Added a dedicated full-width section between the curriculum and FAQ at `id="creciendo"` to communicate that YoCode is a still-growing platform. The section uses the standard dark `from-slate-900 via-brand-900 to-slate-900` background with the three-blur background decoration set (per `design_rules.md` §3). Layout is a 2-column grid (`lg:grid-cols-2`, single column on mobile): left side has a hero-style section badge with pulsing green indicator (`PLATAFORMA EN CRECIMIENTO`), a gradient-text H2 ("Cada mes agregamos *nuevas lecciones*"), an explanatory paragraph emphasising lifetime access includes new content, and a 3-column stat tile row (`15 Lecciones hoy / +5 Próximas / ∞ Acceso`); right side is a glass-morphism `bg-gradient-to-r from-accent-500/10 to-brand-500/10` rounded-3xl container with a "Próximamente / Activo" header pair and three preview cards (Análisis de datos con IA, Chatbots para tu negocio, Generación de imágenes con IA), each with its own coloured icon container and "Pronto" badge. **Reinforced the message in two more places**: (a) added a fourth trust badge in the hero ("Nuevas lecciones cada mes") that anchors to `#creciendo` and uses the accent-pulse style, and (b) inserted a new FAQ entry — "¿Siguen agregando lecciones nuevas?" — with a green pulsing dot in the question itself, answered with confirmation that the platform grows monthly and lifetime access covers all new content.

### Recent Updates (April 25, 2026)
1. **Expanded design_rules.md** - Rewrote `design_rules.md` from 14 to 28 sections so the file can be used as the single source of truth for a full-site UI audit. Added explicit specs for forms & inputs, modals/drawers, navigation, footer, tables, alerts/notifications, progress/skeleton/loading states, empty states, accordions, code blocks, mobile audit checklist, accessibility standards, brand voice, and an updated audit cheat sheet. Existing color, typography, button and card sections were extended with extra tokens (brand-50/200/700/800, accent-50/200, slate-800), color-pairing tables, button size reference, full numeric/group badge family (creative pink/violet/emerald), reduced-motion rules, and shadow/border-radius tokens.
2. **Enhanced "Proyectos creativos" landing card** - (Superseded by the April 25 afternoon refactor above — the over-decorated version was reverted in favour of matching the standard curriculum-card pattern.)

### Recent Updates (February 4, 2026)
1. **Migrated to google.genai** - Updated from deprecated `google.generativeai` to new `google.genai` package
2. **Fixed superuser login** - Superusers can now login with username and navigate all sections
3. **Updated requirements.txt** - Added `google-genai>=1.0.0` and `django-ckeditor-5>=0.2.0`
4. **Improved access control** - Superusers/staff automatically have admin and content access
5. **Created Runapp_Readme.md** - Comprehensive guide for running the app

### Pending Features (Future Releases)
- [ ] Lesson resource downloads
- [ ] Quiz functionality
- [ ] Video lesson support
- [ ] Certificate generation
- [ ] Social login (Google, GitHub)
- [ ] Multi-language support

### Known Issues/Warnings
1. **CKEditor Warning** - django-ckeditor (v4) is still installed. Consider removing in favor of django-ckeditor-5.

### Testing Status
- [x] Django system checks pass
- [x] All URL patterns resolve correctly (14 tested)
- [x] All templates load without errors (8 tested)
- [x] Static files collection works
- [x] Database migrations applied
- [x] Login works for both username and email

### Deployment Readiness
- **Development:** Ready - Use `python manage.py runserver`
- **Production:** Ready - Configure PythonAnywhere with PostgreSQL

### Documentation
- [x] PRD_YoCode_v2.md - Technical specifications
- [x] Runapp_Readme.md - User guide for running the app
- [x] bugs.md - Issue tracking

---

**Document Version:** 2.1
**Template Based On:** Django Foundation PRD Template
**Designed For:** AI-Assisted Django Development
**Production Environment:** PythonAnywhere Pro + PostgreSQL
**AI Integration:** Google Gemini 1.5 Flash
