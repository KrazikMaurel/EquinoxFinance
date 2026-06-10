from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Payment(models.Model):
    """Payment record for course purchases."""
    
    PAYMENT_STATUS = [
        ('pending', 'Pendiente'),
        ('completed', 'Completado'),
        ('failed', 'Fallido'),
        ('refunded', 'Reembolsado'),
    ]
    
    PAYMENT_METHOD = [
        ('stripe', 'Stripe'),
        ('manual', 'Manual'),
    ]
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='payments',
        verbose_name='Usuario'
    )
    
    # Stripe information
    stripe_payment_intent_id = models.CharField(
        max_length=255,
        unique=True,
        null=True,
        blank=True,
        verbose_name='ID de Payment Intent'
    )
    stripe_checkout_session_id = models.CharField(
        max_length=255,
        unique=True,
        null=True,
        blank=True,
        verbose_name='ID de Checkout Session'
    )
    
    # Payment details
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Monto'
    )
    currency = models.CharField(
        max_length=3,
        default='MXN',
        verbose_name='Moneda'
    )
    status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS,
        default='pending',
        verbose_name='Estado'
    )
    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHOD,
        default='stripe',
        verbose_name='Método de Pago'
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Fecha de Completado'
    )
    
    # Metadata
    receipt_email = models.EmailField(
        blank=True,
        verbose_name='Email del Recibo'
    )
    
    class Meta:
        verbose_name = 'Pago'
        verbose_name_plural = 'Pagos'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Pago #{self.id} - {self.user.username} - ${self.amount} {self.currency}"
    
    def complete_payment(self):
        """Mark payment as completed and grant user access."""
        self.status = 'completed'
        self.completed_at = timezone.now()
        self.save()
        
        # Grant access to user
        self.user.profile.grant_access()


class PaymentLog(models.Model):
    """Log of payment-related events for debugging."""
    
    payment = models.ForeignKey(
        Payment,
        on_delete=models.CASCADE,
        related_name='logs',
        null=True,
        blank=True,
        verbose_name='Pago'
    )
    event_type = models.CharField(
        max_length=100,
        verbose_name='Tipo de Evento'
    )
    event_data = models.JSONField(
        default=dict,
        verbose_name='Datos del Evento'
    )
    stripe_event_id = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name='ID de Evento Stripe'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Log de Pago'
        verbose_name_plural = 'Logs de Pagos'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.event_type} - {self.created_at}"
