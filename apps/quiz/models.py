"""
Quiz models for lesson assessments.
"""
from django.db import models
from django.contrib.auth.models import User
from apps.content.models import Lesson


class Quiz(models.Model):
    """Quiz associated with a lesson."""

    lesson = models.OneToOneField(
        Lesson,
        on_delete=models.CASCADE,
        related_name='quiz',
        verbose_name='Leccion'
    )
    title = models.CharField(
        max_length=200,
        verbose_name='Titulo'
    )
    description = models.TextField(
        blank=True,
        verbose_name='Descripcion'
    )
    pass_score = models.PositiveIntegerField(
        default=70,
        verbose_name='Puntuacion Minima (%)',
        help_text='Porcentaje minimo para aprobar el quiz'
    )
    time_limit_minutes = models.PositiveIntegerField(
        default=0,
        verbose_name='Limite de Tiempo (minutos)',
        help_text='0 significa sin limite de tiempo'
    )
    max_attempts = models.PositiveIntegerField(
        default=3,
        verbose_name='Intentos Maximos',
        help_text='0 significa intentos ilimitados'
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name='Activo'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Quiz'
        verbose_name_plural = 'Quizzes'
        ordering = ['lesson__number']

    def __str__(self):
        return f"Quiz: {self.lesson.title}"

    def get_questions_count(self):
        return self.questions.count()

    def get_total_points(self):
        return sum(q.points for q in self.questions.all())


class Question(models.Model):
    """Quiz question."""

    QUESTION_TYPE = [
        ('single', 'Opcion Unica'),
        ('multiple', 'Opcion Multiple'),
    ]

    quiz = models.ForeignKey(
        Quiz,
        on_delete=models.CASCADE,
        related_name='questions',
        verbose_name='Quiz'
    )
    text = models.TextField(
        verbose_name='Pregunta'
    )
    question_type = models.CharField(
        max_length=20,
        choices=QUESTION_TYPE,
        default='single',
        verbose_name='Tipo de Pregunta'
    )
    points = models.PositiveIntegerField(
        default=1,
        verbose_name='Puntos'
    )
    order = models.PositiveIntegerField(
        default=0,
        verbose_name='Orden'
    )
    explanation = models.TextField(
        blank=True,
        verbose_name='Explicacion',
        help_text='Explicacion mostrada despues de responder'
    )

    class Meta:
        verbose_name = 'Pregunta'
        verbose_name_plural = 'Preguntas'
        ordering = ['order', 'id']

    def __str__(self):
        return f"Q{self.order}: {self.text[:50]}..."

    def get_correct_answers(self):
        return self.answers.filter(is_correct=True)


class Answer(models.Model):
    """Answer option for a question."""

    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name='answers',
        verbose_name='Pregunta'
    )
    text = models.CharField(
        max_length=500,
        verbose_name='Respuesta'
    )
    is_correct = models.BooleanField(
        default=False,
        verbose_name='Es Correcta'
    )
    order = models.PositiveIntegerField(
        default=0,
        verbose_name='Orden'
    )

    class Meta:
        verbose_name = 'Respuesta'
        verbose_name_plural = 'Respuestas'
        ordering = ['order', 'id']

    def __str__(self):
        mark = '[OK]' if self.is_correct else ''
        return f"{mark} {self.text[:50]}"


class QuizAttempt(models.Model):
    """User's attempt at a quiz."""

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='quiz_attempts',
        verbose_name='Usuario'
    )
    quiz = models.ForeignKey(
        Quiz,
        on_delete=models.CASCADE,
        related_name='attempts',
        verbose_name='Quiz'
    )
    score = models.PositiveIntegerField(
        default=0,
        verbose_name='Puntuacion'
    )
    max_score = models.PositiveIntegerField(
        default=0,
        verbose_name='Puntuacion Maxima'
    )
    passed = models.BooleanField(
        default=False,
        verbose_name='Aprobado'
    )
    started_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Iniciado'
    )
    completed_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Completado'
    )

    class Meta:
        verbose_name = 'Intento de Quiz'
        verbose_name_plural = 'Intentos de Quiz'
        ordering = ['-started_at']

    def __str__(self):
        status = 'Aprobado' if self.passed else 'No aprobado'
        return f"{self.user.username} - {self.quiz.title}: {status}"

    @property
    def score_percentage(self):
        if self.max_score == 0:
            return 0
        return round((self.score / self.max_score) * 100, 1)

    @property
    def is_completed(self):
        return self.completed_at is not None


class UserAnswer(models.Model):
    """User's answer to a question in a quiz attempt."""

    attempt = models.ForeignKey(
        QuizAttempt,
        on_delete=models.CASCADE,
        related_name='user_answers',
        verbose_name='Intento'
    )
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name='user_answers',
        verbose_name='Pregunta'
    )
    selected_answers = models.ManyToManyField(
        Answer,
        related_name='selected_by',
        verbose_name='Respuestas Seleccionadas'
    )
    is_correct = models.BooleanField(
        default=False,
        verbose_name='Es Correcta'
    )
    points_earned = models.PositiveIntegerField(
        default=0,
        verbose_name='Puntos Obtenidos'
    )

    class Meta:
        verbose_name = 'Respuesta de Usuario'
        verbose_name_plural = 'Respuestas de Usuarios'
        unique_together = ['attempt', 'question']

    def __str__(self):
        return f"{self.attempt.user.username} - Q{self.question.order}"

    def check_answer(self):
        """Check if the selected answers are correct."""
        correct_answers = set(self.question.get_correct_answers().values_list('id', flat=True))
        selected = set(self.selected_answers.values_list('id', flat=True))

        if self.question.question_type == 'single':
            # For single choice, must select exactly the correct answer
            self.is_correct = correct_answers == selected
        else:
            # For multiple choice, must select all correct and no incorrect
            self.is_correct = correct_answers == selected

        self.points_earned = self.question.points if self.is_correct else 0
        self.save()
        return self.is_correct
