from django.contrib import admin

from .models import (
    EventKit, MarketingAsset, MarketingImage, MarketingStudioConfig, SalesSheet,
)


@admin.register(MarketingStudioConfig)
class MarketingStudioConfigAdmin(admin.ModelAdmin):
    list_display = ('model_name', 'temperature', 'daily_generation_limit',
                    'daily_token_budget', 'is_enabled', 'updated_at')

    def has_add_permission(self, request):
        # Singleton: block adding a second config row.
        return not MarketingStudioConfig.objects.exists()


@admin.register(MarketingAsset)
class MarketingAssetAdmin(admin.ModelAdmin):
    list_display = ('title', 'asset_type', 'business_line', 'goal', 'status',
                    'gemini_model', 'tokens_used', 'created_at')
    list_filter = ('asset_type', 'business_line', 'goal', 'status', 'gemini_model')
    search_fields = ('title', 'topic', 'body')
    readonly_fields = ('created_at', 'updated_at', 'tokens_used', 'gemini_model',
                       'raw_gemini_response', 'structured_payload')
    date_hierarchy = 'created_at'


@admin.register(EventKit)
class EventKitAdmin(admin.ModelAdmin):
    list_display = ('title', 'event_format', 'audience', 'goal', 'status',
                    'gemini_model', 'tokens_used', 'created_at')
    list_filter = ('event_format', 'audience', 'goal', 'status', 'gemini_model')
    search_fields = ('title', 'topic', 'summary')
    readonly_fields = ('created_at', 'updated_at', 'tokens_used', 'gemini_model',
                       'raw_gemini_response', 'structured_payload')
    date_hierarchy = 'created_at'


@admin.register(SalesSheet)
class SalesSheetAdmin(admin.ModelAdmin):
    list_display = ('headline', 'focus', 'status', 'gemini_model', 'tokens_used', 'created_at')
    list_filter = ('focus', 'status', 'gemini_model')
    search_fields = ('headline', 'topic', 'intro')
    readonly_fields = ('created_at', 'updated_at', 'tokens_used', 'gemini_model',
                       'raw_gemini_response', 'structured_payload')
    date_hierarchy = 'created_at'


@admin.register(MarketingImage)
class MarketingImageAdmin(admin.ModelAdmin):
    list_display = ('headline', 'platform', 'purpose', 'theme', 'style', 'generation_source',
                    'status', 'created_at')
    list_filter = ('platform', 'purpose', 'theme', 'style', 'generation_source', 'status')
    search_fields = ('headline', 'topic', 'subtext')
    readonly_fields = ('created_at', 'updated_at', 'tokens_used', 'gemini_model',
                       'generation_source', 'width', 'height', 'structured_payload')
    date_hierarchy = 'created_at'
