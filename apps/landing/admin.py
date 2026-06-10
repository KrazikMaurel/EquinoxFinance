from django.contrib import admin

from .models import (
    ContactMessage, FranchiseInquiry, FranchiseProposal, MVPInquiry, MVPProposal,
)


@admin.register(FranchiseInquiry)
class FranchiseInquiryAdmin(admin.ModelAdmin):
    """Admin for B2B franchise leads captured via /franquicia/contacto/."""
    list_display = (
        'full_name', 'email', 'organization',
        'plan_interest', 'organization_type', 'timeline',
        'admin_notified', 'handled', 'created_at',
    )
    list_filter = ('plan_interest', 'organization_type', 'timeline', 'handled', 'admin_notified')
    search_fields = ('full_name', 'email', 'organization', 'phone', 'message')
    readonly_fields = ('ip_address', 'referrer', 'admin_notified', 'created_at')
    list_editable = ('handled',)
    ordering = ['-created_at']

    fieldsets = (
        ('Contacto', {
            'fields': ('full_name', 'email', 'phone', 'organization'),
        }),
        ('Proyecto', {
            'fields': ('plan_interest', 'organization_type', 'timeline', 'message'),
        }),
        ('Operación', {
            'fields': ('handled', 'admin_notified', 'ip_address', 'referrer', 'created_at'),
        }),
    )


@admin.register(FranchiseProposal)
class FranchiseProposalAdmin(admin.ModelAdmin):
    """Admin for AI-generated proposals (v3.26)."""
    list_display = ('title', 'inquiry', 'recommended_plan', 'gemini_model', 'created_at')
    list_filter = ('recommended_plan', 'gemini_model')
    search_fields = ('title', 'inquiry__full_name', 'inquiry__email', 'inquiry__organization')
    readonly_fields = ('created_at', 'updated_at', 'raw_gemini_response', 'gemini_model', 'generated_by')
    ordering = ['-created_at']


@admin.register(MVPProposal)
class MVPProposalAdmin(admin.ModelAdmin):
    """v3.54: admin for AI-generated MVP-build proposals."""
    list_display = ('title', 'inquiry', 'recommended_plan', 'gemini_model', 'created_at')
    list_filter = ('recommended_plan', 'gemini_model')
    search_fields = ('title', 'inquiry__full_name', 'inquiry__email', 'inquiry__company')
    readonly_fields = ('created_at', 'updated_at', 'raw_gemini_response', 'gemini_model', 'generated_by')
    ordering = ['-created_at']
