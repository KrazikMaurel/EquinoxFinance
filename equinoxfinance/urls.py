from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Django admin — obscured path to prevent automated scanning and brute force
    path('yc-gestion-interna/', admin.site.urls),
    
    # Landing page (public)
    path('', include('apps.landing.urls', namespace='landing')),
    
    # Authentication
    path('cuentas/', include('apps.accounts.urls', namespace='accounts')),

    # Social Authentication (allauth)
    path('cuentas/social/', include('allauth.urls')),
    
    # Course content (requires auth + payment)
    path('curso/', include('apps.content.urls', namespace='content')),
    
    # Payments
    path('pagos/', include('apps.payments.urls', namespace='payments')),
    
    # AI Assistant (requires auth + payment)
    path('asistente/', include('apps.assistant.urls', namespace='assistant')),

    # Admin panel (requires admin role)
    path('administracion/', include('apps.administration.urls', namespace='administration')),

    # Marketing Studio (Gemini Marketing Engine, admin-only)
    path('administracion/estudio/', include('apps.marketing.urls', namespace='marketing')),
]

# Static and media files in development
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Custom error handlers
handler404 = 'apps.core.views.handler404'
handler500 = 'apps.core.views.handler500'
