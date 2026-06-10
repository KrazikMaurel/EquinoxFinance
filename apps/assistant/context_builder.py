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
            "Equinox Finance enseña a automatizar trabajo usando IA y Python.",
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
