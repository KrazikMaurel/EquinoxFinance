from django.contrib import admin
from .models import EmailNotification


@admin.register(EmailNotification)
class EmailNotificationAdmin(admin.ModelAdmin):
    list_display = ('notification_type', 'recipient_email', 'subject', 'sent', 'sent_at', 'created_at')
    list_filter = ('notification_type', 'sent')
    search_fields = ('recipient_email', 'subject', 'content')
    readonly_fields = ('created_at',)
