"""
Email notification service for Equinox Finance.
Handles sending welcome emails, payment reminders, and admin alerts.
"""
import logging
# v3.75: switched inline-logo attachment from `email.message.MIMEPart` to
# `email.mime.image.MIMEImage`. Production crashed with "content must be
# provided" on every free_trial_expired email at 2026-05-29 14:15 because
# the prod box runs Django ≤5.x where `EmailMessage.attach()` only
# isinstance-checks for `email.mime.base.MIMEBase`. Django 6 added a
# `MIMEPart` branch (so dev tests passed), but 5.x falls through to the
# `content is None` raise. `MIMEImage` is a `MIMEBase` subclass so it works
# on every supported Django version.
from email.mime.base import MIMEBase
from email.mime.image import MIMEImage
from email import encoders

from django.conf import settings
from django.contrib.staticfiles import finders
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils import timezone
from django.utils.html import strip_tags

from .models import EmailNotification

logger = logging.getLogger(__name__)

# Path inside STATICFILES_DIRS for the brand logo embedded as cid:logo in
# every email. Kept as a constant so tests + templates stay in sync.
EMAIL_LOGO_STATIC_PATH = 'images/logo-primary.png'
EMAIL_LOGO_CID = 'logo'

_LOGO_BYTES_CACHE: bytes | None = None


def _load_logo_bytes() -> bytes | None:
    """Read the brand logo from staticfiles once and cache it in-process.

    Returns None if the logo file cannot be located so callers can skip the
    inline attachment gracefully instead of failing the email send.
    """
    global _LOGO_BYTES_CACHE
    if _LOGO_BYTES_CACHE is not None:
        return _LOGO_BYTES_CACHE

    logo_path = finders.find(EMAIL_LOGO_STATIC_PATH)
    if not logo_path:
        logger.warning(
            "Email logo not found via staticfiles finder: %s",
            EMAIL_LOGO_STATIC_PATH,
        )
        return None

    try:
        with open(logo_path, 'rb') as f:
            _LOGO_BYTES_CACHE = f.read()
    except OSError as e:
        logger.warning("Failed reading email logo at %s: %s", logo_path, e)
        return None

    return _LOGO_BYTES_CACHE


def _build_inline_logo() -> MIMEBase | None:
    """Build a `MIMEImage` (a `MIMEBase` subclass) for the brand logo,
    referenced as `cid:logo` in `base_email.html`.

    Uses Content-ID + `Content-Disposition: inline` so the image renders
    embedded in every modern client (Gmail, Outlook, Apple Mail) without
    depending on SITE_URL being reachable.

    Returns `None` if the asset cannot be loaded so the email still sends
    (the alt text "Equinox Finance" then becomes the fallback) rather than failing
    outright. The return type is `MIMEBase` because Django's
    `EmailMessage.attach()` historically only isinstance-checks for
    `MIMEBase`; Django 6 added a `MIMEPart` branch but the prod box may be
    on an older Django version, so we standardize on the always-supported
    `MIMEBase` path to avoid the "content must be provided" ValueError.
    """
    data = _load_logo_bytes()
    if not data:
        # Empty bytes would still serialize but produce a broken attachment;
        # treat it the same as missing.
        return None

    img = MIMEImage(data, _subtype='png')
    # Strip the default Content-Disposition (MIMEImage defaults to "attachment");
    # we want it "inline" so Gmail/Apple Mail embed it via the cid:logo reference.
    if img.get('Content-Disposition'):
        del img['Content-Disposition']
    img.add_header('Content-ID', f'<{EMAIL_LOGO_CID}>')
    img.add_header(
        'Content-Disposition', 'inline', filename='logo-primary.png',
    )
    return img


def _send_email(user, notification_type, recipient_email, subject, template_name, context, attachments=None):
    """
    Internal helper: renders template, sends email, logs to EmailNotification model.

    Args:
        user: User instance (or None for admin alerts)
        notification_type: str, one of EmailNotification.NOTIFICATION_TYPE choices
        recipient_email: str, destination email address
        subject: str, email subject line
        template_name: str, path to HTML template
        context: dict, template context variables
        attachments: optional list of (filename, content_bytes, mimetype) tuples
            (v3.29: used by send_franchise_proposal_email to attach the PDF).

    Returns:
        EmailNotification instance
    """
    context.update({
        'site_url': settings.SITE_URL,
        'project_name': getattr(settings, 'PROJECT_NAME', 'Equinox Finance'),
        'current_year': timezone.now().year,
    })

    html_content = render_to_string(template_name, context)
    text_content = strip_tags(html_content)

    notification = EmailNotification.objects.create(
        user=user,
        notification_type=notification_type,
        recipient_email=recipient_email,
        subject=subject,
        content=text_content[:1000],
        sent=False,
    )

    try:
        email = EmailMultiAlternatives(
            subject=subject,
            body=text_content,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[recipient_email],
        )
        email.attach_alternative(html_content, 'text/html')

        # Embed brand logo inline so it renders in every email client without
        # depending on SITE_URL reachability or "show external images" prompts.
        # Content-ID + Content-Disposition: inline let modern clients resolve
        # the cid:logo reference even when the part lives in multipart/mixed.
        #
        # v3.75: wrapped in try/except so a future Django attach() signature
        # change can't take down every transactional email again. The body
        # always has an alt-text fallback ("Equinox Finance"), so silently skipping
        # the embedded logo on an attach failure is preferable to failing the
        # whole send. The exception is logged at warning level so a regression
        # is observable in the Sentry / log stream without paging anyone.
        logo_part = _build_inline_logo()
        if logo_part is not None:
            try:
                email.attach(logo_part)
            except (ValueError, TypeError) as logo_err:
                logger.warning(
                    "Inline logo attach failed for %s to %s (%s); "
                    "email will still send without embedded logo.",
                    notification_type, recipient_email, logo_err,
                )

        if attachments:
            for filename, content_bytes, mimetype in attachments:
                # v3.67 fix for "content must be provided": Django 6's
                # EmailMessage.attach() raises ValueError when content is
                # None/empty. We never want a missing/empty attachment to
                # block the email; log a warning and skip the attachment
                # instead. Callers responsible for the artifact (PDF
                # generators) should also guard against empty output.
                if not content_bytes:
                    logger.warning(
                        "Skipping attachment '%s' for %s to %s: empty content",
                        filename, notification_type, recipient_email,
                    )
                    continue
                email.attach(filename, content_bytes, mimetype)
        email.send(fail_silently=False)

        notification.sent = True
        notification.sent_at = timezone.now()
        notification.save()

        logger.info(f"Email sent: {notification_type} to {recipient_email}")

    except Exception as e:
        notification.error_message = str(e)
        notification.save()
        logger.error(f"Email failed: {notification_type} to {recipient_email}: {e}")

    return notification


def send_welcome_email(user):
    """
    Send welcome email to a newly registered user.
    Idempotent: checks if a welcome email was already sent to this user.
    """
    if EmailNotification.objects.filter(
        user=user,
        notification_type='welcome',
        sent=True
    ).exists():
        logger.info(f"Welcome email already sent to {user.email}, skipping.")
        return None

    context = {
        'user': user,
        'first_name': user.first_name or user.username,
        'checkout_url': f"{settings.SITE_URL}/pagos/checkout/",
    }

    return _send_email(
        user=user,
        notification_type='welcome',
        recipient_email=user.email,
        subject='Bienvenid@ a Equinox Finance - Construye lo que sea con IA',
        template_name='notifications/emails/welcome.html',
        context=context,
    )


def send_payment_reminder_email(user):
    """
    Send 24-hour payment reminder to user who registered but hasn't paid.
    Idempotent: checks if a reminder was already sent to this user.
    """
    if EmailNotification.objects.filter(
        user=user,
        notification_type='payment_reminder',
        sent=True
    ).exists():
        logger.info(f"Payment reminder already sent to {user.email}, skipping.")
        return None

    context = {
        'user': user,
        'first_name': user.first_name or user.username,
        'checkout_url': f"{settings.SITE_URL}/pagos/checkout/",
        'course_price': settings.COURSE_PRICE_DISPLAY,
    }

    return _send_email(
        user=user,
        notification_type='payment_reminder',
        recipient_email=user.email,
        subject='No te quedes atrás - Completa tu inscripción en Equinox Finance',
        template_name='notifications/emails/payment_reminder.html',
        context=context,
    )


def send_engagement_reminder_email(user):
    """
    Send weekly engagement reminder to user who hasn't logged in for 7+ days.
    Idempotent: checks if an engagement reminder was already sent to this user.
    """
    if EmailNotification.objects.filter(
        user=user,
        notification_type='engagement_reminder',
        sent=True
    ).exists():
        logger.info(f"Engagement reminder already sent to {user.email}, skipping.")
        return None

    context = {
        'user': user,
        'first_name': user.first_name or user.username,
        'dashboard_url': f"{settings.SITE_URL}/curso/dashboard/",
    }

    return _send_email(
        user=user,
        notification_type='engagement_reminder',
        recipient_email=user.email,
        subject=f'{user.first_name or user.username}, tu idea sigue esperando',
        template_name='notifications/emails/engagement_reminder.html',
        context=context,
    )


def send_invite_week1_email(user):
    """
    Send first invite email to user who registered 7+ days ago without paying.
    Idempotent: checks if this invite was already sent to this user.
    """
    if EmailNotification.objects.filter(
        user=user,
        notification_type='invite_week1',
        sent=True
    ).exists():
        logger.info(f"Invite week1 already sent to {user.email}, skipping.")
        return None

    context = {
        'user': user,
        'first_name': user.first_name or user.username,
        'checkout_url': f"{settings.SITE_URL}/pagos/checkout/",
        'course_price': settings.COURSE_PRICE_DISPLAY,
    }

    return _send_email(
        user=user,
        notification_type='invite_week1',
        recipient_email=user.email,
        subject=f'{user.first_name or user.username}, tu idea millonaria ya no necesita un programador',
        template_name='notifications/emails/invite_week1.html',
        context=context,
    )


def send_invite_week2_email(user):
    """
    Send second invite email to user who registered 14+ days ago without paying.
    Idempotent: checks if this invite was already sent to this user.
    """
    if EmailNotification.objects.filter(
        user=user,
        notification_type='invite_week2',
        sent=True
    ).exists():
        logger.info(f"Invite week2 already sent to {user.email}, skipping.")
        return None

    context = {
        'user': user,
        'first_name': user.first_name or user.username,
        'checkout_url': f"{settings.SITE_URL}/pagos/checkout/",
        'course_price': settings.COURSE_PRICE_DISPLAY,
    }

    return _send_email(
        user=user,
        notification_type='invite_week2',
        recipient_email=user.email,
        subject=f'{user.first_name or user.username}, ¿todavía estás pensándolo?',
        template_name='notifications/emails/invite_week2.html',
        context=context,
    )


def send_invite_final_email(user):
    """
    Send final invite email to user who registered 21+ days ago without paying.
    Idempotent: checks if this invite was already sent to this user.
    This is the last email in the drip sequence.
    """
    if EmailNotification.objects.filter(
        user=user,
        notification_type='invite_final',
        sent=True
    ).exists():
        logger.info(f"Invite final already sent to {user.email}, skipping.")
        return None

    context = {
        'user': user,
        'first_name': user.first_name or user.username,
        'checkout_url': f"{settings.SITE_URL}/pagos/checkout/",
        'course_price': settings.COURSE_PRICE_DISPLAY,
    }

    return _send_email(
        user=user,
        notification_type='invite_final',
        recipient_email=user.email,
        subject=f'{user.first_name or user.username}, último recordatorio de Equinox Finance',
        template_name='notifications/emails/invite_final.html',
        context=context,
    )


def send_admin_new_registration_email(user, registration_method='Email/Contraseña'):
    """
    Send admin notification when a new user registers on the platform.
    """
    context = {
        'user': user,
        'user_email': user.email,
        'user_name': user.get_full_name() or user.username,
        'username': user.username,
        'registration_method': registration_method,
        'registration_date': timezone.now(),
        'admin_url': f"{settings.SITE_URL}/administracion/usuarios/",
    }

    return _send_email(
        user=None,
        notification_type='admin_alert',
        recipient_email=settings.ADMIN_EMAIL,
        subject=f'Nuevo usuario registrado - {user.get_full_name() or user.email}',
        template_name='notifications/emails/admin_new_registration.html',
        context=context,
    )


def send_new_lessons_announcement_email(user, announcement_title='', announcement_body='', lesson=None):
    """
    Send the "nuevas lecciones disponibles" announcement to a user.
    Pre-created admin broadcast template (v3.13, lesson-aware in v3.15).

    Args:
        user: target User instance.
        announcement_title: optional headline override (e.g., "3 lecciones nuevas en
            Herramientas reales"). Falls back to a generic title.
        announcement_body: optional body override describing the new content.
        lesson: optional Lesson instance. When provided, the email is auto-built
            from the lesson's metadata (number, title, subtitle, URL) and overrides
            the manual title/body fields. This is the v3.15 "lesson published"
            automated flow used by the admin Communication panel.
    """
    if lesson is not None:
        lesson_url = f"{settings.SITE_URL}{lesson.get_absolute_url()}"
        subject = f'Nueva lección disponible: Lección {lesson.number}, {lesson.title}'
        announcement_title = f'Lección {lesson.number}: {lesson.title}'
        announcement_body = lesson.subtitle or lesson.description[:200]
    else:
        lesson_url = ''
        subject = 'Nuevas lecciones disponibles en Equinox Finance'

    context = {
        'user': user,
        'first_name': user.first_name or user.username,
        'dashboard_url': f"{settings.SITE_URL}/curso/dashboard/",
        'announcement_title': announcement_title,
        'announcement_body': announcement_body,
        'lesson': lesson,
        'lesson_url': lesson_url,
    }

    return _send_email(
        user=user,
        notification_type='new_lessons_announcement',
        recipient_email=user.email,
        subject=subject,
        template_name='notifications/emails/new_lessons_announcement.html',
        context=context,
    )


def send_free_pass_expiring_email(user):
    """
    Send the "tu pase gratuito está por vencer" email to a user who received free
    access during the MVP phase. Encourages them to convert to paid before access
    is revoked. Pre-created admin broadcast template (v3.13).
    """
    context = {
        'user': user,
        'first_name': user.first_name or user.username,
        'checkout_url': f"{settings.SITE_URL}/pagos/checkout/",
        'course_price': settings.COURSE_PRICE_DISPLAY,
    }

    return _send_email(
        user=user,
        notification_type='free_pass_expiring',
        recipient_email=user.email,
        subject='Tu pase gratuito de Equinox Finance está por vencer',
        template_name='notifications/emails/free_pass_expiring.html',
        context=context,
    )


def send_admin_broadcast_email(user, subject, body_html, cta_url='', cta_label=''):
    """
    Send a free-form admin broadcast email to a single user.
    The admin composes the subject + body in HTML; the optional CTA renders an
    accent-orange button. Used by the admin Communication panel (v3.13) when no
    pre-created template fits.

    Args:
        user: target User instance.
        subject: email subject line.
        body_html: HTML body content (admin-supplied; rendered with `|safe`).
        cta_url: optional CTA button URL.
        cta_label: optional CTA button label.
    """
    context = {
        'user': user,
        'first_name': user.first_name or user.username,
        'subject': subject,
        'body_html': body_html,
        'cta_url': cta_url,
        'cta_label': cta_label,
    }

    return _send_email(
        user=user,
        notification_type='admin_broadcast',
        recipient_email=user.email,
        subject=subject,
        template_name='notifications/emails/admin_broadcast.html',
        context=context,
    )


def send_free_trial_expired_email(user):
    """Send the "tu acceso de prueba ha terminado" email when a 7-day
    free trial granted by an admin expires (v3.28).

    Idempotent: checks if a free_trial_expired email was already sent for
    THIS particular trial. The trial's `free_trial_expiry_notified` flag
    is the system of record for that. Caller should check + flip the flag.
    """
    context = {
        'user': user,
        'first_name': user.first_name or user.username,
        'checkout_url': f"{settings.SITE_URL}/pagos/checkout/",
        'course_price': settings.COURSE_PRICE_DISPLAY,
    }

    return _send_email(
        user=user,
        notification_type='free_trial_expired',
        recipient_email=user.email,
        subject='Tu acceso de prueba a Equinox Finance ha terminado',
        template_name='notifications/emails/free_trial_expired.html',
        context=context,
    )


def send_franchise_inquiry_admin_email(inquiry):
    """Send the admin a notification when a new B2B franchise lead submits the
    contact form at /franquicia/contacto/. v3.24.

    The email goes to settings.ADMIN_EMAIL with all the lead's details so the
    team can respond within 48 hours and book the discovery call.

    Args:
        inquiry: FranchiseInquiry model instance.
    """
    context = {
        'inquiry': inquiry,
        'inquiry_full_name': inquiry.full_name,
        'inquiry_email': inquiry.email,
        'inquiry_organization': inquiry.organization or '(no especificada)',
        'inquiry_phone': inquiry.phone or '(no especificado)',
        'inquiry_plan_display': inquiry.get_plan_interest_display(),
        'inquiry_organization_type_display': (
            inquiry.get_organization_type_display() if inquiry.organization_type else '(no especificado)'
        ),
        'inquiry_timeline_display': (
            inquiry.get_timeline_display() if inquiry.timeline else '(no especificado)'
        ),
        'inquiry_message': inquiry.message or '(sin mensaje)',
        'inquiry_id': inquiry.id,
        'inquiry_created_at': inquiry.created_at,
    }

    return _send_email(
        user=None,
        notification_type='admin_alert',
        recipient_email=settings.ADMIN_EMAIL,
        subject=f'Nueva solicitud de licencia: {inquiry.full_name} ({inquiry.get_plan_interest_display()})',
        template_name='notifications/emails/franchise_inquiry_admin.html',
        context=context,
    )


def send_contact_message_admin_email(message):
    """v3.53: notify the admin when a new contact / feedback message lands.

    Triggered from the public /contacto/ form. Goes to settings.ADMIN_EMAIL
    with the full message body so the admin can respond directly without
    opening the admin panel.

    Args:
        message: ContactMessage model instance.
    """
    context = {
        'message': message,
        'message_full_name': message.full_name,
        'message_email': message.email,
        'message_subject_display': message.get_subject_display(),
        'message_body': message.message,
        'message_id': message.id,
        'message_created_at': message.created_at,
    }
    return _send_email(
        user=None,
        notification_type='admin_alert',
        recipient_email=settings.ADMIN_EMAIL,
        subject=f'Nuevo mensaje de contacto: {message.full_name} · {message.get_subject_display()}',
        template_name='notifications/emails/contact_message_admin.html',
        context=context,
    )


def send_mvp_inquiry_admin_email(inquiry):
    """v3.53: notify the admin when a new MVP-build lead lands.

    Mirrors `send_franchise_inquiry_admin_email`. Goes to settings.ADMIN_EMAIL
    with the prospect's idea summary + budget/timeline/stage so the admin
    can decide whether to fast-track or qualify before the discovery call.

    Args:
        inquiry: MVPInquiry model instance.
    """
    context = {
        'inquiry': inquiry,
        'inquiry_full_name': inquiry.full_name,
        'inquiry_email': inquiry.email,
        'inquiry_company': inquiry.company or '(sin nombre de proyecto)',
        'inquiry_phone': inquiry.phone or '(no especificado)',
        'inquiry_stage_display': inquiry.get_stage_display(),
        'inquiry_budget_display': inquiry.get_budget_display(),
        'inquiry_timeline_display': (
            inquiry.get_timeline_display() if inquiry.timeline else '(no especificado)'
        ),
        'inquiry_idea_summary': inquiry.idea_summary,
        'inquiry_id': inquiry.id,
        'inquiry_created_at': inquiry.created_at,
    }
    return _send_email(
        user=None,
        notification_type='admin_alert',
        recipient_email=settings.ADMIN_EMAIL,
        subject=f'Nueva solicitud de Prototipo: {inquiry.full_name} · {inquiry.get_stage_display()}',
        template_name='notifications/emails/mvp_inquiry_admin.html',
        context=context,
    )


def send_franchise_inquiry_confirmation_email(inquiry):
    """v3.67: send the franchise prospect a confirmation receipt right after
    they submit /franquicia/contacto/.

    Companion to `send_franchise_inquiry_admin_email`. The admin alert
    notifies the team; this confirmation notifies the prospect that the
    submission actually went through and tells them what to expect (48-hour
    response, 30-min discovery call). Closes the "did my request go through?"
    UX gap that the public B2B funnel had before this release.

    Args:
        inquiry: FranchiseInquiry model instance.
    """
    first_name = inquiry.full_name.split()[0] if inquiry.full_name else 'amigo'

    context = {
        'inquiry': inquiry,
        'first_name': first_name,
        'organization': inquiry.organization or '',
        'inquiry_plan_display': inquiry.get_plan_interest_display(),
        'inquiry_timeline_display': (
            inquiry.get_timeline_display() if inquiry.timeline else ''
        ),
    }

    return _send_email(
        user=None,
        notification_type='franchise_inquiry_confirmation',
        recipient_email=inquiry.email,
        subject='Recibimos tu solicitud de licencia · Equinox Finance',
        template_name='notifications/emails/franchise_inquiry_confirmation.html',
        context=context,
    )


def send_mvp_inquiry_confirmation_email(inquiry):
    """v3.67: send the MVP prospect a confirmation receipt right after they
    submit /mvp/contacto/.

    Companion to `send_mvp_inquiry_admin_email`. Same role + UX gap as the
    franchise equivalent above. Subject and body adapted for the Prototipo
    product naming (per v3.61 sitewide rename).

    Args:
        inquiry: MVPInquiry model instance.
    """
    first_name = inquiry.full_name.split()[0] if inquiry.full_name else 'amigo'

    context = {
        'inquiry': inquiry,
        'first_name': first_name,
        'company': inquiry.company or '',
        'inquiry_stage_display': inquiry.get_stage_display(),
        'inquiry_budget_display': inquiry.get_budget_display(),
        'inquiry_timeline_display': (
            inquiry.get_timeline_display() if inquiry.timeline else ''
        ),
    }

    return _send_email(
        user=None,
        notification_type='mvp_inquiry_confirmation',
        recipient_email=inquiry.email,
        subject='Recibimos tu solicitud de Prototipo · Equinox Finance',
        template_name='notifications/emails/mvp_inquiry_confirmation.html',
        context=context,
    )


def send_franchise_proposal_email(inquiry, proposal, custom_message='', pdf_bytes=None, pdf_filename=None):
    """v3.29: send a generated franchise proposal to the inquiry's contact
    with the proposal PDF attached.

    Triggered from `/administracion/solicitudes/<id>/enviar-propuesta/<proposal_id>/`
    after the admin previews + confirms. Marks the inquiry as handled.

    Args:
        inquiry: FranchiseInquiry instance.
        proposal: FranchiseProposal instance.
        custom_message: optional admin-authored note rendered above the
            highlights card (preserves line breaks via white-space:pre-line).
        pdf_bytes: optional pre-rendered PDF bytes. If None, the function
            will render it from the proposal on the fly.
        pdf_filename: optional filename for the attachment. Defaults to
            '{filename_slug}-yocode-propuesta.pdf'.
    """
    from apps.landing.proposal_pdf import render_proposal_pdf

    if pdf_bytes is None:
        pdf_bytes = render_proposal_pdf(proposal)
    if not pdf_bytes:
        # v3.67: guard against silently-empty PDF output. If we reach this
        # point with no bytes, the generator failed without raising. Raise
        # a clear ValueError so the calling view surfaces a useful message
        # instead of "content must be provided." from Django's attach().
        raise ValueError(
            f'render_proposal_pdf returned empty bytes for proposal {proposal.pk}; '
            'cannot attach to franchise proposal email.'
        )
    if not pdf_filename:
        pdf_filename = f'{proposal.filename_slug}-yocode-propuesta.pdf'

    first_name = inquiry.full_name.split()[0] if inquiry.full_name else 'amigo'

    context = {
        'inquiry': inquiry,
        'proposal': proposal,
        'first_name': first_name,
        'organization': inquiry.organization or '',
        'proposal_title': proposal.title,
        'recommended_plan': proposal.get_recommended_plan_display(),
        'timeline_weeks': proposal.timeline_weeks,
        'custom_message': custom_message,
    }

    return _send_email(
        user=None,
        notification_type='franchise_proposal_sent',
        recipient_email=inquiry.email,
        subject=f'Tu propuesta personalizada de Equinox Finance: {proposal.title}',
        template_name='notifications/emails/franchise_proposal.html',
        context=context,
        attachments=[(pdf_filename, pdf_bytes, 'application/pdf')],
    )


def send_mvp_proposal_email(inquiry, proposal, custom_message='', pdf_bytes=None, pdf_filename=None):
    """v3.54: send a generated MVP proposal to the inquiry's contact with the
    proposal PDF attached.

    Triggered from `/administracion/mvps/<id>/enviar-propuesta/<proposal_id>/`
    after the admin previews + confirms. Marks the MVP inquiry as handled.

    Args:
        inquiry: MVPInquiry instance.
        proposal: MVPProposal instance.
        custom_message: optional admin-authored note rendered above the
            highlights card (preserves line breaks via white-space:pre-line).
        pdf_bytes: optional pre-rendered PDF bytes. If None, the function
            renders it from the proposal on the fly.
        pdf_filename: optional filename for the attachment. Defaults to
            '{filename_slug}-yocode-mvp-propuesta.pdf'.
    """
    from apps.landing.mvp_proposal_pdf import render_mvp_proposal_pdf

    if pdf_bytes is None:
        pdf_bytes = render_mvp_proposal_pdf(proposal)
    if not pdf_bytes:
        # v3.67: same guard as send_franchise_proposal_email. An empty PDF
        # was the original "content must be provided." root cause: the
        # admin view passed `pdf_bytes=...` straight into Django's
        # EmailMessage.attach(), which raises that exact message when the
        # content is empty/None.
        raise ValueError(
            f'render_mvp_proposal_pdf returned empty bytes for proposal {proposal.pk}; '
            'cannot attach to MVP proposal email.'
        )
    if not pdf_filename:
        pdf_filename = f'{proposal.filename_slug}-yocode-mvp-propuesta.pdf'

    first_name = inquiry.full_name.split()[0] if inquiry.full_name else 'amigo'

    context = {
        'inquiry': inquiry,
        'proposal': proposal,
        'first_name': first_name,
        'company': inquiry.company or '',
        'proposal_title': proposal.title,
        'recommended_plan': proposal.get_recommended_plan_display(),
        'timeline_weeks': proposal.timeline_weeks,
        'investment_total': proposal.investment_total,
        'custom_message': custom_message,
    }

    return _send_email(
        user=None,
        notification_type='mvp_proposal_sent',
        recipient_email=inquiry.email,
        subject=f'Tu propuesta de Prototipo de Equinox Finance: {proposal.title}',
        template_name='notifications/emails/mvp_proposal.html',
        context=context,
        attachments=[(pdf_filename, pdf_bytes, 'application/pdf')],
    )


def send_admin_new_payment_email(user, payment):
    """
    Send admin notification when a new user pays the course.
    """
    context = {
        'user': user,
        'payment': payment,
        'user_email': user.email,
        'user_name': user.get_full_name() or user.username,
        'payment_amount': f"${payment.amount} {payment.currency}",
        'payment_date': timezone.now(),
        'admin_url': f"{settings.SITE_URL}/admin/payments/payment/{payment.id}/change/",
    }

    return _send_email(
        user=None,
        notification_type='admin_alert',
        recipient_email=settings.ADMIN_EMAIL,
        subject=f'Nuevo pago recibido - {user.get_full_name() or user.email}',
        template_name='notifications/emails/admin_new_payment.html',
        context=context,
    )
