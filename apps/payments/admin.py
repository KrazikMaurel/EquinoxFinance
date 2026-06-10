from django.contrib import admin
from .models import Payment, PaymentLog


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'amount', 'currency', 'status', 'payment_method', 'created_at')
    list_filter = ('status', 'payment_method', 'currency')
    search_fields = ('user__email', 'stripe_payment_intent_id', 'stripe_checkout_session_id')
    readonly_fields = ('created_at', 'updated_at', 'completed_at')

    fieldsets = (
        ('Usuario', {
            'fields': ('user', 'receipt_email')
        }),
        ('Pago', {
            'fields': ('amount', 'currency', 'status', 'payment_method')
        }),
        ('Stripe', {
            'fields': ('stripe_payment_intent_id', 'stripe_checkout_session_id'),
            'classes': ('collapse',)
        }),
        ('Fechas', {
            'fields': ('created_at', 'updated_at', 'completed_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(PaymentLog)
class PaymentLogAdmin(admin.ModelAdmin):
    list_display = ('event_type', 'payment', 'stripe_event_id', 'created_at')
    list_filter = ('event_type',)
    search_fields = ('event_type', 'stripe_event_id')
    readonly_fields = ('created_at', 'event_data')
