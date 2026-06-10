from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import UserProfile


class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Perfil'
    fk_name = 'user'


class UserAdmin(BaseUserAdmin):
    inlines = (UserProfileInline,)
    list_display = (
        'email', 'first_name', 'last_name', 'is_staff',
        'get_has_paid', 'get_is_admin', 'get_free_trial',
    )
    list_filter = BaseUserAdmin.list_filter + (
        'profile__has_paid', 'profile__is_admin', 'profile__is_free_trial',
    )

    def get_has_paid(self, obj):
        return obj.profile.has_paid if hasattr(obj, 'profile') else False
    get_has_paid.short_description = 'Ha Pagado'
    get_has_paid.boolean = True

    def get_is_admin(self, obj):
        return obj.profile.is_admin if hasattr(obj, 'profile') else False
    get_is_admin.short_description = 'Admin Equinox'
    get_is_admin.boolean = True

    def get_free_trial(self, obj):
        return obj.profile.free_trial_active if hasattr(obj, 'profile') else False
    get_free_trial.short_description = 'Trial activo'
    get_free_trial.boolean = True


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = (
        'user', 'has_paid', 'is_admin',
        'is_free_trial', 'free_trial_ends_at', 'free_trial_expiry_notified',
        'payment_date', 'ai_messages_today',
    )
    list_filter = ('has_paid', 'is_admin', 'is_free_trial', 'free_trial_expiry_notified')
    search_fields = ('user__email', 'user__first_name', 'user__last_name')
    readonly_fields = (
        'created_at', 'updated_at',
        'free_trial_started_at', 'free_trial_ends_at', 'free_trial_expiry_notified',
    )

    fieldsets = (
        ('Usuario', {
            'fields': ('user',)
        }),
        ('Acceso', {
            'fields': ('is_admin', 'has_paid', 'payment_date', 'stripe_customer_id')
        }),
        ('Acceso de prueba (Free Trial)', {
            'fields': (
                'is_free_trial',
                'free_trial_started_at',
                'free_trial_ends_at',
                'free_trial_expiry_notified',
            ),
            'description': (
                'Marca la casilla "Acceso de prueba (7 días)" para otorgar 7 días '
                'de acceso gratuito a este usuario. Las fechas se llenan '
                'automáticamente al guardar.'
            ),
        }),
        ('Preferencias', {
            'fields': ('email_notifications', 'last_lesson_viewed')
        }),
        ('Uso de IA', {
            'fields': ('ai_messages_today', 'ai_messages_reset_date')
        }),
        ('Fechas', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


# Re-register UserAdmin
admin.site.unregister(User)
admin.site.register(User, UserAdmin)
