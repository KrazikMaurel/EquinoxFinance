"""
Retention command: delete ChatSession rows that haven't been touched in N days.

Per Yocode_agent.md §4 priority 1 item 2 — required for LFPDPPP / GDPR-style
data minimization. Run weekly via cron:

    0 3 * * 0  cd /path/to/yocode && python manage.py prune_chat_sessions

Options:
    --days N        Threshold in days (default: 180).
    --dry-run       Print what would be deleted without touching the database.

Cascading: deleting a ChatSession cascades to its ChatMessages by FK rule.
"""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.assistant.models import ChatSession, ChatMessage


class Command(BaseCommand):
    help = 'Elimina sesiones de chat IA inactivas más allá del umbral de retención.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--days',
            type=int,
            default=180,
            help='Umbral de inactividad en días (default: 180).',
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Mostrar qué se eliminaría sin tocar la base de datos.',
        )

    def handle(self, *args, **options):
        days = options['days']
        dry_run = options['dry_run']

        if days < 30:
            self.stderr.write(self.style.ERROR(
                f'Umbral demasiado agresivo ({days} días). Mínimo 30 para evitar '
                'borrar conversaciones que el usuario podría retomar. Aborta.'
            ))
            return

        cutoff = timezone.now() - timedelta(days=days)
        stale_sessions = ChatSession.objects.filter(updated_at__lt=cutoff)
        session_count = stale_sessions.count()

        if session_count == 0:
            self.stdout.write(self.style.SUCCESS(
                f'No hay sesiones más viejas que {days} días. Nada que hacer.'
            ))
            return

        # Count messages that would be cascade-deleted (read-only).
        message_count = ChatMessage.objects.filter(session__in=stale_sessions).count()

        if dry_run:
            self.stdout.write(self.style.WARNING(
                f'[DRY RUN] Se eliminarían {session_count} sesiones y '
                f'{message_count} mensajes (más viejos que {days} días).'
            ))
            # Sample first 5 sessions for visibility
            for session in stale_sessions.order_by('updated_at')[:5]:
                self.stdout.write(
                    f'  - Session {session.id} (user={session.user.email}, '
                    f'updated={session.updated_at:%Y-%m-%d}, title="{session.title or "<sin título>"}")'
                )
            if session_count > 5:
                self.stdout.write(f'  ... y {session_count - 5} más.')
            return

        # Live delete
        deleted, breakdown = stale_sessions.delete()
        self.stdout.write(self.style.SUCCESS(
            f'Eliminadas {session_count} sesiones y {message_count} mensajes '
            f'(umbral: {days} días). Total filas afectadas: {deleted}.'
        ))
