# Migration to add invite email notification types (week1, week2, final)

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('notifications', '0003_add_engagement_reminder_type'),
    ]

    operations = [
        migrations.AlterField(
            model_name='emailnotification',
            name='notification_type',
            field=models.CharField(choices=[('welcome', 'Bienvenida'), ('payment_reminder', 'Recordatorio de Pago'), ('engagement_reminder', 'Recordatorio de Reenganche'), ('invite_week1', 'Invitación Semana 1'), ('invite_week2', 'Invitación Semana 2'), ('invite_final', 'Invitación Final'), ('payment_confirmation', 'Confirmación de Pago'), ('new_content', 'Nuevo Contenido'), ('password_reset', 'Recuperación de Contraseña'), ('admin_alert', 'Alerta de Administrador')], max_length=50, verbose_name='Tipo de Notificación'),
        ),
    ]
