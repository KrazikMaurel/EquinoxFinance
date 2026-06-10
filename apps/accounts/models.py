from django.db import models
from django.db.models import F
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone


class UserProfile(models.Model):
    """Extended user profile with payment and course access information."""
    
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )
    is_admin = models.BooleanField(
        default=False,
        verbose_name='Administrador'
    )
    has_paid = models.BooleanField(
        default=False,
        verbose_name='Ha Pagado'
    )
    payment_date = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Fecha de Pago'
    )

    # v3.28: Free trial — admin can grant a 7-day promotional access by
    # checking `is_free_trial`. The system stores when it was granted, when
    # it expires, and whether the expiry email has already been sent. Once
    # `free_trial_ends_at <= now()`, the user is locked out automatically
    # (handled in `can_access_content`) and the management command
    # `expire_free_trials` sends the notification email.
    is_free_trial = models.BooleanField(
        default=False,
        verbose_name='Acceso de prueba (7 días)',
        help_text=(
            'Marca esta casilla para otorgar 7 días de acceso gratuito al '
            'usuario. Se desactiva automáticamente al expirar.'
        ),
    )
    free_trial_started_at = models.DateTimeField(
        null=True, blank=True,
        verbose_name='Inicio del acceso de prueba',
    )
    free_trial_ends_at = models.DateTimeField(
        null=True, blank=True,
        verbose_name='Fin del acceso de prueba',
    )
    free_trial_expiry_notified = models.BooleanField(
        default=False,
        verbose_name='Aviso de expiración enviado',
    )
    stripe_customer_id = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name='ID Cliente Stripe'
    )

    # Stripe Subscriptions (Equinox Finance recurring model: Básico / Pro).
    # `has_paid` remains the single source of truth for content access; these
    # fields track the recurring subscription so the customer portal, billing
    # card and renewal/cancellation webhooks have the context they need.
    SUBSCRIPTION_PLAN_CHOICES = [
        ('', 'Sin suscripción'),
        ('basic', 'Básico'),
        ('pro', 'Pro'),
    ]
    subscription_plan = models.CharField(
        max_length=20,
        choices=SUBSCRIPTION_PLAN_CHOICES,
        blank=True,
        default='',
        verbose_name='Plan de suscripción',
    )
    subscription_status = models.CharField(
        max_length=30,
        blank=True,
        default='',
        verbose_name='Estado de suscripción',
        help_text='Refleja el estado de Stripe: active, trialing, past_due, canceled, etc.',
    )
    stripe_subscription_id = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name='ID Suscripción Stripe',
    )
    subscription_current_period_end = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Fin del periodo actual',
    )

    # Notification preferences
    email_notifications = models.BooleanField(
        default=True,
        verbose_name='Notificaciones por Email'
    )
    
    # Tracking
    last_lesson_viewed = models.ForeignKey(
        'content.Lesson',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='last_viewed_by',
        verbose_name='Última Lección Vista'
    )
    
    # AI Assistant usage tracking
    ai_messages_today = models.PositiveIntegerField(
        default=0,
        verbose_name='Mensajes IA Hoy'
    )
    ai_messages_reset_date = models.DateField(
        null=True,
        blank=True,
        verbose_name='Fecha Reset Mensajes IA'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Perfil de Usuario'
        verbose_name_plural = 'Perfiles de Usuarios'
    
    def __str__(self):
        return f"{self.user.username} - {'Admin' if self.is_admin else 'Estudiante'}"
    
    def grant_access(self):
        """Grant course access after successful payment (idempotent).

        Safe to call from both PaymentSuccessView and webhook concurrently.
        Uses atomic update to avoid race conditions — only sets payment_date
        on the first call so the original timestamp is preserved.
        """
        if self.has_paid:
            return  # Already granted — nothing to do

        # Atomic conditional update: only rows where has_paid is still False
        updated = UserProfile.objects.filter(
            id=self.id,
            has_paid=False
        ).update(
            has_paid=True,
            payment_date=timezone.now()
        )

        if updated:
            # Refresh local instance to reflect DB state
            self.refresh_from_db(fields=['has_paid', 'payment_date'])

    def revoke_access(self):
        """Revoke paid access (subscription canceled or payment lapsed).

        Flips `has_paid` back to False atomically. Admins and active free
        trials still pass `can_access_content` because that property checks
        `is_admin` / the trial dates independently — this only touches the
        paid flag. Idempotent: a no-op when the user already has no paid
        access. Called by the subscription webhooks (deleted / unpaid).
        """
        if not self.has_paid:
            return  # Nothing to revoke
        updated = UserProfile.objects.filter(
            id=self.id,
            has_paid=True,
        ).update(has_paid=False)
        if updated:
            self.refresh_from_db(fields=['has_paid'])

    @property
    def has_active_subscription(self):
        """True when the user holds a Stripe subscription in a paying state."""
        return self.subscription_status in ('active', 'trialing')

    def sync_subscription(self, *, plan=None, status=None,
                          stripe_subscription_id=None, current_period_end=None):
        """Persist the latest Stripe subscription state on the profile.

        Grants access for paying states (active / trialing) and revokes it for
        terminal/unpaid states (canceled / unpaid / incomplete_expired). Only
        the provided fields are updated so partial webhook payloads (e.g. an
        invoice with no plan) don't clobber known values. Safe to call from
        the success view and every subscription webhook.
        """
        fields = []
        if plan is not None:
            self.subscription_plan = plan
            fields.append('subscription_plan')
        if status is not None:
            self.subscription_status = status
            fields.append('subscription_status')
        if stripe_subscription_id is not None:
            self.stripe_subscription_id = stripe_subscription_id
            fields.append('stripe_subscription_id')
        if current_period_end is not None:
            self.subscription_current_period_end = current_period_end
            fields.append('subscription_current_period_end')
        if fields:
            fields.append('updated_at')
            self.save(update_fields=fields)

        # Reconcile content access with the (possibly new) status.
        if status is not None:
            if status in ('active', 'trialing'):
                self.grant_access()
            elif status in ('canceled', 'unpaid', 'incomplete_expired'):
                self.revoke_access()

    @property
    def can_access_content(self):
        """Check if user can access paid content.

        v3.28: also returns True for users with an active free trial
        (`is_free_trial=True` AND `free_trial_ends_at` in the future).
        """
        if self.has_paid or self.is_admin:
            return True
        if self.is_free_trial and self.free_trial_ends_at:
            return self.free_trial_ends_at > timezone.now()
        return False

    @property
    def free_trial_active(self):
        """True only when the user is currently inside an active free trial."""
        if not self.is_free_trial or not self.free_trial_ends_at:
            return False
        return self.free_trial_ends_at > timezone.now()

    @property
    def free_trial_expired(self):
        """True when the trial was granted but has run out."""
        if not self.is_free_trial or not self.free_trial_ends_at:
            return False
        return self.free_trial_ends_at <= timezone.now()
    
    def can_use_ai_assistant(self):
        """Check if user can use AI assistant (daily limit: 50 messages).

        Uses atomic reset to prevent race conditions where concurrent
        requests could both read stale counter values.
        """
        from datetime import date
        today = date.today()

        # Admins have unlimited access
        if self.is_admin:
            return True

        # Atomic reset if new day — prevents concurrent requests from
        # both seeing the old count and both resetting
        if self.ai_messages_reset_date != today:
            UserProfile.objects.filter(
                id=self.id
            ).exclude(
                ai_messages_reset_date=today
            ).update(
                ai_messages_today=0,
                ai_messages_reset_date=today
            )
            self.refresh_from_db(fields=['ai_messages_today', 'ai_messages_reset_date'])

        # Check daily limit (50 messages per day)
        return self.ai_messages_today < 50
    
    def expire_trial_if_due(self):
        """v3.48 / v3.50: single source of truth for "the trial just ended,
        do the expiration work now".

        Sends the "tu acceso de prueba ha terminado" email and atomically
        flips `free_trial_expiry_notified=True` AND `is_free_trial=False`
        so the user reads as deactivated in admin and won't be re-emailed.

        Returns the EmailNotification instance on success, None when the
        trial is not eligible to expire (paid, admin, no trial, still
        active, already notified).

        Safe to call from any number of code paths:
          - The `expire_free_trials` management command (batch).
          - A `post_save` signal on `UserProfile` (admin edited the end date).
          - `PaidUserRequiredMixin` (user hit a protected URL after expiry).
          - The in-process polling thread started by AccountsConfig.ready()
            (v3.50: fires at the actual end-of-trial time, no user touch).

        Race safety (v3.50, **upgraded from v3.48**): uses a try-acquire
        pattern. The atomic flag flip happens FIRST, gated on the trial
        still being in the "needs notifying" state. Only the one caller
        that wins this `.update()` proceeds to send the email. If the
        email send fails, the flag is reverted so a future retry (from
        any path) can pick it up. This prevents duplicate-email under
        heavy concurrency (v3.48 had a small race window where two
        callers could both pass eligibility, both call the email
        service, then race on the flag flip — the loser still sent its
        email). The new pattern eliminates that risk entirely.

        `.update()` does NOT fire post_save, so the signal-driven caller
        cannot recurse on this method.
        """
        # Early returns: cheap in-memory eligibility gate. The atomic
        # UPDATE below repeats these checks at the DB level so a stale
        # in-memory instance can't bypass the gate.
        if self.has_paid or self.is_admin:
            return None
        if not self.is_free_trial:
            return None
        if self.free_trial_expiry_notified:
            return None
        if not self.free_trial_ends_at or self.free_trial_ends_at > timezone.now():
            return None

        now = timezone.now()

        # v3.50 try-acquire: atomic conditional UPDATE flips both flags FIRST.
        # Only the caller that wins this UPDATE goes on to send the email.
        # All other concurrent callers see `updated == 0` and return None
        # (no duplicate email). The WHERE clause is the same as the
        # management command queryset so a row that became ineligible
        # between the in-memory check and the UPDATE (e.g. paid in the
        # meantime) is also caught here.
        updated = UserProfile.objects.filter(
            id=self.id,
            is_free_trial=True,
            free_trial_expiry_notified=False,
            free_trial_ends_at__lte=now,
            has_paid=False,
            is_admin=False,
        ).update(
            free_trial_expiry_notified=True,
            is_free_trial=False,
            updated_at=now,
        )
        if not updated:
            # Someone else already grabbed this trial. Not an error; we
            # just lost the race and our caller treats None as "skip".
            return None

        # We own the email send. Reflect the flip in our in-memory copy.
        self.refresh_from_db(
            fields=['free_trial_expiry_notified', 'is_free_trial', 'updated_at'],
        )

        from apps.notifications.email_service import send_free_trial_expired_email
        try:
            notification = send_free_trial_expired_email(self.user)
        except Exception:
            # Treat any exception as a send failure: revert the flag flip
            # so a future retry can pick it up. Re-raise so the caller
            # can log/alert.
            UserProfile.objects.filter(id=self.id).update(
                free_trial_expiry_notified=False,
                is_free_trial=True,
                updated_at=timezone.now(),
            )
            self.refresh_from_db(
                fields=['free_trial_expiry_notified', 'is_free_trial',
                        'updated_at'],
            )
            raise

        if not (notification and notification.sent):
            # Send returned a failed notification (SMTP error, etc.).
            # Revert the flag flip so a retry can succeed.
            UserProfile.objects.filter(id=self.id).update(
                free_trial_expiry_notified=False,
                is_free_trial=True,
                updated_at=timezone.now(),
            )
            self.refresh_from_db(
                fields=['free_trial_expiry_notified', 'is_free_trial',
                        'updated_at'],
            )

        return notification

    def grant_free_trial(self, days=7):
        """v3.28: helper to start a free trial of N days.

        Sets `is_free_trial=True`, `free_trial_started_at=now`,
        `free_trial_ends_at=now + days`, and resets the
        `free_trial_expiry_notified` flag so the user gets a fresh
        notification when this trial ends. Idempotent on extension:
        calling it again rolls the trial forward by `days`.
        """
        from datetime import timedelta
        now = timezone.now()
        self.is_free_trial = True
        self.free_trial_started_at = now
        self.free_trial_ends_at = now + timedelta(days=days)
        self.free_trial_expiry_notified = False
        self.save(update_fields=[
            'is_free_trial', 'free_trial_started_at',
            'free_trial_ends_at', 'free_trial_expiry_notified', 'updated_at',
        ])

    def save(self, *args, **kwargs):
        """v3.28: auto-fill free-trial dates on the first save where the
        admin just toggled `is_free_trial` to True. Subsequent saves do
        not overwrite the existing dates so admins can extend manually."""
        from datetime import timedelta
        if self.is_free_trial and self.pk:
            # Only set the dates the first time the box is checked.
            try:
                old = UserProfile.objects.get(pk=self.pk)
            except UserProfile.DoesNotExist:
                old = None
            if old and not old.is_free_trial:
                # Just toggled on
                now = timezone.now()
                self.free_trial_started_at = now
                self.free_trial_ends_at = now + timedelta(days=7)
                self.free_trial_expiry_notified = False
        super().save(*args, **kwargs)

    def increment_ai_usage(self):
        """Increment AI message counter atomically to prevent race conditions."""
        from datetime import date
        today = date.today()

        if self.ai_messages_reset_date != today:
            # New day: reset counter atomically
            UserProfile.objects.filter(id=self.id).update(
                ai_messages_today=1,
                ai_messages_reset_date=today
            )
            self.ai_messages_today = 1
            self.ai_messages_reset_date = today
        else:
            # Same day: atomic increment
            UserProfile.objects.filter(id=self.id).update(
                ai_messages_today=F('ai_messages_today') + 1
            )
            self.ai_messages_today += 1


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """Auto-create UserProfile when User is created (safe under concurrency)."""
    if created:
        UserProfile.objects.get_or_create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """Auto-save UserProfile when User is saved."""
    if hasattr(instance, 'profile'):
        instance.profile.save()


@receiver(post_save, sender=UserProfile)
def auto_expire_trial_on_profile_save(sender, instance, created, **kwargs):
    """v3.48: when an admin edits a profile in the Django admin and the
    trial is now expired, run the expiration immediately so the email
    fires without waiting for the nightly `expire_free_trials` command.

    Previously the only path that sent the trial-expired email was the
    management command. A user reported that manually moving
    `free_trial_ends_at` into the past deactivated the account (via
    `can_access_content`) but never sent the email, because no scheduled
    task was configured in production.

    The signal piggybacks on the post_save that admin saves already
    trigger. `expire_trial_if_due()` is internally idempotent + race-safe
    (it uses a conditional UPDATE for the flag flip, which itself does
    NOT fire post_save, so this signal cannot recurse).

    `created=True` is skipped because a freshly-created profile cannot
    yet have an expired trial. `update_fields` is also inspected: if the
    save only touched the AI-usage counters, we skip the expensive check.
    """
    if created:
        return
    update_fields = kwargs.get('update_fields') or set()
    # The trial fields the admin would touch when editing in the panel. If
    # the save only touched unrelated fields (e.g. ai_messages_today), we
    # skip the trial check entirely to keep the hot path cheap. When
    # update_fields is None / empty, Django saved everything, so we do
    # need to check.
    trial_fields = {
        'is_free_trial', 'free_trial_started_at', 'free_trial_ends_at',
        'free_trial_expiry_notified',
    }
    if update_fields and not (set(update_fields) & trial_fields):
        return

    # Delegate to the eligibility-gated method. If the trial is not
    # expired (or not eligible for any reason), this is a no-op.
    try:
        instance.expire_trial_if_due()
    except Exception:
        # Never let a signal break the user-facing save. The management
        # command remains a fallback for anything we miss here.
        import logging
        logging.getLogger(__name__).exception(
            'auto_expire_trial_on_profile_save failed for user %s',
            getattr(instance.user, 'email', '?'),
        )
