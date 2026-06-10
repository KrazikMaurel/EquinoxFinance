"""
Content/Course views.
"""
from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.views.generic import TemplateView, ListView, DetailView
from django.http import JsonResponse, FileResponse, HttpResponse, Http404
from django.contrib import messages
from django.utils import timezone
from django.core.files.base import ContentFile

from apps.core.mixins import (
    YoCodeLoginRequiredMixin,
    PaidUserRequiredMixin,
    PaidOnlyUserRequiredMixin,
)
from apps.assistant.models import AIAssistantConfig
from .lesson_pdf import is_lesson_guide_available, render_lesson_guide_pdf
from .models import Lesson, LessonProgress, LessonResource, Certificate


# Certificate workflow (v2.85): only the first 10 lessons (Fundamentos 1-5 +
# Proyectos Reales 6-10) are required for the certificate. Lessons 11+
# (operational + extras) are post-course content and do not gate the certificate.
CERTIFICATE_LESSON_COUNT = 10

# v3.00 "Trabajo profesional" track: a small curated set of lessons taught
# AFTER the certificate-bearing course but BEFORE the open-ended "Herramientas
# reales" extras. Purpose: security and version-control fundamentals every
# graduate needs before tackling more complex projects.
# Currently: lesson 11 (Seguridad y Buenas Prácticas con IA) +
# lesson 21 (Git y GitHub con IA).
OPERATIONAL_LESSON_NUMBERS = {11, 21}


class DashboardView(YoCodeLoginRequiredMixin, PaidUserRequiredMixin, TemplateView):
    """Main course dashboard."""
    template_name = 'content/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        # Get all published lessons
        lessons = Lesson.objects.filter(status='published').order_by('number')

        # Get user progress
        progress_dict = {}
        user_progress = LessonProgress.objects.filter(user=user)
        for p in user_progress:
            progress_dict[p.lesson_id] = p

        # Build a set of completed lesson numbers for lock checking
        completed_lesson_numbers = set()
        for p in user_progress:
            if p.is_completed:
                completed_lesson_numbers.add(p.lesson.number)

        # Add progress info to lessons.
        # Sequential locking applies ONLY to the certificate-bearing course
        # (lessons 1 through CERTIFICATE_LESSON_COUNT). Lessons above that
        # number are "Herramientas reales" extras and are always unlocked
        # so the user can browse them freely (per v2.91 workflow).
        lessons_with_progress = []
        for lesson in lessons:
            is_completed = progress_dict.get(lesson.id, None) and progress_dict[lesson.id].is_completed

            if lesson.number == 1:
                is_locked = False
            elif lesson.number > CERTIFICATE_LESSON_COUNT:
                # Extras: never sequentially locked
                is_locked = False
            else:
                # Course lessons 2-10: locked until previous lesson is completed
                is_locked = (lesson.number - 1) not in completed_lesson_numbers

            lesson_data = {
                'lesson': lesson,
                'progress': progress_dict.get(lesson.id),
                'is_completed': is_completed,
                'is_locked': is_locked,
            }
            lessons_with_progress.append(lesson_data)

        # Calculate overall progress (display purposes - all published lessons)
        total_lessons = lessons.count()
        completed_lessons = LessonProgress.objects.filter(
            user=user,
            is_completed=True
        ).count()

        # Calculate certificate-eligible progress (first 10 lessons only).
        # Lessons 11+ ("Herramientas reales") are extra content and don't gate
        # the certificate per the v2.85 workflow.
        certificate_completed = LessonProgress.objects.filter(
            user=user,
            is_completed=True,
            lesson__number__lte=CERTIFICATE_LESSON_COUNT,
            lesson__status='published',
        ).count()
        certificate_total = lessons.filter(number__lte=CERTIFICATE_LESSON_COUNT).count()
        certificate_progress_percentage = (
            (certificate_completed / certificate_total * 100)
            if certificate_total > 0 else 0
        )

        # Split lessons for the three dashboard sections (v3.00):
        #  1. core_lessons         — certificate course (1..10)
        #  2. operational_lessons  — Trabajo profesional (security + git)
        #  3. extra_lessons        — Herramientas reales (open-ended extras)
        core_lessons = [lp for lp in lessons_with_progress
                        if lp['lesson'].number <= CERTIFICATE_LESSON_COUNT]
        operational_lessons = [lp for lp in lessons_with_progress
                               if lp['lesson'].number in OPERATIONAL_LESSON_NUMBERS]
        extra_lessons = [lp for lp in lessons_with_progress
                         if lp['lesson'].number > CERTIFICATE_LESSON_COUNT
                         and lp['lesson'].number not in OPERATIONAL_LESSON_NUMBERS]

        # v3.32: resolve the "Continuar aprendiendo" target intelligently.
        # Previous behavior: `last_lesson = profile.last_lesson_viewed` —
        # which could point at a locked lesson (because the lesson-detail
        # view used to update `last_lesson_viewed` BEFORE running its
        # lock check, contaminating the field with inaccessible lessons).
        # The CTA then sent the user into a redirect-loop dead-end.
        # New resolution order:
        #   1. profile.last_lesson_viewed — only if it's published AND the
        #      user can actually access it (not sequentially locked).
        #   2. Lowest-numbered uncompleted lesson the user CAN access —
        #      "current lesson" in progress.
        #   3. Lesson 1 — fresh-start fallback.
        # This guarantees the CTA never lands on an error/lock screen.
        def _is_accessible(lesson_obj):
            if lesson_obj.number == 1:
                return True
            if lesson_obj.number > CERTIFICATE_LESSON_COUNT:
                return True
            return (lesson_obj.number - 1) in completed_lesson_numbers

        last_viewed = getattr(getattr(user, 'profile', None), 'last_lesson_viewed', None)
        continue_lesson = None
        if last_viewed and last_viewed.status == 'published' and _is_accessible(last_viewed):
            continue_lesson = last_viewed
        else:
            # First uncompleted accessible lesson.
            for lp in lessons_with_progress:
                if not lp['is_completed'] and not lp['is_locked']:
                    continue_lesson = lp['lesson']
                    break
            # Final fallback: lesson 1 (or whatever's first in the queryset).
            if continue_lesson is None and lessons.exists():
                continue_lesson = lessons.first()

        context.update({
            'lessons': lessons_with_progress,
            'core_lessons': core_lessons,
            'operational_lessons': operational_lessons,
            'extra_lessons': extra_lessons,
            'total_lessons': total_lessons,
            'completed_lessons': completed_lessons,
            'progress_percentage': (completed_lessons / total_lessons * 100) if total_lessons > 0 else 0,
            'certificate_completed': certificate_completed,
            'certificate_total': certificate_total,
            'certificate_progress_percentage': certificate_progress_percentage,
            'certificate_lesson_count': CERTIFICATE_LESSON_COUNT,
            'last_lesson': continue_lesson,
        })

        return context


class LessonListView(YoCodeLoginRequiredMixin, PaidUserRequiredMixin, ListView):
    """List all lessons."""
    model = Lesson
    template_name = 'content/lesson_list.html'
    context_object_name = 'lessons'

    def get_queryset(self):
        return Lesson.objects.filter(status='published').order_by('number')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        # Get progress for all lessons
        progress = {
            p.lesson_id: p.is_completed
            for p in LessonProgress.objects.filter(user=user)
        }
        context['progress'] = progress

        return context


class LessonDetailView(YoCodeLoginRequiredMixin, PaidUserRequiredMixin, DetailView):
    """Lesson detail view."""
    model = Lesson
    template_name = 'content/lesson_detail.html'
    context_object_name = 'lesson'

    def _is_admin_preview(self, user):
        """True when the user is allowed to preview drafts and bypass locks
        (super-admin / Django staff / superuser / profile.is_admin)."""
        if not user.is_authenticated:
            return False
        if user.is_superuser or user.is_staff:
            return True
        return getattr(getattr(user, 'profile', None), 'is_admin', False)

    def get_queryset(self):
        # Admins can preview any lesson (including drafts) before publishing.
        # Regular paid users only see published lessons.
        if self._is_admin_preview(self.request.user):
            return Lesson.objects.all()
        return Lesson.objects.filter(status='published')

    def dispatch(self, request, *args, **kwargs):
        """Check if lesson is accessible (not locked) before displaying.

        v3.32: the lock check now runs BEFORE `super().dispatch()`. Previously
        the order was inverted, which meant `get_context_data` ran first
        and updated `profile.last_lesson_viewed = lesson` even when the
        lesson was about to be lock-redirected. The dashboard's
        "Continuar aprendiendo" button then kept pointing at an
        inaccessible lesson, sending the user into a redirect loop.
        """
        # Only check for authenticated, non-admin users.
        if request.user.is_authenticated and not self._is_admin_preview(request.user):
            try:
                lesson = self.get_object()
            except Exception:
                # Fall through to super().dispatch — let DRF's 404 path
                # (or whatever else) handle the missing object.
                lesson = None

            if lesson is not None and 1 < lesson.number <= CERTIFICATE_LESSON_COUNT:
                # Sequential locking applies ONLY to the certificate-bearing
                # course (lessons 1 through CERTIFICATE_LESSON_COUNT). Lessons
                # above that number are "Herramientas reales" extras: always
                # accessible.
                previous_completed = LessonProgress.objects.filter(
                    user=request.user,
                    lesson__number=lesson.number - 1,
                    lesson__status='published',
                    is_completed=True,
                ).exists()

                if not previous_completed:
                    messages.warning(
                        request,
                        f'Debes completar la Lección {lesson.number - 1} antes de acceder a esta lección.',
                    )
                    return redirect('content:dashboard')

        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        lesson = self.object
        user = self.request.user

        # Surface admin-preview state so the template can show a "Vista previa"
        # banner when an admin is viewing a non-published lesson.
        context['admin_preview'] = (
            self._is_admin_preview(user) and lesson.status != 'published'
        )

        # Get or create progress record
        progress, created = LessonProgress.objects.get_or_create(
            user=user,
            lesson=lesson
        )

        # Update last viewed lesson in profile
        if hasattr(user, 'profile'):
            user.profile.last_lesson_viewed = lesson
            user.profile.save()

        # Get lesson resources
        resources = lesson.resources.all()

        # Get navigation lessons
        next_lesson = lesson.get_next_lesson()
        prev_lesson = lesson.get_previous_lesson()

        # AI Assistant context
        ai_config = AIAssistantConfig.get_config()
        can_access_assistant = ai_config.is_enabled and hasattr(user, 'profile')
        can_send_message = can_access_assistant and user.profile.can_use_ai_assistant()
        remaining_messages = max(0, ai_config.daily_message_limit - user.profile.ai_messages_today) if hasattr(user, 'profile') else 0

        # v3.42: the download card is shown only when BOTH conditions hold:
        # (a) the lesson has a curated PDF, and (b) the user paid (not on
        # a free trial). Staff/superuser preview also passes so admins
        # can verify the card on draft pages. We never want to advertise
        # a download that 403s for trial users.
        guide_curated = is_lesson_guide_available(lesson)
        user_can_download = (
            user.is_authenticated
            and (
                user.is_superuser
                or user.is_staff
                or (hasattr(user, 'profile') and user.profile.has_paid)
            )
        )

        context.update({
            'progress': progress,
            'resources': resources,
            'next_lesson': next_lesson,
            'prev_lesson': prev_lesson,
            # AI Assistant
            'can_access_assistant': can_access_assistant,
            'can_send_message': can_send_message,
            'remaining_messages': remaining_messages,
            'daily_limit': ai_config.daily_message_limit,
            # v3.41 + v3.42: only show the "Descargar guía PDF" card on
            # lessons that have a curated PDF guide AND when the viewer
            # has paid (trial users see no card).
            'lesson_guide_available': guide_curated and user_can_download,
        })

        return context


class MarkLessonCompleteView(YoCodeLoginRequiredMixin, PaidUserRequiredMixin, View):
    """Mark a lesson as complete.

    v3.17: Only course lessons (numbers 1..CERTIFICATE_LESSON_COUNT) can be
    completed via this endpoint. Lessons 11+ ('Trabajo profesional' +
    'Herramientas reales' + extras) intentionally don't carry completion
    state — they are reference material, not gated steps. Posting to mark a
    non-course lesson complete now returns 403 instead of silently writing a
    LessonProgress row that nothing surfaces.
    """

    def post(self, request, lesson_id):
        lesson = get_object_or_404(Lesson, id=lesson_id, status='published')
        user = request.user

        if lesson.number > CERTIFICATE_LESSON_COUNT:
            # Non-course lesson: completion is not tracked. Behave correctly
            # for both AJAX (JSON 403) and regular form posts (redirect with
            # a Spanish flash message back to the lesson page).
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse(
                    {
                        'success': False,
                        'error': 'Esta lección no se marca como completada.',
                    },
                    status=403,
                )
            messages.info(
                request,
                'Esta lección es material de referencia. Solo las primeras '
                f'{CERTIFICATE_LESSON_COUNT} lecciones se marcan como completadas.',
            )
            return redirect('content:lesson_detail', slug=lesson.slug)

        progress, created = LessonProgress.objects.get_or_create(
            user=user,
            lesson=lesson
        )

        if not progress.is_completed:
            progress.mark_complete()

        # Get next lesson for navigation
        next_lesson = lesson.get_next_lesson()

        # Calculate overall progress (display purposes - all published lessons)
        total_lessons = Lesson.objects.filter(status='published').count()
        completed_lessons = LessonProgress.objects.filter(
            user=user,
            is_completed=True
        ).count()
        progress_percentage = int((completed_lessons / total_lessons * 100)) if total_lessons > 0 else 0

        # Certificate eligibility: first 10 lessons only (Fundamentos + Proyectos Reales).
        # Lessons 11+ are "Herramientas reales" and don't gate the certificate.
        certificate_completed = LessonProgress.objects.filter(
            user=user,
            is_completed=True,
            lesson__number__lte=CERTIFICATE_LESSON_COUNT,
            lesson__status='published',
        ).count()
        can_get_certificate = certificate_completed >= CERTIFICATE_LESSON_COUNT

        # Check for AJAX request
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'is_completed': progress.is_completed,
                'next_lesson_url': next_lesson.get_absolute_url() if next_lesson else None,
                'next_lesson_number': next_lesson.number if next_lesson else None,
                'next_lesson_title': next_lesson.title if next_lesson else None,
                'completed_lessons': completed_lessons,
                'total_lessons': total_lessons,
                'progress_percentage': progress_percentage,
                'can_get_certificate': can_get_certificate,
                'is_last_lesson': next_lesson is None,
            })

        # Add success message based on progress
        if next_lesson:
            messages.success(
                request,
                f'¡Excelente! Completaste la Lección {lesson.number}. '
                f'Continúa con la Lección {next_lesson.number}: {next_lesson.title}'
            )
            # Redirect to next lesson
            return redirect('content:lesson_detail', slug=next_lesson.slug)
        else:
            # Last lesson completed (or last *available* lesson). v3.16: the
            # certificate flow is no longer reachable from the lesson page;
            # we always redirect to the dashboard, which has the certificate
            # banner that activates once the first 10 lessons are complete.
            if can_get_certificate:
                messages.success(
                    request,
                    '¡Felicidades! Has completado el curso. '
                    'Ya puedes generar tu certificado desde el panel.'
                )
            else:
                messages.success(
                    request,
                    f'¡Completaste la Lección {lesson.number}! '
                    f'Has completado {progress_percentage}% del curso.'
                )
            return redirect('content:dashboard')


class ResourceDownloadView(YoCodeLoginRequiredMixin, PaidUserRequiredMixin, View):
    """Download a lesson resource."""

    def get(self, request, resource_id):
        resource = get_object_or_404(LessonResource, id=resource_id)

        # Verify the lesson is published
        if resource.lesson.status != 'published':
            messages.error(request, 'Este recurso no esta disponible.')
            return redirect('content:dashboard')

        # Serve the file
        from django.http import FileResponse
        import os

        try:
            response = FileResponse(
                resource.file.open('rb'),
                as_attachment=True,
                filename=os.path.basename(resource.file.name)
            )
            return response
        except FileNotFoundError:
            messages.error(request, 'El archivo no se encuentra disponible.')
            return redirect('content:lesson_detail', slug=resource.lesson.slug)


class ProgressSummaryView(YoCodeLoginRequiredMixin, PaidUserRequiredMixin, TemplateView):
    """View user's progress summary.

    Per the v2.91 workflow: stats and the main detail list focus ONLY on the
    10 course lessons (1..CERTIFICATE_LESSON_COUNT). Lessons 11+ are
    surfaced separately as "Herramientas reales" extra material — non-
    sequential, not counted in the certificate progress percentage.
    """
    template_name = 'content/progress_summary.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        # Get all lessons with progress
        lessons = Lesson.objects.filter(status='published').order_by('number')
        progress_records = {
            p.lesson_id: p
            for p in LessonProgress.objects.filter(user=user)
        }

        # Build a set of completed lesson numbers for lock checking
        completed_lesson_numbers = set()
        for p in progress_records.values():
            if p.is_completed:
                completed_lesson_numbers.add(p.lesson.number)

        course_lessons_progress = []
        operational_lessons_progress = []
        extra_lessons_progress = []
        for lesson in lessons:
            progress = progress_records.get(lesson.id)
            is_completed = progress.is_completed if progress else False

            # Sequential lock only inside the course (1..CERTIFICATE_LESSON_COUNT)
            if lesson.number == 1:
                is_locked = False
            elif lesson.number > CERTIFICATE_LESSON_COUNT:
                is_locked = False  # Operational + extras always unlocked
            else:
                is_locked = (lesson.number - 1) not in completed_lesson_numbers

            entry = {
                'lesson': lesson,
                'progress': progress,
                'is_completed': is_completed,
                'is_locked': is_locked,
                'time_spent': progress.time_spent_seconds if progress else 0,
            }
            if lesson.number <= CERTIFICATE_LESSON_COUNT:
                course_lessons_progress.append(entry)
            elif lesson.number in OPERATIONAL_LESSON_NUMBERS:
                operational_lessons_progress.append(entry)
            else:
                extra_lessons_progress.append(entry)

        # Statistics scoped to the certificate-bearing course (lessons 1..10).
        course_total = len(course_lessons_progress)
        course_completed = sum(1 for lp in course_lessons_progress if lp['is_completed'])
        course_in_progress = sum(
            1 for lp in course_lessons_progress
            if not lp['is_completed'] and lp['progress'] is not None
        )
        course_time = sum(lp['time_spent'] for lp in course_lessons_progress)
        course_progress_percentage = (
            (course_completed / course_total * 100) if course_total > 0 else 0
        )
        can_get_certificate = course_completed >= CERTIFICATE_LESSON_COUNT

        # Stats for the operational + extras sections (separate, non-certificate-bearing).
        operational_completed = sum(1 for lp in operational_lessons_progress if lp['is_completed'])
        extra_completed = sum(1 for lp in extra_lessons_progress if lp['is_completed'])

        context.update({
            # Course (the focus of this page)
            'lessons_progress': course_lessons_progress,  # legacy alias for any external refs
            'course_lessons_progress': course_lessons_progress,
            'operational_lessons_progress': operational_lessons_progress,
            'extra_lessons_progress': extra_lessons_progress,
            'completed_count': course_completed,
            'in_progress_count': course_in_progress,
            'total_lessons': course_total,
            'progress_percentage': course_progress_percentage,
            'total_time_hours': course_time / 3600,
            'can_get_certificate': can_get_certificate,
            'certificate_lesson_count': CERTIFICATE_LESSON_COUNT,
            # Operational ("Trabajo profesional") section
            'operational_completed_count': operational_completed,
            'operational_total': len(operational_lessons_progress),
            # Extras (shown separately as a tertiary section)
            'extra_completed_count': extra_completed,
            'extra_total': len(extra_lessons_progress),
        })

        return context


class CertificateRequestView(YoCodeLoginRequiredMixin, PaidUserRequiredMixin, TemplateView):
    """View for requesting/generating a certificate."""
    template_name = 'content/certificate_request.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        # Certificate stats: first 10 lessons only (Fundamentos + Proyectos Reales).
        # Lessons 11+ ("Herramientas reales") are extra and don't gate the certificate.
        total_lessons = Lesson.objects.filter(
            status='published',
            number__lte=CERTIFICATE_LESSON_COUNT,
        ).count()
        completed_lessons = LessonProgress.objects.filter(
            user=user,
            is_completed=True,
            lesson__number__lte=CERTIFICATE_LESSON_COUNT,
            lesson__status='published',
        ).count()

        progress_percentage = (completed_lessons / total_lessons * 100) if total_lessons > 0 else 0
        can_generate = completed_lessons >= CERTIFICATE_LESSON_COUNT

        # Check for existing certificate
        existing_certificate = Certificate.objects.filter(user=user).first()

        context.update({
            'total_lessons': total_lessons,
            'completed_lessons': completed_lessons,
            'progress_percentage': progress_percentage,
            'can_generate': can_generate,
            'existing_certificate': existing_certificate,
        })

        return context

    def post(self, request):
        """Generate certificate."""
        from .certificate_generator import generate_certificate_pdf

        user = request.user

        # Verify certificate eligibility (first 10 lessons only).
        completed_lessons = LessonProgress.objects.filter(
            user=user,
            is_completed=True,
            lesson__number__lte=CERTIFICATE_LESSON_COUNT,
            lesson__status='published',
        ).count()

        if completed_lessons < CERTIFICATE_LESSON_COUNT:
            messages.error(request, 'Debes completar las primeras 10 lecciones del curso para obtener tu certificado.')
            return redirect('content:certificate_request')

        # Get full name
        full_name = request.POST.get('full_name', '').strip()
        if not full_name:
            full_name = user.get_full_name() or user.username

        # Check for existing certificate
        existing = Certificate.objects.filter(user=user).first()
        if existing:
            # Update existing certificate
            existing.full_name = full_name
            existing.lessons_completed = completed_lessons
            existing.save()
            certificate = existing
        else:
            # Create new certificate
            certificate = Certificate.objects.create(
                user=user,
                full_name=full_name,
                lessons_completed=completed_lessons
            )

        # Generate PDF
        pdf_buffer = generate_certificate_pdf(certificate)

        # Save PDF to model
        certificate.pdf_file.save(
            f'certificado_{certificate.certificate_id}.pdf',
            ContentFile(pdf_buffer.read()),
            save=True
        )

        messages.success(request, 'Tu certificado ha sido generado exitosamente!')
        return redirect('content:certificate_download', certificate_id=certificate.certificate_id)


class CertificateDownloadView(YoCodeLoginRequiredMixin, PaidUserRequiredMixin, View):
    """Download certificate PDF."""

    def get(self, request, certificate_id):
        certificate = get_object_or_404(
            Certificate,
            certificate_id=certificate_id,
            user=request.user
        )

        if not certificate.pdf_file:
            messages.error(request, 'El certificado no tiene un archivo PDF asociado.')
            return redirect('content:certificate_request')

        response = FileResponse(
            certificate.pdf_file.open('rb'),
            as_attachment=True,
            filename=f'YoCodemx_Certificado_{certificate.certificate_id}.pdf'
        )
        return response


class LessonGuideDownloadView(YoCodeLoginRequiredMixin, PaidOnlyUserRequiredMixin, View):
    """v3.41+: serve the curated PDF lesson guide for a given lesson.

    v3.42: gate upgraded from `PaidUserRequiredMixin` (which let 7-day
    trial users through) to `PaidOnlyUserRequiredMixin`. Trial users
    can experience the lessons in-app but cannot walk away with the
    downloadable artefacts — those are reserved for users who actually
    paid. Returns 404 (not 403) for lessons without curated guides so
    the URL space never leaks which lessons have guides.

    v3.42: Content-Disposition flipped from `attachment` to `inline` so
    modern browsers open the PDF in a new tab (combined with the
    `target="_blank"` on the calling link). The user can still hit the
    browser's built-in download button from the inline viewer.
    """

    def get(self, request, slug):
        lesson = get_object_or_404(Lesson, slug=slug)
        # Guides ship lesson-by-lesson. Lessons without curated content
        # 404 so the URL space mirrors what's actually downloadable.
        if not is_lesson_guide_available(lesson):
            raise Http404('No hay guía descargable disponible para esta lección todavía.')

        pdf_bytes = render_lesson_guide_pdf(lesson)
        filename = f'YoCodemx_Leccion_{lesson.number:02d}_Guia.pdf'
        response = HttpResponse(pdf_bytes, content_type='application/pdf')
        # v3.42: `inline` lets the browser render the PDF in-tab. The
        # filename hint is still honored when the user saves the file
        # via the browser's built-in toolbar.
        response['Content-Disposition'] = f'inline; filename="{filename}"'
        # Tell intermediaries this is per-user paid content, no shared caching.
        response['Cache-Control'] = 'private, max-age=0, no-store'
        return response
