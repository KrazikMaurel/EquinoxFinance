"""v3.14: add org-level daily token budget to AIAssistantConfig (per Yocode_agent.md §2.2 item 8)."""
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('assistant', '0002_alter_aiassistantconfig_model_name'),
    ]

    operations = [
        migrations.AddField(
            model_name='aiassistantconfig',
            name='daily_org_token_limit',
            field=models.PositiveIntegerField(
                default=1000000,
                help_text='Tope total de tokens consumidos por todos los usuarios en 24 horas. 0 = sin límite.',
                verbose_name='Límite Diario de Tokens (Toda la Plataforma)',
            ),
        ),
    ]
