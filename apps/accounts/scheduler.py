"""
v3.50: In-process polling thread for trial expiration.

A user reported in bugs.md that the trial-expiration email previously
only fired when the user attempted to access the platform after their
trial expired. They wanted the email to fire AT the exact end-of-trial
time, without any user involvement.

This module provides `start_trial_expiration_poller()`, which spawns a
single daemon thread per Python process. The thread wakes every
`POLL_INTERVAL_SECONDS` (60 by default), queries for trials that have
just expired but haven't been notified yet, and calls
`UserProfile.expire_trial_if_due()` on each one. That method is
race-safe (try-acquire pattern, v3.50) so even when multiple workers
each spawn their own poller, only one wins the flag flip per trial,
preventing duplicate emails.

The poller is started from `apps/accounts/apps.py::AccountsConfig.ready()`
with guards that skip it during tests, migrations, shell, and other
non-server invocations. In production on PythonAnywhere (or any WSGI
host), every worker process spawns one poller; the race-safe
expire_trial_if_due ensures correctness across workers.

Why a polling thread and not APScheduler / Celery / cron:
  - No new dependencies (pure stdlib + Django ORM).
  - Survives Django autoreload (daemon thread dies with its parent).
  - Works in any WSGI environment without external infrastructure.
  - 60-second granularity is close enough to "exactly at end of trial"
    for the user's stated SLA, and easy to tighten if needed.

Trade-offs accepted:
  - Up to 60 seconds of delay between the trial's actual end time and
    the email send. For finer granularity, lower POLL_INTERVAL_SECONDS.
  - Each WSGI worker runs its own poller. The race-safe
    expire_trial_if_due makes this correct but slightly wasteful
    (N workers each query the same DB every minute). For YoCode's
    scale (single-digit trials at any time), this is negligible.
  - In-process means the poller goes away if the Django process is
    cycling between requests. The `expire_free_trials` management
    command is still recommended as a nightly fallback for any
    expirations that fell into a window where no worker was alive.
"""
import logging
import threading
import time
from typing import Optional

logger = logging.getLogger(__name__)

# Public knob: how often the poller wakes. 60s is "near-real-time" for
# the v3.50 SLA. Tests can monkey-patch this to a very short value to
# verify the thread runs without making the test slow.
POLL_INTERVAL_SECONDS = 60

# Single-instance guard. Module-level state lives for the lifetime of
# this Python process; multiple WSGI workers each have their own copy.
_poller_thread: Optional['_TrialExpirationPoller'] = None
_poller_lock = threading.Lock()


class _TrialExpirationPoller(threading.Thread):
    """Daemon thread that polls the DB for expired-but-unnotified trials."""

    daemon = True
    name = 'yocode-trial-expiration-poller'

    def __init__(self, interval_seconds: int = POLL_INTERVAL_SECONDS,
                 stop_event: Optional[threading.Event] = None):
        super().__init__(daemon=True)
        self.interval_seconds = interval_seconds
        # Tests can pass an Event to stop the thread cleanly between
        # iterations. Production never sets this — the thread runs for
        # the lifetime of the process.
        self.stop_event = stop_event or threading.Event()

    def run(self) -> None:
        logger.info(
            'Trial expiration poller started (interval=%ds)',
            self.interval_seconds,
        )
        while not self.stop_event.is_set():
            try:
                self._iterate_once()
            except Exception:
                logger.exception('Trial expiration poller iteration failed')
            # Wait either for the interval or for a stop signal, whichever
            # comes first. Using Event.wait instead of time.sleep so tests
            # can interrupt the thread cleanly.
            if self.stop_event.wait(timeout=self.interval_seconds):
                break
        logger.info('Trial expiration poller stopped')

    def _iterate_once(self) -> int:
        """Run a single poll iteration: find eligible trials, expire each.
        Returns the number of trials that were successfully expired.
        Designed to be safe to call directly from a test.
        """
        # Lazy imports so the module can be imported during Django setup
        # without forcing the ORM to be ready.
        from django.db import close_old_connections
        from django.utils import timezone
        from apps.accounts.models import UserProfile

        try:
            now = timezone.now()
            qs = UserProfile.objects.filter(
                is_free_trial=True,
                free_trial_ends_at__lte=now,
                free_trial_expiry_notified=False,
                has_paid=False,
                is_admin=False,
            ).select_related('user')

            expired = 0
            for profile in qs:
                try:
                    notification = profile.expire_trial_if_due()
                    if notification and notification.sent:
                        expired += 1
                except Exception:
                    logger.exception(
                        'Failed to expire trial for user %s',
                        getattr(profile.user, 'email', '?'),
                    )
            if expired:
                logger.info('Trial expiration poller expired %d trial(s)', expired)
            return expired
        finally:
            # Release any DB connections we opened so they don't pile up.
            # Django reuses thread-local connections; close_old_connections
            # closes ones whose age exceeds CONN_MAX_AGE.
            close_old_connections()


def start_trial_expiration_poller(
    interval_seconds: int = POLL_INTERVAL_SECONDS,
) -> Optional[_TrialExpirationPoller]:
    """Start the poller thread for this Python process.

    Idempotent: calling more than once returns the existing thread
    instead of spawning a second one. This matters because Django's
    autoreloader can call AppConfig.ready() twice on dev restarts.

    Returns the running thread (existing or newly started), or None if
    the start was suppressed (currently never, but reserved for future
    feature flags).
    """
    global _poller_thread
    with _poller_lock:
        if _poller_thread is not None and _poller_thread.is_alive():
            return _poller_thread
        _poller_thread = _TrialExpirationPoller(interval_seconds=interval_seconds)
        _poller_thread.start()
        return _poller_thread


def stop_trial_expiration_poller() -> None:
    """Stop the poller. Test-only helper.

    Production never calls this; the daemon thread dies when the
    process exits. Tests use this to keep test runs deterministic.
    """
    global _poller_thread
    with _poller_lock:
        if _poller_thread is None:
            return
        _poller_thread.stop_event.set()
        # Give the thread a brief moment to exit cleanly so subsequent
        # tests start from a known clean state.
        _poller_thread.join(timeout=5)
        _poller_thread = None
