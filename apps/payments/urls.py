"""
Payment URL configuration.
"""
from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    # Checkout page
    path('checkout/', views.CheckoutView.as_view(), name='checkout'),

    # Create Stripe checkout session
    path('crear-sesion/', views.CreateCheckoutSessionView.as_view(), name='create_session'),

    # Stripe customer billing portal (manage / cancel subscription)
    path('portal/', views.CreatePortalSessionView.as_view(), name='portal'),

    # Success/Cancel pages
    path('exito/', views.PaymentSuccessView.as_view(), name='success'),
    path('cancelado/', views.PaymentCancelledView.as_view(), name='cancelled'),

    # Stripe webhook
    path('webhook/', views.StripeWebhookView.as_view(), name='webhook'),
]
