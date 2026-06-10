from django.contrib import admin
from .models import Quiz, Question, Answer, QuizAttempt, UserAnswer


class AnswerInline(admin.TabularInline):
    model = Answer
    extra = 4
    min_num = 2


class QuestionInline(admin.TabularInline):
    model = Question
    extra = 1
    show_change_link = True


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ('title', 'lesson', 'pass_score', 'max_attempts', 'is_active', 'created_at')
    list_filter = ('is_active', 'lesson__lesson_type')
    search_fields = ('title', 'lesson__title')
    inlines = [QuestionInline]

    fieldsets = (
        ('Informacion Basica', {
            'fields': ('lesson', 'title', 'description')
        }),
        ('Configuracion', {
            'fields': ('pass_score', 'time_limit_minutes', 'max_attempts', 'is_active')
        }),
    )


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('text_preview', 'quiz', 'question_type', 'points', 'order')
    list_filter = ('question_type', 'quiz')
    search_fields = ('text', 'quiz__title')
    inlines = [AnswerInline]
    ordering = ['quiz', 'order']

    def text_preview(self, obj):
        return obj.text[:50] + '...' if len(obj.text) > 50 else obj.text
    text_preview.short_description = 'Pregunta'


@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    list_display = ('text', 'question', 'is_correct', 'order')
    list_filter = ('is_correct', 'question__quiz')
    search_fields = ('text', 'question__text')


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ('user', 'quiz', 'score', 'max_score', 'score_percentage', 'passed', 'started_at', 'completed_at')
    list_filter = ('passed', 'quiz')
    search_fields = ('user__username', 'user__email', 'quiz__title')
    readonly_fields = ('started_at', 'score_percentage')
    date_hierarchy = 'started_at'

    def score_percentage(self, obj):
        return f"{obj.score_percentage}%"
    score_percentage.short_description = 'Porcentaje'


@admin.register(UserAnswer)
class UserAnswerAdmin(admin.ModelAdmin):
    list_display = ('attempt', 'question', 'is_correct', 'points_earned')
    list_filter = ('is_correct', 'attempt__quiz')
    search_fields = ('attempt__user__username', 'question__text')
