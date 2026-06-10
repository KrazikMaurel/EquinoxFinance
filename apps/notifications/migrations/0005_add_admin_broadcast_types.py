"""Add notification types for admin-driven broadcasts (v3.13)."""
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('notifications', '0004_add_invite_email_types'),
    ]

    operations = [
        migrations.AlterField(
            model_name='emailnotification',
            name='notification_type',
            field=models.CharField(
                choices=[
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
                ],
                max_length=50,
                verbose_name='Tipo de Notificación',
            ),
        ),
    ]
