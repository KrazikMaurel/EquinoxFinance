import os
import sys

from django.apps import AppConfig


class AccountsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.accounts'
    verbose_name = 'Cuentas de Usuario'

    def ready(self):
        """Import signals + start the trial expiration poller.

        v3.50: the poller is the path that makes the trial-expired email
        fire AT the actual end of trial (within POLL_INTERVAL_SECONDS),
        without waiting for the user to log in or any admin action.
        """
        import apps.accounts.models  # noqa - imports signals defined in models

        if self._should_start_trial_poller():
            try:
                from .scheduler import start_trial_expiration_poller
                start_trial_expiration_poller()
            except Exception:
                # The poller is a "nice to have" — if it fails to start
                # for any reason (e.g. DB not yet available during
                # collectstatic), the cron + signal + mixin fallbacks
                # still work. Never let a startup failure break Django.
                import logging
                logging.getLogger(__name__).exception(
                    'Failed to start trial expiration poller',
                )

    def _should_start_trial_poller(self) -> bool:
        """Suppress the poller in non-server contexts so test runs,
        migrations, shells, and management commands don't spawn an
        orphaned background thread that holds DB connections open.
        """
        # Tests: never start. Pytest sets PYTEST_CURRENT_TEST; Django's
        # test runner puts 'test' as a top-level argv. Either signal
        # is enough.
        if os.environ.get('PYTEST_CURRENT_TEST'):
            return False
        if 'test' in sys.argv:
            return False

        # Common one-shot management commands.
        skip_commands = (
            'migrate', 'makemigrations', 'collectstatic', 'shell',
            'createsuperuser', 'changepassword', 'check', 'dbshell',
            'showmigrations', 'sqlmigrate', 'sqlflush', 'flush',
            'loaddata', 'dumpdata', 'inspectdb', 'startapp', 'startproject',
            # Our own management commands shouldn't spawn a poller either.
            'expire_free_trials', 'send_invite_emails', 'seed_lessons',
        )
        for cmd in skip_commands:
            if cmd in sys.argv:
                return False

        # Django dev-server autoreload guard: the autoreloader spawns a
        # child process to run the server, and AppConfig.ready() runs in
        # both. The child sets RUN_MAIN=true. We only want the poller
        # in the child to avoid running it twice in dev.
        if 'runserver' in sys.argv and os.environ.get('RUN_MAIN') != 'true':
            return False

        # An explicit env var lets ops force-disable the poller without
        # editing code, in case it ever misbehaves in production.
        if os.environ.get('YOCODE_DISABLE_TRIAL_POLLER') == '1':
            return False

        return True
