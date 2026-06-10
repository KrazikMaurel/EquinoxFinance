from django.contrib import admin
from .models import ChatSession, ChatMessage, AIAssistantConfig


@admin.register(ChatSession)
class ChatSessionAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'title', 'lesson', 'is_active', 'total_tokens_used', 'created_at')
    list_filter = ('is_active', 'lesson')
    search_fields = ('user__email', 'title')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'session', 'role', 'short_content', 'tokens_used', 'created_at')
    list_filter = ('role', 'session__user')
    search_fields = ('content',)
    readonly_fields = ('created_at',)

    def short_content(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    short_content.short_description = 'Contenido'


@admin.register(AIAssistantConfig)
class AIAssistantConfigAdmin(admin.ModelAdmin):
    list_display = ('model_name', 'temperature', 'max_output_tokens', 'daily_message_limit', 'is_enabled')

    def has_add_permission(self, request):
        # Only allow one config instance
        if AIAssistantConfig.objects.exists():
            return False
        return super().has_add_permission(request)

    def has_delete_permission(self, request, obj=None):
        return False
