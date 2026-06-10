"""
Quiz views for lesson assessments.
"""
from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.views.generic import TemplateView, DetailView
from django.http import JsonResponse
from django.contrib import messages
from django.utils import timezone

from apps.core.mixins import YoCodeLoginRequiredMixin, PaidUserRequiredMixin
from apps.content.models import Lesson
from .models import Quiz, Question, Answer, QuizAttempt, UserAnswer


class QuizStartView(YoCodeLoginRequiredMixin, PaidUserRequiredMixin, View):
    """Start a quiz attempt."""

    def get(self, request, lesson_slug):
        lesson = get_object_or_404(Lesson, slug=lesson_slug, status='published')

        try:
            quiz = lesson.quiz
        except Quiz.DoesNotExist:
            messages.error(request, 'Esta leccion no tiene un quiz disponible.')
            return redirect('content:lesson_detail', slug=lesson_slug)

        if not quiz.is_active:
            messages.error(request, 'Este quiz no esta activo actualmente.')
            return redirect('content:lesson_detail', slug=lesson_slug)

        # Check attempt limit
        if quiz.max_attempts > 0:
            attempt_count = QuizAttempt.objects.filter(
                user=request.user,
                quiz=quiz,
                completed_at__isnull=False
            ).count()
            if attempt_count >= quiz.max_attempts:
                messages.error(
                    request,
                    f'Has alcanzado el limite de {quiz.max_attempts} intentos para este quiz.'
                )
                return redirect('quiz:quiz_results_history', lesson_slug=lesson_slug)

        # Check for incomplete attempt
        incomplete_attempt = QuizAttempt.objects.filter(
            user=request.user,
            quiz=quiz,
            completed_at__isnull=True
        ).first()

        if incomplete_attempt:
            # Resume incomplete attempt
            return redirect('quiz:quiz_take', lesson_slug=lesson_slug, attempt_id=incomplete_attempt.id)

        # Create new attempt
        attempt = QuizAttempt.objects.create(
            user=request.user,
            quiz=quiz,
            max_score=quiz.get_total_points()
        )

        return redirect('quiz:quiz_take', lesson_slug=lesson_slug, attempt_id=attempt.id)


class QuizTakeView(YoCodeLoginRequiredMixin, PaidUserRequiredMixin, TemplateView):
    """Take a quiz - display questions and submit answers."""
    template_name = 'quiz/quiz_take.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        lesson_slug = kwargs.get('lesson_slug')
        attempt_id = kwargs.get('attempt_id')

        lesson = get_object_or_404(Lesson, slug=lesson_slug, status='published')
        attempt = get_object_or_404(
            QuizAttempt,
            id=attempt_id,
            user=self.request.user,
            completed_at__isnull=True
        )
        quiz = attempt.quiz

        # Get questions with answers
        questions = quiz.questions.prefetch_related('answers').all()

        # Get already answered questions
        answered_questions = UserAnswer.objects.filter(
            attempt=attempt
        ).values_list('question_id', flat=True)

        context.update({
            'lesson': lesson,
            'quiz': quiz,
            'attempt': attempt,
            'questions': questions,
            'answered_questions': list(answered_questions),
            'total_questions': questions.count(),
        })

        return context

    def post(self, request, lesson_slug, attempt_id):
        """Submit quiz answers."""
        lesson = get_object_or_404(Lesson, slug=lesson_slug, status='published')
        attempt = get_object_or_404(
            QuizAttempt,
            id=attempt_id,
            user=request.user,
            completed_at__isnull=True
        )
        quiz = attempt.quiz

        # Process each question's answer
        for question in quiz.questions.all():
            answer_key = f'question_{question.id}'
            answer_ids = request.POST.getlist(answer_key)

            if answer_ids:
                # Create or update user answer
                user_answer, created = UserAnswer.objects.get_or_create(
                    attempt=attempt,
                    question=question
                )
                user_answer.selected_answers.clear()

                for answer_id in answer_ids:
                    try:
                        answer = Answer.objects.get(id=answer_id, question=question)
                        user_answer.selected_answers.add(answer)
                    except Answer.DoesNotExist:
                        continue

                user_answer.check_answer()

        # Calculate final score
        total_score = UserAnswer.objects.filter(attempt=attempt).aggregate(
            total=models.Sum('points_earned')
        )['total'] or 0

        attempt.score = total_score
        attempt.completed_at = timezone.now()
        attempt.passed = (attempt.score_percentage >= quiz.pass_score)
        attempt.save()

        return redirect('quiz:quiz_results', lesson_slug=lesson_slug, attempt_id=attempt.id)


class QuizResultsView(YoCodeLoginRequiredMixin, PaidUserRequiredMixin, TemplateView):
    """Display quiz results."""
    template_name = 'quiz/quiz_results.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        lesson_slug = kwargs.get('lesson_slug')
        attempt_id = kwargs.get('attempt_id')

        lesson = get_object_or_404(Lesson, slug=lesson_slug, status='published')
        attempt = get_object_or_404(
            QuizAttempt,
            id=attempt_id,
            user=self.request.user
        )
        quiz = attempt.quiz

        # Get all user answers with question details
        user_answers = UserAnswer.objects.filter(
            attempt=attempt
        ).select_related('question').prefetch_related('selected_answers', 'question__answers')

        # Build results data
        results = []
        for ua in user_answers:
            correct_answers = ua.question.get_correct_answers()
            results.append({
                'question': ua.question,
                'user_answer': ua,
                'selected_answers': ua.selected_answers.all(),
                'correct_answers': correct_answers,
                'is_correct': ua.is_correct,
            })

        # Check if user can retry
        can_retry = True
        if quiz.max_attempts > 0:
            attempt_count = QuizAttempt.objects.filter(
                user=self.request.user,
                quiz=quiz,
                completed_at__isnull=False
            ).count()
            can_retry = attempt_count < quiz.max_attempts

        context.update({
            'lesson': lesson,
            'quiz': quiz,
            'attempt': attempt,
            'results': results,
            'can_retry': can_retry and not attempt.passed,
        })

        return context


class QuizResultsHistoryView(YoCodeLoginRequiredMixin, PaidUserRequiredMixin, TemplateView):
    """Display quiz attempt history for a lesson."""
    template_name = 'quiz/quiz_history.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        lesson_slug = kwargs.get('lesson_slug')

        lesson = get_object_or_404(Lesson, slug=lesson_slug, status='published')

        try:
            quiz = lesson.quiz
        except Quiz.DoesNotExist:
            quiz = None
            attempts = []
        else:
            attempts = QuizAttempt.objects.filter(
                user=self.request.user,
                quiz=quiz,
                completed_at__isnull=False
            ).order_by('-started_at')

        context.update({
            'lesson': lesson,
            'quiz': quiz,
            'attempts': attempts,
        })

        return context


# Import models for Sum aggregation
from django.db import models
