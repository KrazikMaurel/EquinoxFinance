"""
Administration panel views.
"""
import json
import logging

from django.conf import settings
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.views.generic import TemplateView, ListView, DetailView, CreateView, UpdateView
from django.contrib import messages
from django.contrib.auth.models import User
from django.urls import reverse_lazy, reverse
from django.db.models import Count, Sum, Q
from django.db.models.functions import Coalesce, ExtractMonth, ExtractYear
from django.utils import timezone
from datetime import timedelta, date

from apps.core.mixins import AdminRequiredMixin
from apps.core.rate_limit import RateLimitMixin
from apps.content.models import Lesson, LessonProgress
from apps.payments.models import Payment
from apps.assistant.models import ChatSession, ChatMessage
from apps.notifications.models import EmailNotification
from apps.administration.models import AdminAuditLog

logger = logging.getLogger(__name__)


class AdminDashboardView(AdminRequiredMixin, TemplateView):
    """Admin dashboard with overview statistics."""
    template_name = 'administration/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # User statistics
        total_users = User.objects.count()
        paid_users = User.objects.filter(profile__has_paid=True).count()

        # Get users registered in last 7 days
        week_ago = timezone.now() - timedelta(days=7)
        new_users_week = User.objects.filter(date_joined__gte=week_ago).count()

        # Lesson statistics
        total_lessons = Lesson.objects.count()
        published_lessons = Lesson.objects.filter(status='published').count()

        # Payment statistics
        total_revenue = Payment.objects.filter(
            status='completed'
        ).aggregate(total=Sum('amount'))['total'] or 0

        payments_this_month = Payment.objects.filter(
            status='completed',
            completed_at__month=timezone.now().month,
            completed_at__year=timezone.now().year
        ).count()

        # AI Assistant statistics
        total_chat_messages = ChatMessage.objects.count()
        active_chat_sessions = ChatSession.objects.filter(is_active=True).count()

        # Recent activity
        recent_users = User.objects.order_by('-date_joined')[:5]
        recent_payments = Payment.objects.filter(
            status='completed'
        ).order_by('-completed_at')[:5]

        context.update({
            'total_users': total_users,
            'paid_users': paid_users,
            'new_users_week': new_users_week,
            'total_lessons': total_lessons,
            'published_lessons': published_lessons,
            'total_revenue': total_revenue,
            'payments_this_month': payments_this_month,
            'total_chat_messages': total_chat_messages,
            'active_chat_sessions': active_chat_sessions,
            'recent_users': recent_users,
            'recent_payments': recent_payments,
        })

        return context


class AdminLessonListView(AdminRequiredMixin, ListView):
    """List all lessons for admin."""
    model = Lesson
    template_name = 'administration/lesson_list.html'
    context_object_name = 'lessons'
    ordering = ['number']


class AdminLessonCreateView(AdminRequiredMixin, CreateView):
    """Create a new lesson."""
    model = Lesson
    template_name = 'administration/lesson_create.html'
    fields = [
        'number', 'title', 'subtitle', 'description', 'content',
        'video_url', 'ai_context', 'lesson_type', 'status',
        'estimated_duration', 'order'
    ]
    success_url = reverse_lazy('administration:lesson_list')

    def get_context_data(self, **kwargs):
        from apps.content.lesson_ai_service import TRACK_CHOICES
        context = super().get_context_data(**kwargs)
        context['track_choices'] = TRACK_CHOICES
        # Suggest the next free lesson number so the admin doesn't collide.
        last = Lesson.objects.order_by('-number').first()
        context['suggested_number'] = (last.number + 1) if last else 1
        return context

    def form_valid(self, form):
        messages.success(self.request, 'Leccion creada exitosamente.')
        return super().form_valid(form)


class AdminLessonGenerateView(AdminRequiredMixin, RateLimitMixin, View):
    """POST (AJAX): generate a full lesson draft with Gemini and return it as JSON.

    Powers the "Generar con IA" panel on the create-lesson page. Reuses the same
    Gemini infrastructure as the rest of the platform (see
    apps.content.lesson_ai_service) and assembles design-compliant lesson HTML
    server-side so the result drops straight into the form, ready for production.
    """

    rate_limit_group = 'lesson_generate'
    rate_limit_max = 15
    rate_limit_window = 60
    rate_limit_json = True

    def post(self, request):
        from apps.content.lesson_ai_service import generate_lesson_draft

        try:
            payload = json.loads(request.body or '{}')
        except json.JSONDecodeError:
            payload = request.POST

        topic = (payload.get('topic') or '').strip()
        if not topic:
            return JsonResponse(
                {'success': False, 'error': 'Escribe el tema de la lección antes de generar.'},
                status=400,
            )

        params = {
            'topic': topic[:600],
            'track': payload.get('track') or 'herramientas_vida',
            'duration': payload.get('duration') or '',
        }
        try:
            draft = generate_lesson_draft(params)
        except Exception as exc:
            logger.exception('Lesson AI generation failed: %s', exc)
            return JsonResponse(
                {'success': False, 'error': f'No se pudo generar la lección: {exc}'},
                status=500,
            )

        try:
            AdminAuditLog.log(
                admin_user=request.user,
                action='audit_correction',
                target_user=None,
                details=f"generated_lesson_draft track={draft.get('track')} model={draft.get('gemini_model')}",
                ip_address=request.META.get('REMOTE_ADDR'),
            )
        except Exception as exc:
            logger.warning('Failed to write AdminAuditLog for lesson generation: %s', exc)

        return JsonResponse({
            'success': True,
            'used_fallback': draft.get('used_fallback', False),
            'draft': {
                'title': draft['title'],
                'subtitle': draft['subtitle'],
                'description': draft['description'],
                'content': draft['content'],
                'ai_context': draft['ai_context'],
                'lesson_type': draft['lesson_type'],
                'estimated_duration': draft['estimated_duration'],
            },
        })


class AdminLessonEditView(AdminRequiredMixin, UpdateView):
    """Edit an existing lesson."""
    model = Lesson
    template_name = 'administration/lesson_edit.html'
    fields = [
        'number', 'title', 'subtitle', 'description', 'content',
        'video_url', 'ai_context', 'lesson_type', 'status',
        'estimated_duration', 'order'
    ]
    success_url = reverse_lazy('administration:lesson_list')

    def form_valid(self, form):
        messages.success(self.request, 'Leccion actualizada exitosamente.')
        return super().form_valid(form)


class AdminUserListView(AdminRequiredMixin, ListView):
    """List all users."""
    model = User
    template_name = 'administration/user_list.html'
    context_object_name = 'users'
    ordering = ['-date_joined']
    paginate_by = 20

    def get_queryset(self):
        queryset = super().get_queryset()
        # Filter by search query if provided
        search = self.request.GET.get('search', '')
        if search:
            queryset = queryset.filter(email__icontains=search)
        return queryset


class AdminUserDetailView(AdminRequiredMixin, DetailView):
    """User detail view for admin."""
    model = User
    template_name = 'administration/user_detail.html'
    context_object_name = 'user_obj'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.object

        # v3.14: log admin access to user detail (per Yocode_agent.md §2.2 item 5).
        # Append-only audit row so we can answer "which admin saw which user data,
        # when" if a privacy complaint comes in.
        if user.id != self.request.user.id:  # Don't log self-views
            try:
                AdminAuditLog.log(
                    admin_user=self.request.user,
                    action='viewed_user_detail',
                    target_user=user,
                    details=f'/administracion/usuarios/{user.id}/',
                    ip_address=self.request.META.get('REMOTE_ADDR'),
                )
            except Exception as exc:
                # Audit logging must never break the page render. Log + swallow.
                logger.warning('Failed to write AdminAuditLog: %s', exc)

        # Get user's progress
        progress = LessonProgress.objects.filter(user=user)
        completed_lessons = progress.filter(is_completed=True).count()

        # Get user's payments
        payments = Payment.objects.filter(user=user).order_by('-created_at')

        # Get user's chat sessions. Annotate `is_recent` (activity in last 7 days)
        # so the admin pill conveys real information instead of the misleading
        # `is_active` flag that's never set to False (per Yocode_agent.md §2.1).
        recent_threshold = timezone.now() - timedelta(days=7)
        chat_sessions = list(
            ChatSession.objects.filter(user=user).order_by('-updated_at')[:5]
        )
        for session in chat_sessions:
            session.is_recent = session.updated_at >= recent_threshold

        context.update({
            'progress': progress,
            'completed_lessons': completed_lessons,
            'payments': payments,
            'chat_sessions': chat_sessions,
        })

        return context


class AdminAnalyticsView(AdminRequiredMixin, TemplateView):
    """Analytics dashboard."""
    template_name = 'administration/analytics.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # User registration over time (last 30 days).
        # Each entry includes a `bar_height` percentage (normalized to the period's max)
        # so the template doesn't have to compute pixel heights with brittle inline math.
        # `is_today` flags the latest day for visual emphasis.
        thirty_days_ago = timezone.now() - timedelta(days=30)
        today = timezone.now().date()
        daily_registrations = []
        for i in range(30):
            day_date = thirty_days_ago + timedelta(days=i)
            count = User.objects.filter(date_joined__date=day_date.date()).count()
            daily_registrations.append({
                'date': day_date.strftime('%Y-%m-%d'),
                'date_short': day_date.strftime('%d %b').lower().replace('.', ''),
                'count': count,
                'is_today': day_date.date() == today,
                'bar_height': 0,  # filled in below
            })

        # Normalize bar heights to a 4–100 percentage range so even the "0 user" days
        # are visible as a baseline tick rather than disappearing entirely.
        max_count = max((d['count'] for d in daily_registrations), default=0)
        for d in daily_registrations:
            if max_count > 0 and d['count'] > 0:
                d['bar_height'] = max(8, round(d['count'] / max_count * 100))
            else:
                d['bar_height'] = 4

        # Summary stats for the registration chart card.
        total_30d = sum(d['count'] for d in daily_registrations)
        avg_per_day = round(total_30d / 30, 1) if total_30d else 0
        peak_day = max(daily_registrations, key=lambda d: d['count']) if daily_registrations else None

        # Lesson completion rates
        lessons = Lesson.objects.filter(status='published').order_by('number')
        lesson_completion = []
        total_paid_users = User.objects.filter(profile__has_paid=True).count()

        for lesson in lessons:
            completed = LessonProgress.objects.filter(
                lesson=lesson,
                is_completed=True
            ).count()
            rate = (completed / total_paid_users * 100) if total_paid_users > 0 else 0
            lesson_completion.append({
                'lesson': lesson,
                'completed': completed,
                'rate': rate,
            })

        # Revenue over time (from platform launch Feb 2026 to current month)
        monthly_revenue = []
        launch_year = 2026
        launch_month = 2  # February

        current_date = timezone.now()
        current_year = current_date.year
        current_month = current_date.month

        # Generate months from launch date to current month
        year = launch_year
        month = launch_month

        month_names = ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun',
                      'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic']

        while (year < current_year) or (year == current_year and month <= current_month):
            # Use completed_at if available, fall back to created_at for payments
            # where completed_at is NULL
            month_payments = Payment.objects.filter(
                status='completed',
            ).annotate(
                effective_date=Coalesce('completed_at', 'created_at')
            ).filter(
                effective_date__month=month,
                effective_date__year=year,
            )
            revenue = month_payments.aggregate(total=Sum('amount'))['total'] or 0
            payment_count = month_payments.count()

            month_label = f"{month_names[month-1]} {year}"

            monthly_revenue.append({
                'month': month_label,
                'month_short': month_names[month-1],
                'year': year,
                'revenue': float(revenue),
                'payment_count': payment_count,
                'bar_height': 0,  # Will be calculated below
            })

            # Move to next month
            month += 1
            if month > 12:
                month = 1
                year += 1

        # Calculate revenue summary stats
        # Use direct query for total revenue (same as dashboard) to ensure consistency
        total_revenue_all = float(
            Payment.objects.filter(status='completed').aggregate(
                total=Sum('amount')
            )['total'] or 0
        )
        total_payments_all = Payment.objects.filter(status='completed').count()
        max_revenue = max((m['revenue'] for m in monthly_revenue), default=0)

        # Calculate bar heights as percentages (2% min for zero values)
        for m in monthly_revenue:
            if max_revenue > 0 and m['revenue'] > 0:
                m['bar_height'] = round(m['revenue'] / max_revenue * 100)
            else:
                m['bar_height'] = 2

        context.update({
            'daily_registrations': daily_registrations,
            'registrations_total_30d': total_30d,
            'registrations_avg_per_day': avg_per_day,
            'registrations_peak_day': peak_day,
            'registrations_max_count': max_count,
            'lesson_completion': lesson_completion,
            'monthly_revenue': monthly_revenue,
            'max_revenue': max_revenue,
            'total_revenue_all': total_revenue_all,
            'total_payments_all': total_payments_all,
        })

        return context


# =============================================================================
# Communication panel (v3.13): admin-driven broadcast emails
# =============================================================================

# Template registry: each pre-created template is a dict with metadata + the
# email_service function reference resolved lazily (string name) so importing
# this module doesn't trigger circular imports with notifications.email_service.
COMMUNICATION_TEMPLATES = [
    {
        # v3.15: one-click "lesson just got published" announcement. Admin only
        # picks the published lesson; everything else (subject, title, body, CTA)
        # is pre-populated from the Lesson model. Recipients = ALL active users
        # (admins included) so the admin gets a copy as confirmation.
        # v3.29: the lesson picker now only shows lessons that have NEVER been
        # announced before, so it's impossible to send the same announcement
        # twice by accident.
        'key': 'lesson_published',
        'name': 'Anunciar nueva lección publicada',
        'description': 'Elige una lección en Borrador: al enviar el aviso, la lección se publica automáticamente y se notifica a TODOS los usuarios activos (te incluye a ti).',
        'icon_color': 'emerald',
        'service_func': 'send_new_lessons_announcement_email',
        'default_audience': 'all',
        'fields': [
            {'name': 'lesson_id', 'label': 'Lección a anunciar', 'placeholder': '', 'type': 'lesson_select', 'required': True},
        ],
        'is_lesson_picker': True,
        'audience_locked': True,
    },
    {
        # v3.29: the canonical free-form admin notification. Replaces the
        # removed "new_lessons" and "free_pass_expiring" entries. Use this to
        # warn users about a platform problem, an upcoming maintenance window,
        # or any general update that doesn't fit a pre-built template.
        'key': 'admin_broadcast',
        'name': 'Notificar a los usuarios',
        'description': 'Envía un mensaje libre para informar de un problema en la plataforma o cualquier aviso general.',
        'icon_color': 'purple',
        'service_func': 'send_admin_broadcast_email',
        'default_audience': 'all',
        'fields': [
            {'name': 'subject', 'label': 'Asunto', 'placeholder': 'Asunto del correo', 'type': 'text', 'required': True},
            {'name': 'body_html', 'label': 'Mensaje (HTML permitido)', 'placeholder': '<p>Hola,</p><p>...</p>', 'type': 'textarea', 'required': True},
            {'name': 'cta_url', 'label': 'URL del botón (opcional)', 'placeholder': 'https://yocode.mx/...', 'type': 'url', 'required': False},
            {'name': 'cta_label', 'label': 'Texto del botón (opcional)', 'placeholder': 'Ver más', 'type': 'text', 'required': False},
        ],
    },
]


class AdminCommunicationView(AdminRequiredMixin, TemplateView):
    """
    Communication center: shows the available pre-created email templates and
    the user-selection UI. The admin picks a template, picks recipients, and
    posts the form to AdminCommunicationSendView.

    Audience filters available:
      - 'all'        — every registered user
      - 'paid'       — users with profile.has_paid=True
      - 'free_pass'  — users with profile.has_paid=True but no Payment record
                       (received free access during the MVP phase)
      - 'unpaid'     — registered users who haven't completed payment
      - 'individual' — admin manually picks specific users
    """
    template_name = 'administration/communication.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Audience counts (for the audience picker UI)
        all_users = User.objects.filter(is_active=True).count()
        paid_users = User.objects.filter(is_active=True, profile__has_paid=True).count()
        unpaid_users = User.objects.filter(is_active=True, profile__has_paid=False).count()
        # "Free pass" users: marked has_paid but with no completed Payment record
        free_pass_users = User.objects.filter(
            is_active=True,
            profile__has_paid=True,
        ).exclude(
            id__in=Payment.objects.filter(status='completed').values('user_id')
        ).count()
        # v3.28+v3.29: free-trial counts.
        # - Active: trial flag on AND end date in future.
        # - Expired: ever-trialed (has a free_trial_started_at) AND end date
        #   in past AND not paid. We filter by `free_trial_started_at` rather
        #   than `is_free_trial=True` so users keep counting after the
        #   nightly `expire_free_trials` command flips `is_free_trial=False`
        #   to deactivate the account.
        now = timezone.now()
        free_trial_active_users = User.objects.filter(
            is_active=True,
            profile__is_free_trial=True,
            profile__free_trial_ends_at__gt=now,
        ).count()
        free_trial_expired_users = User.objects.filter(
            is_active=True,
            profile__free_trial_started_at__isnull=False,
            profile__free_trial_ends_at__lte=now,
            profile__has_paid=False,
        ).count()

        # Recent broadcasts log (last 10). v3.29: the page now only exposes
        # lesson_published + admin_broadcast templates, but the log still
        # reads historical types so older sends (free_pass_expiring,
        # free_trial_expired sent automatically) remain visible.
        recent_broadcasts = EmailNotification.objects.filter(
            notification_type__in=[
                'admin_broadcast', 'new_lessons_announcement',
                'free_pass_expiring', 'free_trial_expired',
            ],
        ).order_by('-created_at')[:10]

        # User list for the "individual" audience selector (paginated lightly: top 100 by email)
        user_list = User.objects.filter(is_active=True).order_by('email').values(
            'id', 'email', 'first_name', 'last_name', 'profile__has_paid'
        )[:100]

        # v3.30: the "Anunciar nueva lección publicada" picker now lists
        # lessons in `status='draft'` (Borrador) — these are the lessons
        # *pending* publication. When the admin selects one and submits, the
        # send view flips the lesson to `published` AND dispatches the
        # announcement in a single action. This replaces the v3.29 behavior
        # (which listed already-published lessons and required the admin to
        # publish first from the Lecciones page), removing the two-step
        # workflow and the risk of forgetting to announce after publishing.
        #
        # Context variable name kept as `published_lessons` for template
        # compatibility; conceptually it now holds "lessons eligible to be
        # announced" (drafts only).
        published_lessons = Lesson.objects.filter(
            status='draft',
        ).order_by('-updated_at', '-number')

        context.update({
            'templates': COMMUNICATION_TEMPLATES,
            'audience_counts': {
                'all': all_users,
                'paid': paid_users,
                'unpaid': unpaid_users,
                'free_pass': free_pass_users,
                'free_trial_active': free_trial_active_users,
                'free_trial_expired': free_trial_expired_users,
            },
            'recent_broadcasts': recent_broadcasts,
            'user_list': user_list,
            'published_lessons': published_lessons,
        })
        return context


class AdminCommunicationSendView(AdminRequiredMixin, View):
    """
    Process a broadcast send. Reads the template key + audience selection +
    optional template fields, resolves the recipient queryset, and dispatches
    one email per recipient through the corresponding email_service function.

    Production-ready safeguards:
      - Confirms the admin posted the form (not a stray GET).
      - Validates the template key is one we know about.
      - Validates required fields per the template's field schema.
      - Caps the audience size per request to MAX_RECIPIENTS_PER_SEND
        (currently 1000) to prevent runaway mass-sends.
      - Logs every send attempt to EmailNotification (one row per recipient).
      - Returns a clear success/error message to the admin via Django messages.
    """
    MAX_RECIPIENTS_PER_SEND = 1000

    def post(self, request):
        from apps.notifications import email_service

        # 1. Resolve the template
        template_key = request.POST.get('template_key', '')
        template = next((t for t in COMMUNICATION_TEMPLATES if t['key'] == template_key), None)
        if not template:
            messages.error(request, 'Plantilla no válida.')
            return redirect('administration:communication')

        # 2. Validate required fields
        field_values = {}
        for field in template['fields']:
            value = request.POST.get(field['name'], '').strip()
            if field.get('required') and not value:
                messages.error(request, f'El campo "{field["label"]}" es obligatorio.')
                return redirect('administration:communication')
            field_values[field['name']] = value

        # 2b. v3.15: Lesson-picker template resolves lesson_id -> Lesson and
        # passes it to the email service via the `lesson` kwarg. The
        # subject + title + body are auto-built from the Lesson model so
        # the admin only picks the lesson and clicks send.
        #
        # v3.30: the picker now lists DRAFT (Borrador) lessons. On submit we
        # publish the lesson (status -> 'published', published_at = now)
        # before dispatching the announcement. One action = publish + notify.
        if template.get('is_lesson_picker'):
            try:
                lesson_id = int(field_values.pop('lesson_id', '') or 0)
            except (TypeError, ValueError):
                lesson_id = 0
            lesson = Lesson.objects.filter(
                id=lesson_id, status='draft',
            ).first()
            if not lesson:
                messages.error(
                    request,
                    'La lección seleccionada no existe o ya fue publicada. '
                    'Vuelve a la lista y elige una lección en estado Borrador.',
                )
                return redirect('administration:communication')
            lesson.status = 'published'
            if not lesson.published_at:
                lesson.published_at = timezone.now()
            lesson.save(update_fields=['status', 'published_at'])
            field_values = {'lesson': lesson}

        # 3. Resolve the audience. For audience_locked templates (e.g. the
        # lesson-published announcement) we ignore any audience the form
        # tried to override with: it MUST go to all active users.
        if template.get('audience_locked'):
            audience = template['default_audience']
        else:
            audience = request.POST.get('audience', template['default_audience'])
        recipients = self._resolve_audience(audience, request.POST.getlist('user_ids'))

        if not recipients.exists():
            messages.warning(request, 'No hay destinatarios para esta selección.')
            return redirect('administration:communication')

        recipient_count = recipients.count()
        if recipient_count > self.MAX_RECIPIENTS_PER_SEND:
            messages.error(
                request,
                f'Demasiados destinatarios ({recipient_count}). Máximo {self.MAX_RECIPIENTS_PER_SEND} '
                'por envío. Filtra la audiencia o divide en varios envíos.',
            )
            return redirect('administration:communication')

        # 4. Dispatch
        service_func = getattr(email_service, template['service_func'])
        sent = 0
        failed = 0
        for user in recipients:
            try:
                notification = service_func(user, **field_values) if field_values else service_func(user)
                if notification and notification.sent:
                    sent += 1
                else:
                    failed += 1
            except Exception as exc:
                logger.exception(
                    'Admin broadcast failed for user %s (template=%s): %s',
                    user.id, template_key, exc,
                )
                failed += 1

        # 5. Audit log (append-only, never breaks the response). For the
        # lesson-picker flow we record which lesson was announced so we can
        # later confirm we never duplicate-announced the same lesson.
        try:
            details = f'template={template_key} audience={audience} sent={sent} failed={failed}'
            if template.get('is_lesson_picker') and field_values.get('lesson'):
                details += f' lesson_id={field_values["lesson"].id} lesson_number={field_values["lesson"].number}'
            AdminAuditLog.log(
                admin_user=request.user,
                action='sent_broadcast',
                target_user=None,
                details=details,
                ip_address=request.META.get('REMOTE_ADDR'),
            )
        except Exception as exc:
            logger.warning('Failed to write AdminAuditLog for broadcast: %s', exc)

        # 6. Report
        if sent and not failed:
            messages.success(request, f'Correo enviado a {sent} usuario{"s" if sent != 1 else ""}.')
        elif sent and failed:
            messages.warning(request, f'Enviado a {sent} usuarios. {failed} fallaron (revisa los logs).')
        else:
            messages.error(request, f'Ningún correo se envió ({failed} fallaron). Revisa los logs.')

        return redirect('administration:communication')

    def _resolve_audience(self, audience, user_ids):
        """Translate an audience filter key + optional user_ids list to a User queryset."""
        base = User.objects.filter(is_active=True)

        if audience == 'all':
            return base
        if audience == 'paid':
            return base.filter(profile__has_paid=True)
        if audience == 'unpaid':
            return base.filter(profile__has_paid=False)
        if audience == 'free_pass':
            return base.filter(profile__has_paid=True).exclude(
                id__in=Payment.objects.filter(status='completed').values('user_id')
            )
        # v3.28: free-trial cohorts
        if audience == 'free_trial_active':
            return base.filter(
                profile__is_free_trial=True,
                profile__free_trial_ends_at__gt=timezone.now(),
            )
        if audience == 'free_trial_expired':
            # v3.29: filter by free_trial_started_at so we still capture
            # users whose trial has been auto-deactivated by the nightly
            # `expire_free_trials` command (which flips is_free_trial=False).
            return base.filter(
                profile__free_trial_started_at__isnull=False,
                profile__free_trial_ends_at__lte=timezone.now(),
                profile__has_paid=False,
            )
        if audience == 'individual':
            return base.filter(id__in=user_ids)
        # Unknown audience key: send to nobody
        return User.objects.none()


# =============================================================================
# v3.26 — Franchise inquiry management ("Solicitudes" tab)
#
# - AdminFranchiseListView: paginated list of FranchiseInquiry leads with
#   filters by plan / handled.
# - AdminFranchiseDetailView: full lead detail + list of generated proposals
#   + "Generar propuesta con IA" button.
# - AdminFranchiseGenerateProposalView: POST-only, calls Gemini to generate
#   a structured proposal and persists a FranchiseProposal row.
# - AdminFranchiseProposalPDFView: streams the proposal as a downloadable
#   PDF named after the lead's full_name + organization.
# =============================================================================
class AdminFranchiseListView(AdminRequiredMixin, ListView):
    """List all franchise inquiries with filters."""
    template_name = 'administration/franchise_list.html'
    context_object_name = 'inquiries'
    paginate_by = 25

    def get_queryset(self):
        from apps.landing.models import FranchiseInquiry
        qs = FranchiseInquiry.objects.all().order_by('-created_at')
        plan = self.request.GET.get('plan', '').strip().lower()
        if plan:
            qs = qs.filter(plan_interest=plan)
        handled = self.request.GET.get('handled', '').strip().lower()
        if handled in ('yes', 'true', '1'):
            qs = qs.filter(handled=True)
        elif handled in ('no', 'false', '0'):
            qs = qs.filter(handled=False)
        return qs

    def get_context_data(self, **kwargs):
        from apps.landing.models import FranchiseInquiry
        ctx = super().get_context_data(**kwargs)
        all_inquiries = FranchiseInquiry.objects.all()
        ctx.update({
            'total_count': all_inquiries.count(),
            'unhandled_count': all_inquiries.filter(handled=False).count(),
            'with_proposal_count': all_inquiries.filter(proposals__isnull=False).distinct().count(),
            'plan_choices': FranchiseInquiry.PLAN_CHOICES,
            'active_plan_filter': self.request.GET.get('plan', ''),
            'active_handled_filter': self.request.GET.get('handled', ''),
        })
        return ctx


class AdminFranchiseDetailView(AdminRequiredMixin, DetailView):
    """Show a single inquiry's full details + its generated proposals."""
    template_name = 'administration/franchise_detail.html'
    context_object_name = 'inquiry'

    def get_queryset(self):
        from apps.landing.models import FranchiseInquiry
        return FranchiseInquiry.objects.all()

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['proposals'] = self.object.proposals.all().order_by('-created_at')
        return ctx


class AdminFranchiseGenerateProposalView(AdminRequiredMixin, View):
    """POST: generate a new AI proposal for a given FranchiseInquiry.

    Calls Gemini via apps.landing.proposal_service.generate_proposal_for_inquiry,
    falls back to a deterministic default proposal on failure, and writes a
    FranchiseProposal row. Redirects back to the detail view with a Django
    message indicating success or fallback.
    """

    def post(self, request, pk):
        from apps.landing.models import FranchiseInquiry
        from apps.landing.proposal_service import generate_proposal_for_inquiry

        inquiry = get_object_or_404(FranchiseInquiry, pk=pk)
        try:
            proposal = generate_proposal_for_inquiry(inquiry, generated_by=request.user)
        except Exception as exc:
            logger.exception('Failed to generate proposal for inquiry %s: %s', inquiry.id, exc)
            messages.error(request, f'No se pudo generar la propuesta: {exc}')
            return redirect('administration:franchise_detail', pk=inquiry.pk)

        if proposal.gemini_model == 'fallback':
            messages.warning(
                request,
                'Propuesta generada con plantilla de respaldo (Gemini no respondió). '
                'Revisa y edita los detalles antes de enviarla al cliente.',
            )
        else:
            messages.success(
                request,
                f'Propuesta generada con {proposal.gemini_model}. Revisa el contenido y descarga el PDF.',
            )
        # Audit log (append-only, swallow errors)
        try:
            AdminAuditLog.log(
                admin_user=request.user,
                action='audit_correction',
                target_user=None,
                details=f'generated_franchise_proposal proposal_id={proposal.id} inquiry_id={inquiry.id}',
                ip_address=request.META.get('REMOTE_ADDR'),
            )
        except Exception as exc:
            logger.warning('Failed to write AdminAuditLog for proposal generation: %s', exc)

        return redirect('administration:franchise_detail', pk=inquiry.pk)


class AdminFranchiseRefineProposalView(AdminRequiredMixin, View):
    """v3.68: POST: refine an existing franchise proposal with admin instructions.

    Mirrors `AdminMVPRefineProposalView` for the franchise pipeline. Reads
    `instructions` from POST, asks Gemini to refine, persists a new
    FranchiseProposal row (preserves history). On failure the original
    proposal stays intact and the admin sees a Spanish-language error.
    """

    def post(self, request, pk, proposal_pk):
        from apps.landing.models import FranchiseInquiry, FranchiseProposal
        from apps.landing.proposal_service import refine_proposal_for_inquiry

        inquiry = get_object_or_404(FranchiseInquiry, pk=pk)
        proposal = get_object_or_404(FranchiseProposal, pk=proposal_pk, inquiry=inquiry)
        instructions = (request.POST.get('instructions') or '').strip()

        if not instructions:
            messages.error(
                request,
                'Escribe las instrucciones de mejora antes de enviar el formulario.',
            )
            return redirect('administration:franchise_detail', pk=inquiry.pk)

        try:
            refined = refine_proposal_for_inquiry(
                proposal=proposal,
                instructions=instructions,
                refined_by=request.user,
            )
        except Exception as exc:
            logger.exception(
                'Failed to refine franchise proposal %s for inquiry %s: %s',
                proposal.id, inquiry.id, exc,
            )
            messages.error(
                request,
                f'No se pudo refinar la propuesta con IA: {exc}. '
                'La propuesta original sigue intacta.'
            )
            return redirect('administration:franchise_detail', pk=inquiry.pk)

        messages.success(
            request,
            f'Propuesta refinada con {refined.gemini_model}. '
            f'Se creó una nueva versión (#{refined.id}); la original (#{proposal.id}) '
            'sigue disponible más abajo.',
        )

        try:
            AdminAuditLog.log(
                admin_user=request.user,
                action='audit_correction',
                target_user=None,
                details=(
                    f'refined_franchise_proposal source_proposal_id={proposal.id} '
                    f'new_proposal_id={refined.id} inquiry_id={inquiry.id} '
                    f'instructions_length={len(instructions)}'
                ),
                ip_address=request.META.get('REMOTE_ADDR'),
            )
        except Exception as exc:
            logger.warning('Failed to write AdminAuditLog for franchise proposal refinement: %s', exc)

        return redirect('administration:franchise_detail', pk=inquiry.pk)


class AdminFranchiseProposalPDFView(AdminRequiredMixin, View):
    """GET: stream the proposal PDF named after the lead.

    Filename: '{slug}-yocode-propuesta.pdf' so the admin can drop it
    directly into a reply email without renaming.
    """

    def get(self, request, pk):
        from apps.landing.models import FranchiseProposal
        from apps.landing.proposal_pdf import render_proposal_pdf

        proposal = get_object_or_404(FranchiseProposal, pk=pk)
        try:
            pdf_bytes = render_proposal_pdf(proposal)
        except Exception as exc:
            logger.exception('Failed to render proposal PDF %s: %s', proposal.id, exc)
            messages.error(request, f'No se pudo generar el PDF: {exc}')
            return redirect('administration:franchise_detail', pk=proposal.inquiry.pk)

        filename = f'{proposal.filename_slug}-yocode-propuesta.pdf'
        response = HttpResponse(pdf_bytes, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response


class AdminFranchiseSendProposalView(AdminRequiredMixin, View):
    """v3.29: send the generated proposal directly from the platform.

    Flow:
      - GET: render a preview screen (`administration/franchise_send_proposal.html`)
        showing the recipient, attachment filename, default subject, default
        body preview and an editable "mensaje del equipo" textarea so the
        admin can tweak the email tone before sending.
      - POST: render the PDF, dispatch the email via
        `email_service.send_franchise_proposal_email`, mark the inquiry as
        handled, write an audit log entry, and redirect back to the detail
        page with a success/error flash.
    """

    def get(self, request, pk, proposal_pk):
        from apps.landing.models import FranchiseInquiry, FranchiseProposal

        inquiry = get_object_or_404(FranchiseInquiry, pk=pk)
        proposal = get_object_or_404(FranchiseProposal, pk=proposal_pk, inquiry=inquiry)
        first_name = inquiry.full_name.split()[0] if inquiry.full_name else 'amigo'

        ctx = {
            'inquiry': inquiry,
            'proposal': proposal,
            'first_name': first_name,
            'organization': inquiry.organization or '',
            'recommended_plan_display': proposal.get_recommended_plan_display(),
            'subject_preview': f'Tu propuesta personalizada de Equinox Finance: {proposal.title}',
            'attachment_filename': f'{proposal.filename_slug}-yocode-propuesta.pdf',
            'sender_email': settings.DEFAULT_FROM_EMAIL,
        }
        return render(request, 'administration/franchise_send_proposal.html', ctx)

    def post(self, request, pk, proposal_pk):
        from apps.landing.models import FranchiseInquiry, FranchiseProposal
        from apps.landing.proposal_pdf import render_proposal_pdf
        from apps.notifications import email_service

        inquiry = get_object_or_404(FranchiseInquiry, pk=pk)
        proposal = get_object_or_404(FranchiseProposal, pk=proposal_pk, inquiry=inquiry)

        custom_message = request.POST.get('custom_message', '').strip()

        try:
            pdf_bytes = render_proposal_pdf(proposal)
        except Exception as exc:
            logger.exception('Failed to render proposal PDF %s: %s', proposal.id, exc)
            messages.error(request, f'No se pudo generar el PDF: {exc}')
            return redirect('administration:franchise_detail', pk=inquiry.pk)

        # v3.67 guard: see AdminMVPSendProposalView for context.
        if not pdf_bytes:
            logger.error('Franchise proposal PDF %s rendered as empty bytes', proposal.id)
            messages.error(
                request,
                'No se pudo generar el PDF de la propuesta (resultado vacío). '
                'Revisa los datos de la propuesta y vuelve a intentarlo.'
            )
            return redirect('administration:franchise_detail', pk=inquiry.pk)

        try:
            notification = email_service.send_franchise_proposal_email(
                inquiry=inquiry,
                proposal=proposal,
                custom_message=custom_message,
                pdf_bytes=pdf_bytes,
            )
        except Exception as exc:
            logger.exception('Failed to send franchise proposal email %s: %s', proposal.id, exc)
            messages.error(request, f'No se pudo enviar el correo: {exc}')
            return redirect('administration:franchise_detail', pk=inquiry.pk)

        if notification and notification.sent:
            # Flip handled flag — only after a confirmed successful send.
            if not inquiry.handled:
                inquiry.handled = True
                inquiry.save(update_fields=['handled'])
            messages.success(
                request,
                f'Propuesta enviada a {inquiry.email}. La solicitud quedó marcada como atendida.',
            )
        else:
            error_msg = notification.error_message if notification else 'Sin detalle.'
            messages.error(request, f'No se pudo enviar el correo: {error_msg}')
            return redirect('administration:franchise_detail', pk=inquiry.pk)

        try:
            AdminAuditLog.log(
                admin_user=request.user,
                action='sent_broadcast',
                target_user=None,
                details=(
                    f'sent_franchise_proposal proposal_id={proposal.id} '
                    f'inquiry_id={inquiry.id} recipient={inquiry.email}'
                ),
                ip_address=request.META.get('REMOTE_ADDR'),
            )
        except Exception as exc:
            logger.warning('Failed to write AdminAuditLog for proposal send: %s', exc)

        return redirect('administration:franchise_detail', pk=inquiry.pk)


# =============================================================================
# v3.53 — Admin lists for the new MVP + Contact tabs
# =============================================================================

class AdminMVPListView(AdminRequiredMixin, ListView):
    """v3.53: list of MVP-build inquiries from /mvp/contacto/."""
    template_name = 'administration/mvp_list.html'
    context_object_name = 'inquiries'
    paginate_by = 25

    def get_queryset(self):
        from apps.landing.models import MVPInquiry
        qs = MVPInquiry.objects.all().order_by('-created_at')
        stage = self.request.GET.get('stage', '').strip().lower()
        if stage:
            qs = qs.filter(stage=stage)
        handled = self.request.GET.get('handled', '').strip().lower()
        if handled in ('yes', 'true', '1'):
            qs = qs.filter(handled=True)
        elif handled in ('no', 'false', '0'):
            qs = qs.filter(handled=False)
        return qs

    def get_context_data(self, **kwargs):
        from apps.landing.models import MVPInquiry
        ctx = super().get_context_data(**kwargs)
        all_inquiries = MVPInquiry.objects.all()
        ctx.update({
            'total_count': all_inquiries.count(),
            'unhandled_count': all_inquiries.filter(handled=False).count(),
            # v3.58: mirror franchise list — show how many leads have at least
            # one AI proposal generated so the admin sees the funnel at a glance.
            'with_proposal_count': all_inquiries.filter(proposals__isnull=False).distinct().count(),
            'stage_choices': MVPInquiry.STAGE_CHOICES,
            'active_stage_filter': self.request.GET.get('stage', ''),
            'active_handled_filter': self.request.GET.get('handled', ''),
        })
        return ctx


class AdminMVPDetailView(AdminRequiredMixin, DetailView):
    """v3.53: full detail page for an MVP inquiry.

    v3.54: now also lists the AI-generated `MVPProposal`s linked to the
    inquiry so the admin can re-download or re-send them.
    """
    template_name = 'administration/mvp_detail.html'
    context_object_name = 'inquiry'

    def get_queryset(self):
        from apps.landing.models import MVPInquiry
        return MVPInquiry.objects.all()

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['proposals'] = self.object.proposals.all().order_by('-created_at')
        return ctx


class AdminMVPToggleHandledView(AdminRequiredMixin, View):
    """v3.53: toggle the handled flag on an MVPInquiry."""

    def post(self, request, pk):
        from apps.landing.models import MVPInquiry
        inquiry = get_object_or_404(MVPInquiry, pk=pk)
        inquiry.handled = not inquiry.handled
        inquiry.save(update_fields=['handled'])
        return redirect('administration:mvp_detail', pk=inquiry.pk)


# =============================================================================
# v3.54 — MVP AI proposal generation + PDF + email send
#
# Mirrors the franchise proposal flow (v3.26 / v3.29). Three views:
#   - AdminMVPGenerateProposalView: POST, calls Gemini and persists an
#     MVPProposal row for the inquiry.
#   - AdminMVPProposalPDFView: GET, streams the proposal as a downloadable PDF.
#   - AdminMVPSendProposalView: GET previews + POST sends the proposal email
#     with the PDF attached and flips inquiry.handled = True.
# =============================================================================

class AdminMVPGenerateProposalView(AdminRequiredMixin, View):
    """POST: generate a new AI proposal for a given MVPInquiry."""

    def post(self, request, pk):
        from apps.landing.models import MVPInquiry
        from apps.landing.mvp_proposal_service import generate_mvp_proposal_for_inquiry

        inquiry = get_object_or_404(MVPInquiry, pk=pk)
        try:
            proposal = generate_mvp_proposal_for_inquiry(inquiry, generated_by=request.user)
        except Exception as exc:
            logger.exception('Failed to generate MVP proposal for inquiry %s: %s', inquiry.id, exc)
            messages.error(request, f'No se pudo generar la propuesta: {exc}')
            return redirect('administration:mvp_detail', pk=inquiry.pk)

        if proposal.gemini_model == 'fallback':
            messages.warning(
                request,
                'Propuesta generada con plantilla de respaldo (Gemini no respondió). '
                'Revisa y edita los detalles antes de enviarla al founder.',
            )
        else:
            messages.success(
                request,
                f'Propuesta generada con {proposal.gemini_model}. Revisa el contenido y descarga el PDF.',
            )
        try:
            AdminAuditLog.log(
                admin_user=request.user,
                action='audit_correction',
                target_user=None,
                details=f'generated_mvp_proposal proposal_id={proposal.id} inquiry_id={inquiry.id}',
                ip_address=request.META.get('REMOTE_ADDR'),
            )
        except Exception as exc:
            logger.warning('Failed to write AdminAuditLog for MVP proposal generation: %s', exc)

        return redirect('administration:mvp_detail', pk=inquiry.pk)


class AdminMVPRefineProposalView(AdminRequiredMixin, View):
    """v3.68: POST: refine an existing MVP proposal with admin instructions.

    Reads `instructions` from POST (free-form Spanish text from the textarea
    rendered under each proposal in mvp_detail.html) and asks Gemini to
    produce a refined version. Creates a NEW MVPProposal row so the admin
    can compare and revert if needed. Failures surface a Spanish-language
    error message so the admin knows the refinement didn't apply.
    """

    def post(self, request, pk, proposal_pk):
        from apps.landing.models import MVPInquiry, MVPProposal
        from apps.landing.mvp_proposal_service import refine_mvp_proposal_for_inquiry

        inquiry = get_object_or_404(MVPInquiry, pk=pk)
        proposal = get_object_or_404(MVPProposal, pk=proposal_pk, inquiry=inquiry)
        instructions = (request.POST.get('instructions') or '').strip()

        if not instructions:
            messages.error(
                request,
                'Escribe las instrucciones de mejora antes de enviar el formulario.',
            )
            return redirect('administration:mvp_detail', pk=inquiry.pk)

        try:
            refined = refine_mvp_proposal_for_inquiry(
                proposal=proposal,
                instructions=instructions,
                refined_by=request.user,
            )
        except Exception as exc:
            logger.exception(
                'Failed to refine MVP proposal %s for inquiry %s: %s',
                proposal.id, inquiry.id, exc,
            )
            messages.error(
                request,
                f'No se pudo refinar la propuesta con IA: {exc}. '
                'La propuesta original sigue intacta.'
            )
            return redirect('administration:mvp_detail', pk=inquiry.pk)

        messages.success(
            request,
            f'Propuesta refinada con {refined.gemini_model}. '
            f'Se creó una nueva versión (#{refined.id}); la original (#{proposal.id}) '
            'sigue disponible más abajo.',
        )

        try:
            AdminAuditLog.log(
                admin_user=request.user,
                action='audit_correction',
                target_user=None,
                details=(
                    f'refined_mvp_proposal source_proposal_id={proposal.id} '
                    f'new_proposal_id={refined.id} inquiry_id={inquiry.id} '
                    f'instructions_length={len(instructions)}'
                ),
                ip_address=request.META.get('REMOTE_ADDR'),
            )
        except Exception as exc:
            logger.warning('Failed to write AdminAuditLog for MVP proposal refinement: %s', exc)

        return redirect('administration:mvp_detail', pk=inquiry.pk)


class AdminMVPProposalPDFView(AdminRequiredMixin, View):
    """GET: stream the MVP proposal PDF named after the lead."""

    def get(self, request, pk):
        from apps.landing.models import MVPProposal
        from apps.landing.mvp_proposal_pdf import render_mvp_proposal_pdf

        proposal = get_object_or_404(MVPProposal, pk=pk)
        try:
            pdf_bytes = render_mvp_proposal_pdf(proposal)
        except Exception as exc:
            logger.exception('Failed to render MVP proposal PDF %s: %s', proposal.id, exc)
            messages.error(request, f'No se pudo generar el PDF: {exc}')
            return redirect('administration:mvp_detail', pk=proposal.inquiry.pk)

        filename = f'{proposal.filename_slug}-yocode-mvp-propuesta.pdf'
        response = HttpResponse(pdf_bytes, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response


class AdminMVPSendProposalView(AdminRequiredMixin, View):
    """v3.54: send the generated MVP proposal directly from the platform.

    Flow mirrors `AdminFranchiseSendProposalView`:
      - GET: render a preview screen with editable custom message.
      - POST: render the PDF, dispatch the email, mark the inquiry as
        handled, write an audit log entry, and redirect.
    """

    def get(self, request, pk, proposal_pk):
        from apps.landing.models import MVPInquiry, MVPProposal

        inquiry = get_object_or_404(MVPInquiry, pk=pk)
        proposal = get_object_or_404(MVPProposal, pk=proposal_pk, inquiry=inquiry)
        first_name = inquiry.full_name.split()[0] if inquiry.full_name else 'amigo'

        ctx = {
            'inquiry': inquiry,
            'proposal': proposal,
            'first_name': first_name,
            'company': inquiry.company or '',
            'recommended_plan_display': proposal.get_recommended_plan_display(),
            'subject_preview': f'Tu propuesta de Prototipo de Equinox Finance: {proposal.title}',
            'attachment_filename': f'{proposal.filename_slug}-yocode-mvp-propuesta.pdf',
            'sender_email': settings.DEFAULT_FROM_EMAIL,
        }
        return render(request, 'administration/mvp_send_proposal.html', ctx)

    def post(self, request, pk, proposal_pk):
        from apps.landing.models import MVPInquiry, MVPProposal
        from apps.landing.mvp_proposal_pdf import render_mvp_proposal_pdf
        from apps.notifications import email_service

        inquiry = get_object_or_404(MVPInquiry, pk=pk)
        proposal = get_object_or_404(MVPProposal, pk=proposal_pk, inquiry=inquiry)

        custom_message = request.POST.get('custom_message', '').strip()

        try:
            pdf_bytes = render_mvp_proposal_pdf(proposal)
        except Exception as exc:
            logger.exception('Failed to render MVP proposal PDF %s: %s', proposal.id, exc)
            messages.error(request, f'No se pudo generar el PDF: {exc}')
            return redirect('administration:mvp_detail', pk=inquiry.pk)

        # v3.67 guard: render_mvp_proposal_pdf may silently return empty
        # bytes in some edge cases (e.g., ReportLab choking on a corrupted
        # font cache or a malformed proposal). If we pass empty bytes into
        # Django's EmailMessage.attach() the user sees "content must be
        # provided." with no context. Surface a useful error instead.
        if not pdf_bytes:
            logger.error('MVP proposal PDF %s rendered as empty bytes', proposal.id)
            messages.error(
                request,
                'No se pudo generar el PDF de la propuesta (resultado vacío). '
                'Revisa los datos de la propuesta y vuelve a intentarlo.'
            )
            return redirect('administration:mvp_detail', pk=inquiry.pk)

        try:
            notification = email_service.send_mvp_proposal_email(
                inquiry=inquiry,
                proposal=proposal,
                custom_message=custom_message,
                pdf_bytes=pdf_bytes,
            )
        except Exception as exc:
            logger.exception('Failed to send MVP proposal email %s: %s', proposal.id, exc)
            messages.error(request, f'No se pudo enviar el correo: {exc}')
            return redirect('administration:mvp_detail', pk=inquiry.pk)

        if notification and notification.sent:
            if not inquiry.handled:
                inquiry.handled = True
                inquiry.save(update_fields=['handled'])
            messages.success(
                request,
                f'Propuesta enviada a {inquiry.email}. La solicitud quedó marcada como atendida.',
            )
        else:
            error_msg = notification.error_message if notification else 'Sin detalle.'
            messages.error(request, f'No se pudo enviar el correo: {error_msg}')
            return redirect('administration:mvp_detail', pk=inquiry.pk)

        try:
            AdminAuditLog.log(
                admin_user=request.user,
                action='sent_broadcast',
                target_user=None,
                details=(
                    f'sent_mvp_proposal proposal_id={proposal.id} '
                    f'inquiry_id={inquiry.id} recipient={inquiry.email}'
                ),
                ip_address=request.META.get('REMOTE_ADDR'),
            )
        except Exception as exc:
            logger.warning('Failed to write AdminAuditLog for MVP proposal send: %s', exc)

        return redirect('administration:mvp_detail', pk=inquiry.pk)


class AdminContactListView(AdminRequiredMixin, ListView):
    """v3.53: list of contact / feedback messages from /contacto/."""
    template_name = 'administration/contact_list.html'
    context_object_name = 'messages_list'
    paginate_by = 25

    def get_queryset(self):
        from apps.landing.models import ContactMessage
        qs = ContactMessage.objects.all().order_by('-created_at')
        subject = self.request.GET.get('subject', '').strip().lower()
        if subject:
            qs = qs.filter(subject=subject)
        handled = self.request.GET.get('handled', '').strip().lower()
        if handled in ('yes', 'true', '1'):
            qs = qs.filter(handled=True)
        elif handled in ('no', 'false', '0'):
            qs = qs.filter(handled=False)
        return qs

    def get_context_data(self, **kwargs):
        from apps.landing.models import ContactMessage
        ctx = super().get_context_data(**kwargs)
        all_messages = ContactMessage.objects.all()
        ctx.update({
            'total_count': all_messages.count(),
            'unhandled_count': all_messages.filter(handled=False).count(),
            'subject_choices': ContactMessage.SUBJECT_CHOICES,
            'active_subject_filter': self.request.GET.get('subject', ''),
            'active_handled_filter': self.request.GET.get('handled', ''),
        })
        return ctx


class AdminContactDetailView(AdminRequiredMixin, DetailView):
    """v3.53: full detail page for a contact message."""
    template_name = 'administration/contact_detail.html'
    context_object_name = 'message'

    def get_queryset(self):
        from apps.landing.models import ContactMessage
        return ContactMessage.objects.all()


class AdminContactToggleHandledView(AdminRequiredMixin, View):
    """v3.53: toggle the handled flag on a ContactMessage."""

    def post(self, request, pk):
        from apps.landing.models import ContactMessage
        msg = get_object_or_404(ContactMessage, pk=pk)
        msg.handled = not msg.handled
        msg.save(update_fields=['handled'])
        return redirect('administration:contact_detail', pk=msg.pk)


class AdminContactTestimonialView(AdminRequiredMixin, View):
    """v3.74: superuser-only endpoint to approve/edit/revoke a ContactMessage
    as a public testimonial (displayed on the homepage carousel).

    POST body:
      - action: 'publish' | 'unpublish'
      - excerpt (optional): admin-curated public-facing text (defaults to full message)
      - role (optional): admin-curated public role label (e.g., "Contador, GDL")
      - rating (optional): admin override for the public rating
    """

    def dispatch(self, request, *args, **kwargs):
        # Tighten access: only true superusers can manage testimonials (admin
        # users can read/handle messages but only the founder publishes them).
        if not request.user.is_authenticated or not request.user.is_superuser:
            from django.http import HttpResponseForbidden
            return HttpResponseForbidden('Solo el superusuario puede publicar testimonios.')
        return super().dispatch(request, *args, **kwargs)

    def post(self, request, pk):
        from apps.landing.models import ContactMessage
        from django.utils import timezone
        from django.contrib import messages as dj_messages

        msg = get_object_or_404(ContactMessage, pk=pk)
        action = request.POST.get('action', '').strip().lower()

        if action == 'unpublish':
            msg.is_testimonial = False
            msg.testimonial_approved_at = None
            msg.save(update_fields=['is_testimonial', 'testimonial_approved_at'])
            dj_messages.success(request, 'Testimonio retirado del home.')
            return redirect('administration:contact_detail', pk=msg.pk)

        if action == 'publish':
            excerpt = request.POST.get('excerpt', '').strip()
            role = request.POST.get('role', '').strip()
            rating_raw = request.POST.get('rating', '').strip()

            if excerpt:
                msg.testimonial_excerpt = excerpt
            if role:
                msg.testimonial_role = role
            if rating_raw:
                try:
                    rating = int(rating_raw)
                    if 1 <= rating <= 5:
                        msg.rating = rating
                except ValueError:
                    pass

            msg.is_testimonial = True
            msg.testimonial_approved_at = timezone.now()
            msg.save(update_fields=[
                'is_testimonial', 'testimonial_approved_at',
                'testimonial_excerpt', 'testimonial_role', 'rating',
            ])
            dj_messages.success(request, 'Testimonio publicado en el home.')
            return redirect('administration:contact_detail', pk=msg.pk)

        dj_messages.error(request, 'Acción no reconocida.')
        return redirect('administration:contact_detail', pk=msg.pk)
