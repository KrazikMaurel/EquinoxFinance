from django.db import models
from django.contrib.auth.models import User


class EmailNotification(models.Model):
    """Record of sent email notifications."""
    
    NOTIFICATION_TYPE = [
        ('welcome', 'Bienvenida'),
        ('payment_reminder', 'Recordatorio de Pago'),
        ('engagement_reminder', 'Recordatorio de Reenganche'),
        ('invite_week1', 'Invitación Semana 1'),
        ('invite_week2', 'Invitación Semana 2'),
        ('invite_final', 'Invitación Final'),
        ('payment_confirmation', 'Confirmación de Pago'),
        ('new_content', 'Nuevo Contenido'),
        ('password_reset', 'Recuperación de Contraseña'),
        ('admin_alert', 'Alerta de Administrador'),
        # v3.13: admin-driven broadcast types
        ('admin_broadcast', 'Difusión del Administrador'),
        ('new_lessons_announcement', 'Anuncio de Nuevas Lecciones'),
        ('free_pass_expiring', 'Aviso de Pase Gratuito por Vencer'),
        # v3.28: free trial expired notification (granted via Django admin)
        ('free_trial_expired', 'Aviso de Trial Expirado'),
        # v3.29: franchise proposal sent from /administracion/solicitudes/<id>/
        ('franchise_proposal_sent', 'Propuesta de Licencia Enviada'),
        # v3.54: MVP-build proposal sent from /administracion/mvps/<id>/
        ('mvp_proposal_sent', 'Propuesta de Prototipo Enviada'),
        # v3.67: customer confirmation receipts auto-sent on form submission
        # (mirrors the admin alert that already fires; closes the "did my
        # request go through?" UX gap on the public B2B funnel).
        ('franchise_inquiry_confirmation', 'Confirmación de Solicitud de Licencia'),
        ('mvp_inquiry_confirmation', 'Confirmación de Solicitud de Prototipo'),
    ]
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='email_notifications',
        null=True,
        blank=True,
        verbose_name='Usuario'
    )
    notification_type = models.CharField(
        max_length=50,
        choices=NOTIFICATION_TYPE,
        verbose_name='Tipo de Notificación'
    )
    recipient_email = models.EmailField(
        verbose_name='Email del Destinatario'
    )
    subject = models.CharField(
        max_length=255,
        verbose_name='Asunto'
    )
    content = models.TextField(
        verbose_name='Contenido'
    )
    
    # Status
    sent = models.BooleanField(
        default=False,
        verbose_name='Enviado'
    )
    sent_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Fecha de Envío'
    )
    error_message = models.TextField(
        blank=True,
        verbose_name='Mensaje de Error'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Notificación por Email'
        verbose_name_plural = 'Notificaciones por Email'
        ordering = ['-created_at']
    
    def __str__(self):
        status = '✓' if self.sent else '✗'
        return f"{status} {self.notification_type} - {self.recipient_email}"
