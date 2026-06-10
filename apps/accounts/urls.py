"""
Account/Authentication URL configuration.
"""
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from .forms import CustomSetPasswordForm

app_name = 'accounts'

urlpatterns = [
    # Registration
    path('registro/', views.RegisterView.as_view(), name='register'),

    # Login/Logout
    path('iniciar-sesion/', views.CustomLoginView.as_view(), name='login'),
    path('cerrar-sesion/', views.CustomLogoutView.as_view(), name='logout'),

    # Profile
    path('perfil/', views.ProfileView.as_view(), name='profile'),

    # Password reset (uses CustomPasswordResetView for correct domain in emails)
    path('recuperar-contrasena/',
         views.CustomPasswordResetView.as_view(),
         name='password_reset'),

    path('recuperar-contrasena/enviado/',
         auth_views.PasswordResetDoneView.as_view(
             template_name='accounts/password_reset_done.html'
         ),
         name='password_reset_done'),

    path('recuperar-contrasena/<uidb64>/<token>/',
         auth_views.PasswordResetConfirmView.as_view(
             template_name='accounts/password_reset_confirm.html',
             form_class=CustomSetPasswordForm,
             success_url='/cuentas/recuperar-contrasena/completado/'
         ),
         name='password_reset_confirm'),

    path('recuperar-contrasena/completado/',
         auth_views.PasswordResetCompleteView.as_view(
             template_name='accounts/password_reset_complete.html'
         ),
         name='password_reset_complete'),
]
