from django.contrib import admin
from .models import Lesson, LessonResource, LessonProgress, Certificate


class LessonResourceInline(admin.TabularInline):
    model = LessonResource
    extra = 1


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ('number', 'title', 'lesson_type', 'status', 'estimated_duration', 'created_at')
    list_filter = ('status', 'lesson_type')
    search_fields = ('title', 'subtitle', 'description')
    prepopulated_fields = {'slug': ('title',)}
    ordering = ('number',)
    inlines = [LessonResourceInline]

    fieldsets = (
        ('Informacion Basica', {
            'fields': ('number', 'title', 'subtitle', 'slug')
        }),
        ('Contenido', {
            'fields': ('description', 'content', 'video_url')
        }),
        ('IA', {
            'fields': ('ai_context',),
            'classes': ('collapse',)
        }),
        ('Clasificacion', {
            'fields': ('lesson_type', 'status', 'estimated_duration', 'order')
        }),
        ('Publicacion', {
            'fields': ('published_at',),
            'classes': ('collapse',)
        }),
    )


@admin.register(LessonResource)
class LessonResourceAdmin(admin.ModelAdmin):
    list_display = ('title', 'lesson', 'resource_type', 'created_at')
    list_filter = ('resource_type', 'lesson')
    search_fields = ('title', 'description')


@admin.register(LessonProgress)
class LessonProgressAdmin(admin.ModelAdmin):
    list_display = ('user', 'lesson', 'is_completed', 'started_at', 'completed_at')
    list_filter = ('is_completed', 'lesson')
    search_fields = ('user__email', 'user__first_name', 'lesson__title')
    readonly_fields = ('started_at', 'last_accessed')


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ('certificate_id', 'full_name', 'user', 'lessons_completed', 'issued_at')
    list_filter = ('issued_at',)
    search_fields = ('certificate_id', 'full_name', 'user__email', 'user__username')
    readonly_fields = ('certificate_id', 'issued_at')
    date_hierarchy = 'issued_at'
