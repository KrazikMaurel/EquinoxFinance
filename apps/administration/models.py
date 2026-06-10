"""
Administration app models.
"""
from django.contrib.auth.models import User
from django.db import models


class AdminAuditLog(models.Model):
    """
    Append-only audit log of sensitive admin actions (v3.14, per Yocode_agent.md §2.2 item 5).

    Used to track when an admin views, modifies, or deletes another user's data.
    Privacy-relevant — required for LFPDPPP / GDPR-style compliance once the
    platform handles regulated data categories.

    NEVER edit existing rows; this table is append-only by design. To revise an
    entry, append a new row with action='audit_correction'.
    """

    ACTION_CHOICES = [
        ('viewed_user_detail', 'Ver detalle de usuario'),
        ('viewed_chat_session', 'Ver sesión de chat'),
        ('deleted_chat_data', 'Eliminar datos de chat'),
        ('sent_broadcast', 'Enviar correo de difusión'),
        ('modified_user', 'Modificar usuario'),
        ('audit_correction', 'Corrección de auditoría'),
    ]

    admin_user = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='admin_audit_actions',
        verbose_name='Administrador',
        help_text='Quién realizó la acción.',
    )
    target_user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='admin_audit_targets',
        verbose_name='Usuario objetivo',
        help_text='Sobre qué usuario se realizó la acción (puede ser nulo para acciones globales).',
    )
    action = models.CharField(
        max_length=64,
        choices=ACTION_CHOICES,
        verbose_name='Acción',
    )
    details = models.TextField(
        blank=True,
        verbose_name='Detalles',
        help_text='Información adicional (URL, IDs afectados, etc.).',
    )
    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
        verbose_name='Dirección IP',
    )
    timestamp = models.DateTimeField(
        auto_now_add=True,
        db_index=True,
        verbose_name='Marca de tiempo',
    )

    class Meta:
        verbose_name = 'Registro de auditoría'
        verbose_name_plural = 'Registros de auditoría'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['admin_user', '-timestamp']),
            models.Index(fields=['target_user', '-timestamp']),
            models.Index(fields=['action', '-timestamp']),
        ]

    def __str__(self):
        target = self.target_user.email if self.target_user else '<global>'
        return f"[{self.timestamp:%Y-%m-%d %H:%M}] {self.admin_user.email} → {self.action} → {target}"

    @classmethod
    def log(cls, *, admin_user, action, target_user=None, details='', ip_address=None):
        """Convenience helper for emitting an audit row from a view.

        Usage:
            AdminAuditLog.log(
                admin_user=request.user,
                action='viewed_user_detail',
                target_user=other_user,
                ip_address=request.META.get('REMOTE_ADDR'),
            )
        """
        return cls.objects.create(
            admin_user=admin_user,
            action=action,
            target_user=target_user,
            details=details,
            ip_address=ip_address,
        )
