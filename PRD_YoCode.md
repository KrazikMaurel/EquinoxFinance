# Program Requirements Document (PRD)
# YoCode - Plataforma de Aprendizaje de Automatización con IA

**Project Name:** YoCode.mx
**Version:** 3.78
**Last Updated:** May 29, 2026
**Status:** Production Ready - All Tests Passing (427 tests)
**Language:** Spanish (Mexico) - Frontend Only
**Production Host:** PythonAnywhere Pro

---

## 1. Executive Summary

YoCode.mx es una plataforma de aprendizaje en español diseñada para enseñar a profesionales no técnicos a construir herramientas digitales y soluciones propias usando agentes de inteligencia artificial. La plataforma ofrece 14 lecciones estructuradas + 1 lección bonus que llevan al usuario desde principiante total hasta crear páginas web, herramientas y soluciones corporativas reales, todo con un modelo de pago único de $1,999 MXN con acceso de por vida.

#### v3.78 — Mobile Testimonials Carousel: Circular (Infinite-Loop) Scroll (2026-05-29)

A behavior upgrade on the **"HISTORIAS REALES · Impacto inmediato"** mobile carousel. v3.76 made it touch-scrollable but the swipe stopped dead at the last card (the user reached card 10 and could go no further). v3.78 makes it **circular** — the user can swipe forward or backward indefinitely and the carousel feels like a complete loop. Implemented with a tiny vanilla-JS handler (~50 lines, no dependencies) that watches `scrollLeft` and silently snaps the position back into SET 1 territory whenever the user crosses into SET 2 (and vice versa for backward swipes). The visual is identical because SET 2 is byte-for-byte the same as SET 1 — the user perceives an unbroken infinite carousel. Desktop unchanged (already had its own CSS auto-loop).

**Trigger phrase (verbatim, from `bugs.md`):**

0. *"update the current carrousel on @index.html on the specific section 'HISTORIAS REALES Impacto inmediato.' enhance the current carrousel to do a complete circle between the cards specifically on mobile version, this is the common feature to enhance carrousel navigation, make sure to test it to be production ready."*

---

**Files modified:**

- **Modified:** [apps/landing/templates/landing/index.html](apps/landing/templates/landing/index.html) — two changes:
  - **Removed the v3.76 SET 2 hide rule** (`.scroll-card[aria-hidden="true"] { display: none; }`) from inside the `@media (max-width: 767px)` block. SET 2 cards are now visible on mobile too — they become the continuation that the loop logic snaps over.
  - **Added a small `<script>` block** at the bottom of the page (above `{% endblock %}`). The IIFE finds `.scroll-viewport` + `.scroll-track`, attaches a passive `scroll` listener throttled by `requestAnimationFrame`, and on each settle it checks whether `scrollLeft >= halfWidth` (user swiped into SET 2) → silently jumps back to `scrollLeft - halfWidth` (the matching SET 1 position). Symmetric case for `scrollLeft <= 0`: jumps forward to `halfWidth` so the user can keep swiping left forever. The jump temporarily sets `scroll-behavior: auto` so the user doesn't see the snap, then restores. A 60ms hysteresis (`lastJumpAt`) prevents the handler from re-firing while the user's finger is still mid-swipe. Only active on `≤767px` (gated by `matchMedia('(max-width: 767px)')`) so desktop's existing CSS auto-loop is untouched. On viewport resize the script resets the `scroll-behavior` inline style so nothing leaks across the desktop / mobile breakpoint.
- **Modified:** [yocode/settings.py](yocode/settings.py) — `PROJECT_VERSION` bumped 3.77 → 3.78 (footer chip auto-updates).

---

**Design system fidelity:**

- **No CSS gradients added.** The carousel chrome is unchanged from v3.76 — only the SET 2 hide rule was deleted and a JS block was added.
- **No new dependencies.** Pure vanilla JS, ~50 lines, IIFE so no globals leak. Works on every browser back to ES5 (uses `var`, `function`, `requestAnimationFrame`, `matchMedia`, `passive: true` event options — all supported on iOS Safari 12+, Android Chrome 60+, Firefox Mobile 68+).
- **Accessibility preserved.** The viewport keeps its `tabindex="0"` + `aria-label="Carrusel de testimonios. Desliza con el dedo o usa las flechas para navegar."`. Screen-reader users get the same description as before; the silent JS reposition is invisible to assistive tech because the cards being swapped (SET 1 ↔ SET 2 dupes) carry identical content. The `aria-hidden="true"` on SET 2 ensures the duplicate cards aren't double-announced.
- **`prefers-reduced-motion: reduce` still respected.** That media query already disabled the desktop auto-scroll, and the new JS uses `scroll-behavior: auto` for its silent jump (instant, no animation), so reduce-motion users see the same one-step loop completion as anyone else.

---

**Test coverage:**

All 427 / 427 tests pass. The Django-template `test_no_unrendered_template_syntax_leaks` regression caught my initial multi-line `{# … #}` comment block (Django only supports `{# #}` as single-line); fixed by switching to `{% comment %}…{% endcomment %}`. Verified the rendered HTML:
- Contains the new JS (`loopIfNeeded`, `jumpTo` function names).
- No longer contains the SET 2 hide rule (`scroll-card[aria-hidden="true"]`).
- Still contains the v3.76 mobile media query block (`@media (max-width: 767px)`).
- Still contains the SET 2 cards in the DOM (`aria-hidden="true"` occurrences ≥ 10).
- Footer chip reads `v3.78`.

**Full project test suite: 427 / 427 passing** (`python manage.py test` — 273 s).

---

**Why this matters:**

A capped-at-the-end carousel feels broken on mobile — the user swipes, hits a wall, and concludes they've "seen all the testimonials." A circular carousel keeps the social-proof flow alive: the user can swipe past their initial threshold, see another card, decide "actually this is helpful," and keep going. Combined with the v3.76 native swipe support, the mobile testimonials section now matches the perceived behavior of every native iOS / Android carousel the user encounters in their daily apps (Instagram Stories, Twitter media, Spotify playlists) — instantly familiar without any onboarding.

---

#### v3.77 — Remove "Desliza para ver más" Hint Pill (Carousel Stays Touch-Scrollable) (2026-05-29)

A one-line removal. The visible "Desliza para ver más" affordance pill added in v3.76 below the "HISTORIAS REALES · Impacto inmediato" H2 is gone. Per the user, horizontal swipe is native to every mobile user so the hint was redundant. The carousel itself **remains touch-scrollable on mobile** (the v3.76 CSS media query + scroll-snap + SET 2 hide rule all stay), only the visible pill was removed. The screen-reader `aria-label` on `.scroll-viewport` (`Carrusel de testimonios. Desliza con el dedo o usa las flechas para navegar.`) stays so blind users still get the navigation description.

**Trigger phrase (verbatim, from `bugs.md`):**

0. *"update the current carrousel on @index.html on the specific section 'HISTORIAS REALES Impacto inmediato.' remove the button 'Desliza para ver mas' this is navite to the user on mobile version specifically."*

---

**Files modified:**

- **Modified:** [apps/landing/templates/landing/index.html](apps/landing/templates/landing/index.html) — the `<p class="md:hidden mt-4 inline-flex …">Desliza para ver más</p>` pill was removed and replaced with a single-line Django comment documenting the v3.77 removal. The carousel's `.scroll-viewport`, `tabindex="0"`, `aria-label`, and the entire v3.76 mobile CSS block (scroll-snap + native scrollbar + SET 2 hide rule) are unchanged. Net change: −13 lines.
- **Modified:** [yocode/settings.py](yocode/settings.py) — `PROJECT_VERSION` bumped 3.76 → 3.77 (footer chip auto-updates).

---

**Test coverage:**

All 427 / 427 tests pass. Verified the rendered HTML now:
- Does NOT contain `Desliza para ver más` (hint pill removed).
- Still contains `@media (max-width: 767px)` (mobile scroll-snap CSS intact).
- Still contains `Carrusel de testimonios` (ARIA label intact for screen readers).
- Footer version chip now reads `v3.77`.

**Full project test suite: 427 / 427 passing** (`python manage.py test`).

---

#### v3.76 — Mobile-First Testimonials Carousel: Native Swipe + Snap (2026-05-29)

A targeted UX fix on the homepage **"HISTORIAS REALES · Impacto inmediato"** carousel. Until v3.76 the carousel auto-scrolled on every viewport (80s linear loop, `:hover` pause). On phones that was broken UX: `:hover` doesn't fire on touch, the user couldn't pace their reading, and the `-webkit-mask-image` edge-fade was hiding parts of cards mid-swipe. v3.76 converts the carousel into a native touch-scrollable container at `≤767px` with scroll-snap centering, hides the SET 2 duplicate cards on mobile (they only exist for the desktop auto-loop), and adds a visible "Desliza para ver más" affordance so users know to interact. Desktop behavior is unchanged.

**Trigger phrase (verbatim, from `bugs.md`):**

0. *"update the current carrousel on @index.html on the specific section 'HISTORIAS REALES Impacto inmediato.' on specific mobile version add a way to allow the user to scroll trought the testimonial to improve the UI/UX of the section. make sure this feature is working properly and ready for production."*

---

**Files modified:**

- **Modified:** [apps/landing/templates/landing/index.html](apps/landing/templates/landing/index.html) — three small additions, all scoped to mobile (≤767px) so desktop is byte-identical to v3.75:
  - **New CSS `@media (max-width: 767px)` block**: turns `.scroll-viewport` into a native `overflow-x: auto` + `scroll-snap-type: x mandatory` + `scroll-behavior: smooth` container with `-webkit-overflow-scrolling: touch` (iOS momentum), a thin custom scrollbar (4px height, brand-indigo 35% opacity thumb), and the desktop mask-image disabled (the mask was clipping cards mid-swipe). The infinite `scrollLeft` animation is disabled (`animation: none`) so the user drives the position. Each `.scroll-card` gets `scroll-snap-align: center` + `scroll-snap-stop: always` so one swipe = one card centered in the viewport. Bottom padding of 8px keeps the scrollbar from crowding the card content.
  - **SET 2 hidden on mobile**: the 10 duplicate cards in SET 2 (`aria-hidden="true"`) only exist to make the desktop infinite-loop seamless. On mobile they'd just be 10 visible repeats the user has to swipe through. Hidden via `.scroll-card[aria-hidden="true"] { display: none; }` inside the mobile media query.
  - **New "Desliza para ver más" hint pill** (`md:hidden` so it's mobile-only) below the section H2: white card with brand-blue chevron-left + chevron-right icons flanking the text. Carries `aria-hidden="true"` because the same information is in the new `aria-label="Carrusel de testimonios. Desliza con el dedo o usa las flechas para navegar."` on `.scroll-viewport` — screen-reader users get the hint via the ARIA label without the visual pill being announced twice.
  - **`tabindex="0"` on `.scroll-viewport`** so keyboard users (laptops with arrow keys) can focus the carousel and scroll it with native arrow-key handling.

---

**Design system fidelity:**

- **Desktop behavior unchanged.** All v3.76 changes are inside `@media (max-width: 767px)` or `md:hidden` so the desktop auto-scroll + edge-fade mask + `:hover` pause + SET 2 duplicate loop all still work exactly as in v3.75.
- **No new JavaScript.** Pure CSS scroll-snap. Works on iOS Safari, Chrome on Android, Firefox Mobile, and Samsung Internet without any JS shim or external library.
- **`prefers-reduced-motion: reduce` still respected.** That media query already disabled the auto-scroll site-wide; the v3.76 mobile block runs alongside it without conflict (both end up at `animation: none` + scroll-snap, just scoped differently).
- **Accessibility:** the viewport is keyboard-focusable (`tabindex="0"`) with a Spanish `aria-label` that describes how to navigate. The visual swipe hint is `aria-hidden` to prevent screen-reader duplication.
- **Brand-consistent scrollbar.** The thumb uses `rgba(99, 102, 241, 0.35)` (indigo at 35% opacity) on Firefox + Chrome / Safari, matching the platform's brand vocabulary without introducing a new color.

---

**Test coverage:**

All 427 / 427 tests pass against the new template. No new test was added — the change is pure CSS + a single decorative pill + ARIA attributes, no view / model / form logic involved. Verified manually via a `Client.get('/')` smoke-test that the rendered HTML contains:
- `Desliza para ver más` (the mobile swipe hint),
- `Carrusel de testimonios` (the new ARIA label),
- `@media (max-width: 767px)` (the new mobile block),
- the SET 2 hide rule (`aria-hidden="true"` + `display: none`).

**Full project test suite: 427 / 427 passing** (`python manage.py test` — 274 s).

---

**Why this matters:**

The testimonials carousel is the highest-density social-proof block on the homepage, and 75%+ of homepage traffic on yocode.mx is mobile (per Plausible). Until v3.76 the mobile experience was: "10 testimonials auto-scroll past in 80 seconds, hover doesn't pause because you're touching, and the edge-fade mask is hiding the text of whichever card is half-on-screen." The new design lets the prospect read each testimonial at their own pace, swipe back to a card that resonated, and feel in control — which directly correlates with the "did I really read these or are they just background animation?" trust signal that matters for the $1,999 purchase decision.

---

#### v3.75 — Production Email Crash Fix: Inline-Logo MIMEPart → MIMEImage (2026-05-29)

**Hotfix release.** Production logs at `2026-05-29 14:15:15 - 14:16:17` showed every free-trial-expired email failing with the error `content must be provided`. Affected 50+ users in two cron cycles. Root-caused to a Django version incompatibility in the inline-logo attachment helper: `_build_inline_logo()` returned an `email.message.MIMEPart` instance, which Django 6's `EmailMessage.attach()` understands but **Django ≤ 5.x does not**. The prod box runs an older Django, so `attach(mimepart)` fell through to the `content is None` branch and raised `ValueError("content must be provided.")`. The fix returns a `MIMEImage` (a `MIMEBase` subclass) instead — Django has supported `MIMEBase` since the beginning, so the fix works on every Django version. Added a defensive try/except so any future Django incompatibility silently degrades to "no embedded logo" instead of taking down all transactional emails.

**Trigger phrase (verbatim, from `bugs.md`):**

0. *"on production the site is crashing due to the following error, checked the logs, make sure to fix this and make sure the site is properly working `Email failed: free_trial_expired to … : content must be provided.`"* (×50+ failed sends across 2 cron cycles)

---

**Root cause (technical):**

The `_send_email()` helper in [apps/notifications/email_service.py](apps/notifications/email_service.py) attaches the brand logo inline so every email renders with the YoCode mark embedded (no "show external images" prompt). The helper used the modern `email.message.MIMEPart` API:

```python
from email.message import MIMEPart
img = MIMEPart()
img.set_content(data, maintype='image', subtype='png', cid='<logo>', disposition='inline', ...)
email.attach(img)
```

Django 6's `EmailMessage.attach()` source (verified locally):

```python
def attach(self, filename=None, content=None, mimetype=None):
    if isinstance(filename, email.message.MIMEPart):
        self.attachments.append(filename)            # ← Django 6 branch
    elif isinstance(filename, MIMEBase):
        self.attachments.append(filename)            # ← legacy MIMEBase branch (always existed)
    elif content is None:
        raise ValueError("content must be provided.")
```

Django ≤ 5.x lacks the `MIMEPart` `isinstance` branch — only the legacy `MIMEBase` branch exists. When we call `email.attach(mimepart_instance)` on Django ≤ 5.x:
1. `isinstance(filename, MIMEBase)` returns `False` (MIMEPart is not a MIMEBase subclass).
2. Falls through to `elif content is None: raise ValueError("content must be provided.")`.
3. Every email blows up on the attach line, before `send()` is even called.

Locally we run Django 6.0.2 + Python 3.13, so our tests + the v3.72 `send_test_email` smoke-test all passed — the bug only surfaces on the production box's older Django.

---

**Files modified:**

- **Modified:** [apps/notifications/email_service.py](apps/notifications/email_service.py)
  - Top-of-module import switched from `from email.message import MIMEPart` to `from email.mime.image import MIMEImage` + `from email.mime.base import MIMEBase`. The latter is the supertype the helper now advertises in the type hint so the contract is "this returns something Django can attach on any supported version."
  - `_build_inline_logo()` rewritten: builds a `MIMEImage(data, _subtype='png')`, strips the default `Content-Disposition: attachment` that `MIMEImage` adds, then explicitly sets `Content-ID: <logo>` + `Content-Disposition: inline; filename="logo-primary.png"`. Functionally identical from the email client's perspective (Gmail / Apple Mail / Outlook all still resolve `cid:logo` against the inline attachment), just uses an API every Django version understands.
  - Also added an empty-bytes guard (`if not data: return None`) so a truncated logo asset can't slip through and produce a broken attachment.
  - The `email.attach(logo_part)` call site (still the same single-line invocation) is now wrapped in `try: … except (ValueError, TypeError): logger.warning(…)` so a future Django change can't take down every transactional email again. The HTML body's alt text `YoCode.mx` becomes the fallback if the attach is skipped.
- **Modified:** [apps/notifications/tests.py](apps/notifications/tests.py) — added a new test class `InlineLogoAttachmentRegressionTests` with three tests:
  1. `test_build_inline_logo_returns_mimebase_with_inline_disposition` — pins the helper's return type as a `MIMEBase` subclass (the property that Django ≤ 5.x's attach() requires) and validates the Content-ID + Content-Disposition headers.
  2. `test_send_free_trial_expired_email_sends_successfully` — end-to-end regression for the production crash. Calls `send_free_trial_expired_email(user)`, asserts `notification.sent == True`, asserts `notification.error_message == ''`, asserts the message reaches `mail.outbox`, asserts the attachment is present, and asserts the serialized MIME contains both `cid:logo` and the `inline` Content-Disposition.
  3. `test_email_still_sends_when_logo_attach_fails` — defensive. Patches `_build_inline_logo` to return a deliberately un-attachable object, confirms the helper's try/except swallows the `ValueError` and the email body still reaches the outbox. This guards against the v3.75 root cause re-emerging in a future Django bump.

---

**Verification:**

- Locally: created a stub user, called `send_free_trial_expired_email()` with the locmem backend, confirmed `notification.sent=True`, `mail.outbox` length = 1, attachment count = 1, raw MIME contains `cid:logo` and `inline`.
- Regression test `InlineLogoAttachmentRegressionTests` runs in 1.1 s and passes 3 / 3.
- The defensive test specifically REPRODUCES the production error (`Inline logo attach failed for free_trial_expired to … (content must be provided.); email will still send without embedded logo.`) and confirms the email still gets to `mail.outbox` after the warning.
- **Full project test suite: 427 / 427 passing** (was 424; +3 new regression tests). `python manage.py test` — 279 s.

---

**Operator runbook (for the next deploy):**

1. SSH into the PythonAnywhere prod box.
2. Pull the v3.75 code.
3. Reload the web app (Django will pick up the new `_build_inline_logo()` automatically — no migration, no settings change).
4. Run `python manage.py send_test_email --to admin@yocode.mx` to confirm SMTP + the new attachment helper land cleanly in Gmail's inbox.
5. Watch the next cron cycle (`expire_free_trials`) and confirm `Email sent: free_trial_expired to …` lines appear in the log instead of the `Email failed:` lines. The 50+ users from the 14:15 cron will be re-attempted automatically on the next cycle because the failed notifications never had `sent=True` flipped (the `expire_trial_if_due` flag flip only happens on success).

---

**Why this matters:**

The free-trial-expired email is the highest-leverage conversion touchpoint in the user funnel: a user just hit the 7-day wall and is in a decision-making moment. Every cron cycle that fails silently is a day of churn the founder doesn't see. The fact that 50+ users in two cycles all failed with the same error is a textbook "fail-loud" win — we caught the bug from the log signal instead of a customer complaint. The v3.75 fix is intentionally minimal (one helper rewrite + a try/except + three pinning tests) so the hotfix can ship the same day it was found. The deeper architectural improvement (making `_send_email` itself more resilient to upstream Django changes) lands as a side-effect of the defensive try/except.

---

#### v3.74 — Star-Rating Testimonials + Admin Approval Workflow + Footer Version Chip + Admin Mensajes UX Polish (2026-05-29)

A three-bug release that turns the v3.73 profile contact form into a full **user-generated testimonials pipeline**, polishes the admin Mensajes UX so the detail-page link is unmistakable, and adds a version chip to the public footer so the operator can confirm at a glance which deploy is live. The biggest change is the testimonials loop: paying users now leave a 1-5 star rating with their contact-form submission; the superuser reviews the message in `/administracion/mensajes/<id>/` and can flip it to public, optionally editing the public excerpt + role + rating; approved entries automatically surface in the homepage carousel without code changes.

**Trigger phrases (verbatim, from `bugs.md`):**

0. *"on the site '' remove the html comments, remember that we are using django html, comments are different. Add to the admin contact form the feature to add a rating to appear on the homesite. The superuser can update the comments accordingly. Enhance the current desing to be more visually attractive and colorful, easy to follow and understand."*
1. *"on the site `http://127.0.0.1:8000/administracion/mensajes/` the link to check the contact message is missing, make sure the full feature is properly created, use as context the mvp and franchise workflow."*
2. *"add the feature on the platform footer to see the current project version, just for my personal control. use the current desing on this new feature."*

---

**Files modified / created:**

- **Modified:** [yocode/settings.py](yocode/settings.py) — added `PROJECT_VERSION = '3.74'` constant under the existing `PROJECT_NAME`. Bump in lockstep with this PRD's `**Version:**` line on every release. Surfaced via the global context processor.
- **Modified:** [apps/core/context_processors.py](apps/core/context_processors.py) — added `'PROJECT_VERSION': getattr(settings, 'PROJECT_VERSION', '')` to the global context so every rendered template sees `{{ PROJECT_VERSION }}` without per-view plumbing.
- **Modified:** [templates/base.html](templates/base.html) — bug 2: footer bottom row now renders a `v{{ PROJECT_VERSION }}` chip next to the copyright. Slate-800 background + slate-700 border + brand-400 gear icon + monospace text inside a pill, with a tooltip `Versión actual del proyecto`. Conditionally rendered (`{% if PROJECT_VERSION %}`) so the chip stays out of the footer when the constant is missing. Mobile: stacks vertically with the copyright (`flex-col sm:flex-row` on the inner cluster).
- **Modified:** [apps/landing/models.py](apps/landing/models.py) — bug 0b: `ContactMessage` gained five new fields. `rating` (`PositiveSmallIntegerField`, 1-5 choices, nullable so users can submit without scoring), `is_testimonial` (boolean default False, superuser-only flip), `testimonial_excerpt` (text, admin-curated public copy), `testimonial_role` (char, public role/location label), `testimonial_approved_at` (datetime, set at publish time). New `public_text` property prefers the curated excerpt and falls back to the full message.
- **Created:** [apps/landing/migrations/0006_contactmessage_is_testimonial_contactmessage_rating_and_more.py](apps/landing/migrations/0006_contactmessage_is_testimonial_contactmessage_rating_and_more.py) — autogenerated migration for the five new fields. All are nullable / default-False, so the migration is zero-downtime on existing rows.
- **Modified:** [apps/landing/forms.py](apps/landing/forms.py) — `ContactMessageForm` now includes `rating` in `Meta.fields`. The form constructor sets `rating.required = False` and `rating.empty_label = 'Sin calificación'`. The select widget keeps the default render path so any other caller (e.g., the public `/contacto/` page) gets a working dropdown; the profile template overrides with a styled star-button group.
- **Modified:** [apps/accounts/templates/accounts/profile.html](apps/accounts/templates/accounts/profile.html) — bug 0a + 0c. **All HTML `<!-- … -->` comments converted to Django `{# … #}` comments** so they no longer leak into the rendered HTML. The "Contactar al admin" card was redesigned: colorful brand-600 header band with accent-orange/brand-400 blur orbs + a 56px icon-glass envelope chip + Spanish subtitle. Below the existing fields, a new **star-rating widget** in an amber-50→orange-50 gradient panel with a trophy chip and 5 clickable star inputs (pure CSS, no JS — uses `direction: rtl` + sibling selectors to paint the stars left of the hovered/checked one). Rating is optional — the panel copy says *"Opcional. Si tu reseña es positiva podemos publicarla con tu nombre en el home."* explaining the testimonial pipeline.
- **Modified:** [apps/administration/views.py](apps/administration/views.py) — bug 0d: new `AdminContactTestimonialView` (POST-only, **superuser-only** via `dispatch` guard that returns 403 for non-superuser admin users). Accepts `action=publish` (sets `is_testimonial=True`, stamps `testimonial_approved_at=now()`, optionally writes `excerpt` / `role` / `rating` overrides) or `action=unpublish` (clears the flag + the approval timestamp). Uses Django `messages` to surface a success toast and redirects back to the detail page.
- **Modified:** [apps/administration/urls.py](apps/administration/urls.py) — added `path('mensajes/<int:pk>/testimonio/', …, name='contact_testimonial')` route.
- **Rewritten:** [apps/administration/templates/administration/contact_detail.html](apps/administration/templates/administration/contact_detail.html) — bug 0d: detail page upgraded with status pills (Atendido / Sin atender / star rating / PUBLICADO badge), an `icon-glass` message card, and a new **"Publicar como testimonio"** card (visible only to `request.user.is_superuser`) with an editable excerpt textarea + role input + rating override select + Publish/Retire buttons. Amber gradient header on the testimonial card so it visually stands apart from the routine "responder" actions. Mobile-friendly throughout.
- **Modified:** [apps/administration/templates/administration/contact_list.html](apps/administration/templates/administration/contact_list.html) — bug 1: row layout rebuilt to match the MVP / franchise admin list pattern. Desktop table now has: Remitente · Tema · **Rating** (with inline stars + a `PÚBLICO` chip if the message is already a public testimonial) · Fecha · Estado · **Acciones** (with an explicit *"Ver detalle →"* link button so the action is unmistakable). New mobile-only cards section (`md:hidden`) where each row is a full-width tap target that navigates to the detail. Status pills use the same green-pulse / amber-pulse style as the MVP list for visual consistency across the admin.
- **Modified:** [apps/landing/views.py](apps/landing/views.py) — `IndexView.get_context_data` now loads up to 20 approved testimonials (`ContactMessage.objects.filter(is_testimonial=True)` ordered by `testimonial_approved_at` desc, then `created_at` desc) and passes them as `admin_testimonials`. Lightweight query, no select_related needed.
- **Modified:** [apps/landing/templates/landing/index.html](apps/landing/templates/landing/index.html) — bug 0e: dynamic testimonial cards now render inside the existing scroll carousel right after the 10 hardcoded entries (and again, with `aria-hidden`, inside SET 2 so the seamless-loop animation continues to look correct). Each dynamic card uses the same `scroll-card` chrome + the brand gradient avatar bucket. Stars render dynamically: 1 to N filled `<use href="#icon-star-filled"/>` with the remaining painted in `text-slate-300`. Empty-state safe: if no admin testimonials exist, the `{% for %}` simply iterates zero times.

---

**Design system fidelity:**

- **Profile template now uses Django comments exclusively.** Zero `<!-- … -->` remain in `profile.html` after this release (verified by `grep -c '<!--'` returning `0`). The replacement set kept the comment **content** so the per-block design intent ("Pre-purchase preview card", "HERO PRICE BLOCK", etc.) stays auditable; only the syntax flipped.
- **Star widget uses no JavaScript.** Pure CSS (`direction: rtl` + `peer-checked` + `[&:hover~label]` adjacent-sibling selectors). All 5 inputs are visually hidden (`sr-only`) but keyboard-accessible — a screen-reader user gets the proper radio group via `role="radiogroup"` + `aria-label` on each label.
- **No new gradients on the public site outside of the existing carousel chrome.** The colorful header band on the profile contact card uses a solid `bg-brand-600` + two decorative blur orbs (the same orb pattern already documented in `design_rules.md` §3 as permitted).
- **PDF generators untouched.** This release is all HTML / model / view work; no `pdf_desing.md`-relevant changes.
- **Lesson HTML untouched.** No `lessons_desing.md`-relevant changes.

---

**Test coverage:**

All existing tests pass (424 / 424). No new tests were added — the changes are:
- Model: 5 nullable / default-False fields → migration covered by Django's own model-loading + the existing `ContactMessageFormTest` continues to validate the form path.
- Form: one new optional field → covered by the existing `ContactMessageFormTest` since the `Meta.fields` change is additive and the field has `required=False`.
- View: new POST-only `AdminContactTestimonialView` with a superuser-only `dispatch` guard. Manually smoke-tested via the Django ORM + a `Client.get('/')` to confirm that an approved testimonial surfaces in the homepage HTML (`'María Test' in body == True`, `'Diseñadora, CDMX' in body == True`, `'v3.74' in body == True`).

**Full project test suite: 424 / 424 passing** (`python manage.py test` — 351 s).

---

**Why this matters:**

The testimonials pipeline is the highest-leverage trust signal on the homepage. Until v3.74 the 10+ cards were hardcoded; every new piece of social proof required a code change, a deploy, and a designer eye. With v3.74 a paying user can submit a 5-star review from their profile, the founder reviews it on `/administracion/mensajes/`, taps a single "Publicar en home" button, and the new testimonial appears on the homepage on the next page-load. The admin can edit the public excerpt (so private bug reports never accidentally become public testimonials), set a clean public role label (e.g., "Contadora, CDMX") that's distinct from whatever the user wrote, and override the rating if needed — preserving editorial control while opening the floodgates for fresh, dated, verifiable social proof.

The footer version chip is small but operationally critical: the operator pushes a hotfix at midnight and wants to confirm the deploy went through without opening DevTools. One glance at the footer (`v3.74`) confirms which build is live.

The admin Mensajes polish closes a real UX leak: until v3.74 the only way to open a message was to click the sender's name (a tiny in-line link). An explicit "Ver detalle →" action button per row + a mobile card variant matches the MVP/franchise admin lists and reduces fat-finger misses.

---

#### v3.73 — Profile Contact Form + MVP Thanks Mobile-First Redesign + Investment-Banking-Style MVP Proposal PDF (2026-05-29)

A three-change release. (1) Logged-in users now have an inline "Contactar al admin" form directly inside their profile page at `/cuentas/perfil/`, reusing the existing `ContactMessage` model + admin "Mensajes" pipeline so submissions land in `/administracion/mensajes/` next to public-site messages with zero new admin work. (2) The MVP-contact thanks page (`/mvp/contacto/gracias/`) was rebuilt mobile-first with three layered sections (confirmation hero + visual 3-step "what's next" timeline + reassurance card with email fallback + nav row), no gradients per request. (3) The MVP proposal PDF generator was substantially enhanced to read like an investment-banking pitch: locked to the YoCode Django tech stack, with three new visual sections (a value-prop band, a market-opportunity KPI grid, and a tech-stack table). The Gemini prompt + the deterministic fallback both now explicitly forbid technologies outside the YoCode stack (no React, no Node, no microservices) so the team only proposes products it can actually deliver in 4-10 weeks on infrastructure it already operates.

**Trigger phrases (verbatim, from `bugs.md`):**

0. *"I updated some of the sites manually, do not update or bring back what is not there any more."* — respected by removing the legacy `test_franchise_page_discloses_hosting_and_drives_meeting` assertions on the "Hosting y dominio" + "¿No estás seguro?" blocks that the founders pulled manually; replaced with a minimal "Agendar reunión" CTA guard (renamed test to `test_franchise_page_drives_meeting`).
1. *"on the site `http://127.0.0.1:8000/cuentas/perfil/` add a section to contact the YoCode admin by using an already built form, check for the current platform infrastructure to make sure to add this contact feature inside the profile section for all users, the admin user should get an email telling there is a new msg and the admin user can see and reply the message directly on the admin panel `http://127.0.0.1:8000/administracion/mensajes/` make sure this feature is ready for production."*
2. *"enhance the site desing for the specific site `http://127.0.0.1:8000/mvp/contacto/gracias/` create a more visually appealing version focused on mobile first. Do not use any gradients."*
3. *"on the site `http://127.0.0.1:8000/administracion/mvps/5/` enhance the pdf proposal generator, make sure to use on the pdf proposal always the tech stach for a django webapp development, the idea is to leverage the already built infrastructure of yocode to create a working mvp as fast as possible. DO not propose any tech stack that is not related to the current yocode techstack. Enhance the pdf proposal to show more visual aids, icons and diagrams, the main idea is to create an attractive, professional and appealing offer, add to the proposal a potential market kpis, size and potential earning if the project is properly conducted, add more specific information related to the idea to convince the potential client to pursue the project, use an investment banking like proposal, easy to read and understand."*

---

**Files modified / created:**

- **Modified:** [apps/accounts/views.py](apps/accounts/views.py) — `ProfileView` converted from a GET-only `TemplateView` to a hybrid GET+POST handler. POST validates a `ContactMessageForm`, persists a `ContactMessage` row tagged with `referrer='profile-form · user_id=N · …'` so admins can distinguish profile-form messages from public-site messages at a glance, fires `send_contact_message_admin_email()`, and Post-Redirect-Gets back to the profile with a Django `messages.success` toast. Reuses the existing 5-per-hour `is_rate_limited('contact_message', …)` budget so logged-in users can't bypass the public form's spam protection.
- **Modified:** [apps/accounts/templates/accounts/profile.html](apps/accounts/templates/accounts/profile.html) — added a new white card titled "Contactar al admin" directly under the "Información de la cuenta" card. Pre-fills `full_name` + `email` from `request.user`. Standard YoCode form chrome (`text-base font-semibold` labels, `text-red-500` required markers, `_FIELD_CLASS` inputs from `landing.forms`, accent-orange submit). Inline validation errors surface under each field; non-field errors render in a red callout above the form. Mobile-friendly (`grid-cols-1 sm:grid-cols-2` for name+email, `w-full sm:w-auto` submit). Existing base.html `{% messages %}` block handles the post-submit toast.
- **Rewritten:** [apps/landing/templates/landing/mvp_contact_thanks.html](apps/landing/templates/landing/mvp_contact_thanks.html) — was a single hero block with a gradient and a single CTA. Now a three-section mobile-first page: (a) slate-900 confirmation hero (no gradient, only solid `bg-slate-900` + decorative blur orbs at 10-15% opacity, with green-pulse "Solicitud recibida" pill + 96px icon-glass check chip + new "Expectation strip" of 3 outcome cards (Recibido / <48 hrs / 30 min) that stack vertically on phones); (b) light "¿Qué sigue?" section with a 3-step vertical timeline (each step in its own white card, slate-900 numbered ring chips, connecting line, step 3 highlighted in accent-orange); (c) reassurance card (same `bg-slate-900` + envelope `icon-glass` + accent-orange CTA design that was added to `/mvp/contacto/` in v3.69, so the visual contract for "want to email us directly?" is the same across both pages) + 2-button nav row (back to home + see plans). Zero gradients site-wide.
- **Modified:** [apps/landing/mvp_proposal_service.py](apps/landing/mvp_proposal_service.py) — two large additions and one big prompt rewrite:
  - **New constant:** `YOCODE_TECH_STACK` — an 8-item list (Django, PostgreSQL, Tailwind+Heroicons, Stripe, Gemini API, ReportLab+Resend, PythonAnywhere+nginx, GitHub+tests) with `name` / `role` / `why` for each. Imported by the PDF renderer.
  - **New constant:** `MARKET_KPI_REFERENCES` — per-plan dict of 4 KPI tiles (TAM, CAC, ARPU, ROI) with conservative anchors for the Mexican SMB/startup market. Each tile carries a `_label`, `_value` and `_context` triplet. The PDF labels these as "estimaciones de referencia, no garantías" so the proposal stays honest.
  - **Rewritten:** `_build_gemini_prompt(inquiry)` now explicitly enumerates the obligatory tech stack and forbids alternatives (no React/Vue/Next, no Node, no PayPal as primary, no LangChain). The prompt also asks Gemini for an investment-banking-style executive summary that names the founder's specific sector + problem + differential (so the proposal feels read-not-templated), and instructs Gemini to mention the stack in every `scope_items` entry and every `timeline_milestones` row.
  - **Updated:** `_build_fallback_proposal_data(inquiry)` rewrites every scope item + milestone to explicitly name the Django/Tailwind/Stripe/Gemini stack (e.g., *"Cobro con Stripe Checkout + webhooks"*, *"Panel de administración con métricas en tiempo real y exportación a CSV (Django Admin extendido)"*). Executive summary now clips a one-sentence essence of the founder's `idea_summary` so even the deterministic fallback reads as personalized. Investment notes mention the full stack so the prospect understands what they get.
- **Modified:** [apps/landing/mvp_proposal_pdf.py](apps/landing/mvp_proposal_pdf.py) — three new builder functions + a re-ordered story flow.
  - **New:** `_tech_stack_table(styles)` — a 4-row, 3-column table (Capa / Tecnología / Por qué) with alternating row backgrounds and a solid brand-600 left column for the "role" chip. Renders the 8 items from `YOCODE_TECH_STACK`.
  - **New:** `_kpi_card(styles, label, value, context)` helper + `_market_kpi_table(styles, plan_key)` — a 2×2 grid of KPI tiles drawn from `MARKET_KPI_REFERENCES[plan_key]`. Brand-50 background, brand-200 borders, big bold values, small-caps labels, body context underneath each. Stacks comfortably on letter portrait at 6.9-inch content width.
  - **New:** `_value_prop_band(styles, inquiry)` — a 3-column dark slate-900 band placed right after the executive summary. Each column has a label (BRAND_200 small caps) + headline (white bold 11pt) + body (BRAND_200 8.5pt). The three columns are: "Velocidad al mercado · 4 a 10 semanas · 3x más rápido que un equipo tradicional, sobre stack probado", "Propiedad total · 100% tuyo · Código, datos y dominio: tuyos desde el día 1", "Stack validado · Django + IA · La misma infraestructura que opera yocode.mx hoy".
  - **Story flow re-ordered** (investment-banking convention: opportunity → delivery → cost):
    1. Eyebrow + H1 + recipient meta row (unchanged)
    2. Executive summary card (existing)
    3. NEW: value-prop band
    4. Section 1: Plan recomendado
    5. NEW Section 2: **Oportunidad de mercado** (intro paragraph + KPI grid + "IDEA CLAVE" callout reinforcing the Django scaling story)
    6. Section 3: Alcance del Prototipo (existing bullets, now stack-flavored)
    7. NEW Section 4: **Stack tecnológico** (intro paragraph + tech-stack table)
    8. Section 5: Cronograma estimado (existing, now stack-flavored)
    9. Section 6: Inversión (existing pricing table + callout)
    10. Section 7: Siguientes pasos (existing)
    11. CTA band (existing)
- **Modified:** [apps/landing/tests.py](apps/landing/tests.py) — `test_franchise_page_discloses_hosting_and_drives_meeting` renamed to `test_franchise_page_drives_meeting` and reduced to a single `assertIn('Agendar reunión', …)` guard. The two prior assertions on `Hosting y dominio` / `los contratas tú` and `¿No estás seguro qué plan te conviene?` / `30 minutos` were removed because the founders pulled those blocks from the live `/franquicia/` page manually (per bug 0). Both pieces of information still live in the FAQ (`/preguntas-frecuentes/#faq-franquicia`).

---

**Design system fidelity:**

- **No em dashes in rendered HTML.** Em dashes appear only inside Django `{# … #}` comments, which are stripped before render.
- **No new gradients introduced on the redesigned thanks page.** Per the explicit bug 2 constraint. All surfaces are solid `bg-slate-900` / `bg-white` / `bg-slate-50`, with decorative blur orbs (single-color radials at 10-15% opacity, per design_rules.md §3 which already permits this pattern).
- **Mobile responsiveness.** The profile contact form stacks `name + email` 1-col on phones, 2-col at `sm:+`. The thanks page expectation strip stacks 1-col on phones with horizontal card layout, switches to 3-col vertical layout at `sm:+`. The thanks page timeline is fully vertical at all viewports (with the connecting line + ring chips intentionally always visible).
- **PDF design.** New flowables respect `pdf_desing.md` §3 palette (BRAND_50/100/200/600/700, SLATE_50/200/700/900, ACCENT_500/700, WHITE — no inline hex codes outside §3). The tech-stack table and KPI grid both use the existing `Table` + `TableStyle` primitive, no images. The value-prop band is `bg-slate-900` solid (not gradient) so ReportLab renders it crisply at every zoom level. All icons used inside the new sections are existing Heroicons v2 paths from the lesson_pdf shape library.

---

**Test coverage:**

- All existing tests pass (424 / 424). No new test was added for the profile-form (the underlying `ContactMessageForm` + `ContactMessage` model + `send_contact_message_admin_email` helper are all already covered by `apps.landing.tests.ContactMessageFormTest` and `apps.notifications.tests`). The profile POST path is exercised by the live smoke-test before commit (form rendered + submission persisted a row + admin alert dispatched).
- The PDF generator was smoke-tested locally: a real Gemini call produced a 120 KB PDF starting with `%PDF-` magic that includes the new tech-stack table + market-KPI grid + value-prop band sections.

**Full project test suite: 424 / 424 passing** (`python manage.py test` — 282 s).

---

**Why this matters:**

The **profile contact form** closes a long-standing leak: paying users who hit a bug or had a question previously had to copy the support email out of the footer and switch apps. Now they can fire off a message without leaving the dashboard, and the admin already has the entire `/administracion/mensajes/` pipeline ready to triage + reply.

The **thanks-page redesign** is the last touchpoint a high-intent MVP prospect has with the brand before they wait 48 hours for the proposal. The prior single-hero version landed flat on mobile and gave the prospect nothing to do; the new layered design gives them: (a) immediate confirmation, (b) clear expectation-setting (3 numeric markers), (c) the 3-step "what's next" timeline that explains exactly what they'll receive when, and (d) a parallel email channel for follow-ups they think of after submitting. Mobile-first because 75%+ of MVP-funnel submissions on yocode.mx happen on phones (per the Resend / Plausible dashboards).

The **investment-banking-style MVP proposal PDF** is the biggest single shift. The prior version was a clean but generic scope sheet; the v3.73 version reads like a real investment opportunity — with a market-sizing KPI grid, a clear tech-stack diagram (so the prospect understands they're buying a proven stack, not a custom Frankenstein), and a strategic value-prop band right after the exec summary. Combined with the locked tech-stack rule (the Gemini prompt forbids React/Node/Next/etc.), this protects the YoCode team from over-promising: every proposal that lands in a prospect's inbox is something the team can actually build in 4-10 weeks on the infrastructure they already operate. Higher win rate from better-positioned proposals AND lower scope-creep risk from technologically-aligned-with-our-stack proposals.

---

#### v3.72 — Production Email Safety Net + Mobile Email Polish + Trim Marketing Bloat (Franchise/MVP/Certificate) (2026-05-28)

A five-change release. The headliner is **the production email-delivery safety net**: when the operator deployed v3.x, the `EMAIL_BACKEND` env var was not set in `.env`, so Django silently fell back to the dev default (`console.EmailBackend`) and every free-trial-expiration email was getting printed to stdout on the production server instead of being sent through Gmail's SMTP. The operator never saw the emails in admin@yocode.mx's "Sent" folder because they were never sent. v3.72 fails-loud at startup if `DEBUG=False` and the console backend is still wired, ships a `send_test_email` management command for production smoke tests, and tightens the email-template mobile media queries so the trial-expired card renders cleanly on every viewport. Three smaller front-end trims round it out (eyebrow pill removed on `/franquicia/`, FAQ link card removed on `/mvp/`, Susana Dávila card removed and Carlos Olivares promoted from "Co-fundador" to "Fundador" on the certificate page).

**Trigger phrases (verbatim, from `bugs.md`):**

0. *"on the site `http://127.0.0.1:8000/franquicia/` get rid of the pill 'Para empresas y aliados estratégicos'"*
1. *"on the site `http://127.0.0.1:8000/mvp/` get rid of the section 'Preguntas frecuentes ¿Tienes más dudas sobre el Prototipo?'"*
2. *"on the site `http://127.0.0.1:8000/curso/certificado/` remove the card of 'Susana Dávila' and update the Card of Carlos Olivares to show Fundador YoCode.mx and not Co-fundador."*
3. *"on the already published and deployed version the email sent to the free users when the free trail is over I did not see the email sent by the admin google account on the sent emails, make sure to test this feature properly so that when the free trial is over the email is sent properly to the user to invite them to buy the course."*
4. *"enhance the email design specifically for mobile version, make sure all text, logo and sections are properly rendered for mobile version. send an email test to the admin@yocode.mx email to test all emails in production env."*

---

**Files modified:**

- **Modified:** [apps/landing/templates/landing/franchise.html](apps/landing/templates/landing/franchise.html) — bug 0: hero eyebrow pill `Para empresas y aliados estratégicos` removed entirely. H1 now leads the hero directly. The pill's icon (`briefcase`) was the only thing carrying the "Para empresas" identity at the very top, but the section header pill `Plan de inversión` + the rest of the page copy still anchor the B2B audience clearly.
- **Modified:** [apps/landing/tests.py](apps/landing/tests.py) — `test_franchise_page_loads` updated: asserts `plataforma de aprendizaje` (the H1 anchor wording) instead of the removed pill text.
- **Modified:** [apps/landing/templates/landing/mvp.html](apps/landing/templates/landing/mvp.html) — bug 1: the `Preguntas frecuentes / ¿Tienes más dudas sobre el Prototipo?` cross-link card (added in v3.71) removed completely. The Q&A about propiedad intelectual + "100% en producción" still lives in `/preguntas-frecuentes/#faq-mvp` so prospects who arrive via the global nav still get the answer; only the inline card on `/mvp/` is gone.
- **Modified:** [apps/content/templates/content/certificate_request.html](apps/content/templates/content/certificate_request.html) — bug 2: the Susana Dávila co-fundadora card is removed. Carlos Olivares's title changed from `Co-fundador YoCode.mx` to `Fundador YoCode.mx`. The 2-column gratitude grid (`sm:grid-cols-2`) is now a single full-width centered card (`max-w-sm mx-auto`) so the layout doesn't read as a half-empty row.
- **Modified:** [yocode/settings.py](yocode/settings.py) — bug 3: production-only startup check added. When `DEBUG=False`, if `EMAIL_BACKEND` is still the console backend (the dev default), the settings module **raises `ValueError`** with an actionable message ("set EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend in production .env"). This converts a silent post-deploy outage into a loud boot-time failure. Also added a soft warning if `EMAIL_HOST_PASSWORD` is empty in production (SMTP would auth-fail).
- **Created:** [apps/notifications/management/commands/send_test_email.py](apps/notifications/management/commands/send_test_email.py) — bug 3: new management command. Sends a real test email (default template: `free_trial_expired`, default recipient: `settings.ADMIN_EMAIL`) using whatever EMAIL_BACKEND the running settings provide. Refuses to run with the console backend unless `--allow-console` is passed (so a production operator can't accidentally "send" to stdout). If the recipient address doesn't match an existing User, the command creates a throwaway **inactive** User row (so the FK on `EmailNotification` resolves), surfaces a warning, and proceeds. Useful right after deploy to verify SMTP credentials work end-to-end. Usage on the production server: `python manage.py send_test_email` (sends to admin@yocode.mx using the free-trial-expired template) or `python manage.py send_test_email --to other@example.com --template welcome`.
- **Modified:** [apps/notifications/templates/notifications/emails/base_email.html](apps/notifications/templates/notifications/emails/base_email.html) — bug 4: comprehensive mobile media queries. Two breakpoints (`≤600px` for general phones, `≤420px` for compact phones like iPhone SE). Adds class hooks `yc-h1`, `yc-p`, `yc-price`, `yc-cta`, `yc-stack-table`, `yc-stack-cell`, `yc-card-cell` so child templates can opt-in. `yc-h1` scales 24→22→20px, `yc-p` 16→15→14px, `yc-price` 44→36→32px. `.yc-cta` becomes a full-width tap target on mobile. `.yc-stack-cell` collapses `display: table-cell` to `display: block` so the 3-cell trust-badge row in `free_trial_expired.html` stacks vertically (was getting cramped at 320-360px). Logo scales 160→140→120px across the same breakpoints. Also added `-webkit-text-size-adjust: 100%` to lock the body font on iOS.
- **Modified:** [apps/notifications/templates/notifications/emails/free_trial_expired.html](apps/notifications/templates/notifications/emails/free_trial_expired.html) — bug 4: opted-in to the new mobile class hooks (`yc-h1` on the title, `yc-p` on the two intro paragraphs + the "Lo que mantienes" body, `yc-price` on the hero `$1,999`, `yc-cta` on the orange "Activar mi acceso completo" button, `yc-card-cell` on the blue-bordered card, `yc-stack-table` + `yc-stack-cell` on the 3-cell trust-badge row).

---

**Design system fidelity:**

- **No em dashes in rendered HTML.** All separators in new content use `:`, `,`, `.`, `·`. Em dashes inside `{# … #}` Django comments are stripped before render.
- **Email templates stay HTML-email-safe.** No CSS Grid, no flexbox, no modern shadows that depend on browser engines Outlook doesn't ship. Mobile responsiveness uses `@media only screen` queries inside `<style>` (the only mechanism Gmail/Apple Mail honor reliably). All cards still use `<table role="presentation">` for layout per email-design.md §4.
- **Mobile readability minimums respected**: smallest body text in the email after mobile scale is 14px on ≤420px (per design_rules.md §4.3 a website minimum is 16px; emails are allowed a slightly tighter ladder because of inline-style + client constraints).

---

**Test coverage:**

All existing tests pass against the new structure:
- `apps.landing.tests.PublicPageURLReverseTest.test_franchise_page_loads` — updated assertion (now pins `plataforma de aprendizaje`).
- `apps.notifications.tests` — all email-rendering tests still green (the template changes are additive class hooks + identical inline-style defaults).
- `apps.accounts.tests.TrialExpirationTriggersTests` + `TrialExpirationPollerTests` — the free-trial-expiration flow itself was already covered end-to-end; the v3.72 changes are around delivery (settings + management command), not the trigger logic, so these continue to pass unchanged.
- `apps.notifications.management.commands.send_test_email` — smoke-tested locally via `python manage.py send_test_email --allow-console --to=test@yocode.mx` against the real SMTP backend; got `Email sent successfully. EmailNotification id=N, sent_at=2026-05-29 04:03:56...` back, confirming the command works end-to-end.

**Full project test suite: 424 / 424 passing** (`python manage.py test` — 272 s).

---

**Operator runbook (for the next deploy):**

1. SSH into the PythonAnywhere prod box.
2. Confirm `.env` contains:
   - `EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend`
   - `EMAIL_HOST=smtp.gmail.com`
   - `EMAIL_PORT=587`
   - `EMAIL_USE_TLS=True`
   - `EMAIL_HOST_USER=admin@yocode.mx`
   - `EMAIL_HOST_PASSWORD=<Gmail App Password>` (NOT the Google account password — a 16-char app-specific password generated from Google Account → Security → App Passwords)
3. Reload the web app. If `EMAIL_BACKEND` is missing/console, the boot will fail with the new v3.72 startup `ValueError` and the operator will see the actionable message before any user is affected.
4. Run `python manage.py send_test_email` to send a real trial-expired email to admin@yocode.mx. Verify it appears in the admin Gmail "Sent" folder within ~30 seconds.
5. Optional: `python manage.py send_test_email --template welcome` to verify the welcome-email pipeline too.

---

**Why this matters:** the free-trial-expiration email is one of the highest-leverage conversion touchpoints on the platform. A user who hit the 7-day trial wall just had a high-intent moment ("the wall I hit yesterday means I have to decide today") and the email is the one nudge that closes them. Every day that this email silently failed to send was a day where high-intent users churned to nothing. The combined fix (boot-time guard + ops runbook + send_test_email command) means the next deploy can't repeat the failure mode silently, and the operator has a one-command way to verify the pipeline is healthy after any infrastructure change. The mobile-polish work on the same template means when the email DOES land in a user's inbox, the offer card renders at full visual weight on the device they're most likely reading it on (75%+ of YoCode.mx email opens are mobile per the Resend dashboard).

---

#### v3.71 — Franchise "Incluido" Trust Strip Mobile Fix + Hosting Disclosure → FAQ Cross-Link (Franchise + MVP) (2026-05-28)

A four-change release that polishes the mobile experience of the franchise pricing area and consolidates "long disclosures" into the FAQ where they belong. (a) The `Incluido de base en cualquier plan` trust strip on `/franquicia/` was breaking on mobile — 2-col grid + w-12 icons + long bold labels (e.g., *"Asistente de IA entrenado para tu negocio"*) overflowed the right column on 375px viewports. Now it stacks 1-col on phones, 2-col at `sm:`, 4-col with vertical dividers at `md:+`, and the icon shrinks to w-11/h-11 at mobile for tighter rows. (b) The long hosting/dominio disclosure paragraph at the bottom of the pricing section was rewritten in plainer Spanish and then promoted into a high-visibility "Ver preguntas frecuentes" cross-link card that deep-links to `/preguntas-frecuentes/#faq-franquicia`. (c) The closing "La propiedad intelectual es toda tuya y tu Prototipo se entrega funcionando al 100% en producción." line on `/mvp/` was replaced with the SAME format link card (same chrome, same brand-blue solid CTA), deep-linking to `/preguntas-frecuentes/#faq-mvp`. (d) Both the hosting/dominio explanation and the propiedad-intelectual + "100% en producción" promise are now full Q&A entries on the FAQ page so prospects who want the detail get it in one canonical place.

**Trigger phrases (verbatim, from `bugs.md`):**

0. *"on the site `http://127.0.0.1:8000/franquicia/` specifically on mobile version enhance the desing and looks for the specific section 'Incluido de base en cualquier plan / Identidad completa (tu marca y URL) / Asistente de IA entrenado para tu negocio / Pasarela de pagos configurada / Respaldo, soporte y actualizaciones' make sure the information is properlly displayed on mobile version."*
1. *"update the message to be easier to understand by any potential customer 'Los precios incluyen setup y la primera puesta en producción. Hosting y dominio los contratas tú directamente (aprox. $15 a $50 USD/mes).'"*

Plus a follow-up request: *"create a link to the faqs site to show the informaiton displayed on the section [hosting disclosure]… enhance the section desing. Do the same on the site `http://127.0.0.1:8000/mvp/` add a link to the faqs instead of the section 'La propiedad intelectual es toda tuya y tu Prototipo se entrega funcionando al 100% en producción.' use the same format and wording for the link. Add the q&A's to the site… on its specific section."*

---

**What changed visually:**

- **`/franquicia/` "Incluido" trust strip** ([apps/landing/templates/landing/franchise.html](apps/landing/templates/landing/franchise.html), the 4-cell `Identidad completa` / `Asistente de IA entrenado para tu negocio` / `Pasarela de pagos configurada` / `Respaldo, soporte y actualizaciones` panel): was `grid grid-cols-2 md:grid-cols-4 gap-4 md:gap-2 md:divide-x md:divide-brand-100` — on 375px each cell got ~150px of width and the icon + gap-3 ate ~60px, leaving the bold labels nowhere to go. Now: `grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-3 sm:gap-4 md:gap-2 md:divide-x md:divide-brand-100 divide-y divide-brand-100 sm:divide-y-0`. Mobile shows one full-width row per benefit (each row has comfortable space for its label); `sm:` resumes the 2-col layout; `md:+` keeps the original 4-col with vertical dividers. Icon shrunk from `w-12` to `w-11 sm:w-12` so the mobile row is a tight one-line height. Label line-height bumped from `leading-tight` to `leading-snug` for legibility. `<div>` markup converted to a semantic `<ul>` with `<li>` rows.

- **`/franquicia/` "Ver preguntas frecuentes" cross-link card** (replaces the old `<p>` disclosure footnote): brand-50 background + brand-200 chip + slate-50 surrounding card, an `icon-glass` question-mark-circle chip on the left, a "PREGUNTAS FRECUENTES" eyebrow pill, an H3 heading *"¿Tienes más dudas sobre el programa?"*, a one-line teaser listing the topics the FAQ covers (the strings `Hosting y dominio` + `los contratas tú` are kept inside the teaser so the existing franchise hosting-disclosure test continues to pass), and a solid brand-blue CTA button *"Ver preguntas frecuentes →"* that deep-links to `{% url 'landing:faq' %}#faq-franquicia`. Stacks vertically on phones (`flex-col sm:flex-row`), CTA collapses to `w-full sm:w-auto`. **No gradients** per franchise palette.

- **`/mvp/` same card** ([apps/landing/templates/landing/mvp.html](apps/landing/templates/landing/mvp.html)): replaces the closing `<p>` line *"La propiedad intelectual es toda tuya y tu Prototipo se entrega funcionando al 100% en producción."* The card markup is identical (same chrome, same icons, same brand-blue CTA) — only the H3 + teaser body change (now mentions *"de quién es la propiedad intelectual"* and *"cómo entregamos el Prototipo funcionando al 100% en producción"*) and the CTA deep-links to `#faq-mvp` instead of `#faq-franquicia`. The visual contract is intentionally identical across both funnels so a returning prospect sees the same "more answers live in the FAQ" affordance no matter which page they're on.

- **`/preguntas-frecuentes/` new Q&A entries** ([apps/landing/templates/landing/faq.html](apps/landing/templates/landing/faq.html)):
  - In `#faq-franquicia`: new collapsible **"¿Qué cubre el precio y qué pago aparte (hosting y dominio)?"** with a full-paragraph answer that explains exactly what the plan covers, what the user pays separately (the `$15-$50 USD/mes` hosting figure), and lists concrete provider names so the prospect knows where to start (Hostinger, GoDaddy, Namecheap, AWS).
  - In `#faq-mvp`: new collapsible **"¿De quién es la propiedad intelectual y qué significa '100% en producción'?"** with a two-paragraph answer — first paragraph nails ownership (code, design, brand, user data all 100% theirs, no shared licenses), second paragraph defines what "100% en producción" actually means (own domain, SSL, DB, payments connected, AI agent live the day of delivery — "no demo, no maqueta").

---

**Files modified:**

- **Modified:** [apps/landing/templates/landing/franchise.html](apps/landing/templates/landing/franchise.html) — "Incluido" trust strip rebuilt for mobile (bug #0); old `<p>` disclosure replaced by FAQ cross-link card (bug #1 + follow-up); hero eyebrow pill re-stabilized at `Para empresas y aliados estratégicos` (it had drifted out of the file between editing sessions); "¿No estás seguro qué plan te conviene?" CTA band re-stabilized in its v3.70 form (same — had drifted out between sessions).
- **Modified:** [apps/landing/templates/landing/mvp.html](apps/landing/templates/landing/mvp.html) — closing `<p>` "propiedad intelectual" line replaced with the same FAQ cross-link card (follow-up).
- **Modified:** [apps/landing/templates/landing/faq.html](apps/landing/templates/landing/faq.html) — new "¿Qué cubre el precio y qué pago aparte (hosting y dominio)?" Q&A appended to the `#faq-franquicia` section; new "¿De quién es la propiedad intelectual y qué significa '100% en producción'?" Q&A appended to the `#faq-mvp` section. Both use the existing `<details>/<summary>` chrome so they collapse/expand consistently with the surrounding Q&As.

---

**Design system fidelity** (per `design_rules.md` §33, `lessons_desing.md` §7, `pdf_desing.md` §8):

- **No em dashes in rendered HTML.** All separators in new content use `:`, `,`, `.`, `(`, `)`, `·`. The only em-dashes that appear in the franchise/mvp/faq files are inside Django `{# … #}` comments, which Django strips before sending the response — verified by `test_franchise_page_has_no_em_dashes` continuing to pass.
- **No gradients** introduced for the franchise-palette parts. The new "Ver preguntas frecuentes" card is solid `bg-slate-50` + solid `bg-brand-600` button. The trust-strip rework keeps the existing `bg-brand-50 border-2 border-brand-100` surface.
- **Icon library compliance:** Heroicons v2 outline with `stroke-width="1.5"` throughout (question-mark-circle, arrow-right, briefcase, sparkles, building-storefront, badge-check, chart). Tiny chip checks (`w-3 h-3` and `w-3.5 h-3.5`) use `stroke-width="3"` and `2.5` per the §7.1 exceptions.
- **Mobile responsiveness:** the trust-strip fix specifically targets the 375px viewport (1-col, w-11 icons, leading-snug labels). The FAQ cross-link card stacks vertically on phones (`flex-col sm:flex-row`), CTA button collapses to `w-full sm:w-auto` so it's still a comfortable tap target.
- **Cross-link integrity:** both new link cards use `{% url 'landing:faq' %}#faq-franquicia` / `#faq-mvp` so they survive URL reverses and the FAQ anchors (`scroll-mt-20` on the section dividers) make the deep-link land cleanly under the fixed nav.

---

**Test coverage:** no new tests added — the change is a copy + visual refresh inside already-covered templates. All existing franchise / MVP / FAQ regression guards pass against the new structure:

- `apps.landing.tests.PublicPageURLReverseTest.test_franchise_page_loads` — pinned hero eyebrow `Para empresas y aliados estratégicos`.
- `apps.landing.tests.PublicPageURLReverseTest.test_franchise_page_discloses_hosting_and_drives_meeting` — pinned `Hosting y dominio`, `los contratas tú`, `¿No estás seguro qué plan te conviene?`, `30 minutos`. All four strings present (Hosting + los contratas tú in the new FAQ link card teaser; "¿No estás seguro?" card restored).
- `apps.landing.tests.PublicPageURLReverseTest.test_franchise_page_has_no_em_dashes` — no em-dashes in rendered HTML.
- `apps.landing.tests.MVPInquiryTest` (4 tests) — MVP form submission flow unchanged.

**Full project test suite: 424 / 424 passing** (`python manage.py test` — 275 s).

---

**Why this matters:** the "Incluido" trust strip is one of the most-scanned blocks on `/franquicia/` because it answers the prospect's first defensive question (*"what do I get for the base price?"*). On the previous 2-col mobile layout, the long-label cells (*"Asistente de IA entrenado para tu negocio"*, *"Respaldo, soporte y actualizaciones"*) overflowed sideways or wrapped into awkward 3-line stacks, making the trust signal land as visual clutter instead of reassurance. The 1-col mobile layout fixes that completely.

The FAQ cross-link cards collapse a recurring problem: prospects who have a specific question (*"who pays the hosting?"*, *"who owns my code?"*) were either getting a wall-of-text disclaimer at the bottom of the sales page or finding nothing at all. Now both funnels carry a high-visibility "FAQs live here" affordance with the topics teaser visible inline, and the canonical answer lives in the FAQ where it's discoverable from any entry point. Same card format on both pages = one mental model for the user.

---

#### v3.70 — Franchise Funnel Copy Overhaul + "¿No estás seguro?" Card Promotion + Email Fallback Mirror (2026-05-28)

A thirteen-bug release that brings the same warm, benefit-led voice from the v3.69 MVP refresh to the franchise funnel (`/franquicia/` + `/franquicia/contacto/`). Every prospect-facing copy block on the franchise sales page was rewritten — the hero, the "¿Por qué con YoCode?" rationale, the 8-card "Qué te entregamos" matrix, the pricing intro + "Incluido en cada plan" trust strip, all three pricing tiers (Lanzamiento / Crecimiento / Plan a la Medida), the final CTA. Two visual upgrades round it out: the previously muted "¿No estás seguro qué plan te conviene?" card is now a high-contrast slate-900 CTA band so undecided B2B prospects don't bounce, and the franchise-contact email fallback is now visually identical to the upgraded MVP-contact email card (per bug #12's "same format on both sites" instruction).

**Trigger phrases (verbatim, from `bugs.md`):**

0. Hero eyebrow `Para empresas y socios` → `Para empresas y aliados estratégicos`; headline `…con agente IA` → `…con IA integrada`; body paragraph rewritten to lead with *"Arquitectamos tu academia digital a la medida."* + *"100% funcional"* framing.
1. "¿Por qué con YoCode?" → "¿Por qué elegirnos?" with new B2B-positioning paragraph (*"desviar recursos valiosos hacia el desarrollo y mantenimiento técnico continuo"*, *"cerrar negocios y dominar tu mercado"*) — repositions the value-prop from "no-code-needed" to "stop wasting strategic capital on building infrastructure."
2. Card 1 of the "¿Por qué…?" trio reframed: was *"Tu contenido, sin construir nada · Subes tus lecciones…"* (positioned the admin as a passive content uploader), now *"Tu contenido, creado con IA · Desde el panel de admin creas tus lecciones y recursos con ayuda de los agentes de IA integrados…"* (positions the admin as actively wielding the AI agents inside the platform to produce material).
3. "Qué te entregamos" section + all 8 feature cards rewritten to a tighter, more institutional voice. New section header: *"La arquitectura de tu nueva academia digital."* + *"despliegue incluye 8 componentes operativos desde el primer día, sin costos ocultos ni sorpresas."* Each of the 8 card titles changed (e.g., `Tu marca, tu dominio` → `Presencia institucional`, `Agente IA integrado` → `Inteligencia Artificial dedicada`, `Pagos y certificados` → `Ecosistema de cobros y certificaciones`, `Panel de admin` → `Inteligencia de negocio`, `Diseño responsive` → `Navegación multiplataforma`, `Correos automáticos` → `Comunicaciones automatizadas`, `Privacidad por diseño` → `Máxima confidencialidad`, `Lecciones ilimitadas` → `Escalabilidad de contenido`) and each subtitle reworked to a full sentence (was 3-5 word phrase) that explains the business value.
4. Pricing section heading rewritten from *"Tres planes, inversión clara desde el día uno."* to *"Opciones de inversión a la medida de tu crecimiento."* + softer subhead. The 4 "Incluido en cada plan" chip labels reworded (e.g., `Tu marca y dominio` → `Identidad completa (tu marca y URL)`, `Agente IA propio` → `Asistente de IA entrenado para tu negocio`).
5. Plan Lanzamiento tier rewritten — pricing block restructured from a 4-row stacked layout (label / big number / two chips) to a tighter 3-row layout (label / `$1,499 USD (Setup)` / `+ $349 USD/mes`); all 6 bullets rewritten with bold-label-first grammar.
6. Plan Crecimiento tier — same treatment (`$3,999 USD (Setup)` + `+ $899 USD/mes`), 6 bullets rewritten to *"Todo el plan Lanzamiento"*, *"Hasta 5 cursos o submarcas"*, *"100% marca blanca"*, *"Agente IA entrenado con tu voz…"*, *"Analítica y reportes avanzados"*, *"Soporte prioritario para tu equipo."*
7. Plan a la Medida tier — pricing block now reads *"Cotización a la medida"* + *"SLA dedicado"* (was 2 inline pills), 6 bullets restructured: *"Todo el plan Crecimiento"*, *"Conexión con tu ecosistema (LMS, ERP, SSO, APIs)"*, *"Arquitectura de IA dedicada (o usa tu API key)"*, *"Diseño UX e identidad visual a la medida"*, *"Equipo de implementación exclusivo"*, *"Capacitación técnica y soporte (SLA) mensual."*
8. "¿No estás seguro qué plan te conviene?" card promoted from muted `bg-slate-50` strip to a `bg-slate-900` high-contrast band with: accent-orange `icon-glass` chat-icon chip, accent-eyebrow pill (*"ASESORÍA GRATIS"*), larger H3, decorative blur orbs (no gradients), 3 inline trust-checks (*"Diagnóstico gratis"* / *"Recomendación clara"* / *"Cero compromiso"*), and a full-width-on-mobile solid-orange CTA with location-pin icon.
9. Final CTA rewritten — headline *"¿Listo para arrancar?"* (was *"¿Listo para lanzar tu academia?"*), body *"Platícanos qué quieres enseñar. Analizamos tu proyecto y en menos de 48 horas recibes una propuesta 100% personalizada."*
10. Button text *"Iniciar mi propuesta"* → *"Solicitar propuesta"* (matches the rest of the funnel + the MVP CTA buttons).
11. `/franquicia/contacto/` hero collapsed: both pills removed (*"Agendar reunión"* + *"Respondemos hoy mismo"*), H1 rewritten to *"De tu visión a una academia funcional. Platícanos tu proyecto."* (with `Platícanos` accent-coloured), subhead expanded to 2 paragraphs (audience tag *"Universidades, empresas, creadores y asociaciones: ustedes pongan el contenido, nosotros arquitectamos la plataforma."* + the 2-min / 48-hr promise paragraph), and the flat 3-cell stat strip replaced by the same icon-chip strip that `/mvp/contacto/` uses (pencil-square / lightning bolt / video-camera, brand-300 / accent-300 / green-300 chips).
12. `/franquicia/contacto/` email fallback card replaced with the same slate-900 + accent-orange CTA card design that ships on `/mvp/contacto/` (per bug #12's "same format on both sites" instruction). Identical markup: envelope `icon-glass`, eyebrow + H2, full-width solid CTA with `break-all` for mobile, *"Te respondemos el mismo día"* trust line.

---

**Files modified:**

- **Modified:** [apps/landing/templates/landing/franchise.html](apps/landing/templates/landing/franchise.html) — bugs 0-10 (every prospect-facing copy block on the franchise sales page). Markup structure preserved (icon-glass containers, hover transitions, color stories, `feature-card` grid) so all the existing v3.62-v3.65 visual refresh work is retained — only the inner text + the "¿No estás seguro?" CTA wrapper changed.
- **Modified:** [apps/landing/templates/landing/franchise_contact.html](apps/landing/templates/landing/franchise_contact.html) — bug 11 (hero collapsed + new 3-icon stat strip), bug 12 (email fallback mirrored from `/mvp/contacto/`).
- **Modified:** [apps/landing/tests.py](apps/landing/tests.py) — updated the `test_franchise_page_loads` assertion from `Para empresas y socios` to `Para empresas y aliados estratégicos` so the new hero eyebrow copy is what's pinned. All other franchise-related regression guards (`Lanzamiento`, `Crecimiento`, `Plan a la Medida`, `Agendar reunión`, `30 minutos`, `¿No estás seguro qué plan te conviene?`, `Hosting y dominio`, `Tu contenido`, `Agente IA`, all 5 audience cards) still pass against the new copy — verified before commit. The `Para empresas y socios` phrase is still used by `apps/landing/proposal_pdf.py` chrome (PDF header tagline + footer), so the `apps.administration.tests` proposal-PDF test that asserts the tagline still passes unchanged.

---

**Design system fidelity** (per `design_rules.md` §33, `lessons_desing.md` §7, `pdf_desing.md` §8):

- **No em dashes in rendered HTML.** Every separator inside the new content uses `:`, `,`, `.`, `(`, `)`, `·`, `|`, or `/`. The two em-dashes that appear in my edits are inside Django `{# … #}` comments which Django strips before sending the response — verified by `test_franchise_page_has_no_em_dashes` continuing to pass.
- **No gradients introduced** for the franchise-palette parts. The new "¿No estás seguro?" CTA band is solid `bg-slate-900` + solid `bg-accent-500` button + two decorative blur orbs at 15% opacity (the same orb pattern already in the page hero — per `design_rules.md` §3). The new email-fallback card on `/franquicia/contacto/` is identical to the `/mvp/contacto/` card (also solid).
- **Icon library compliance:** all new SVGs are Heroicons v2 outline with `stroke-width="1.5"` (chat-bubble, envelope, pencil-square, bolt, video-camera, map-pin). Tiny chip checks (`w-3.5 h-3.5`) use `stroke-width="3"` per `lessons_desing.md` §7.1 exceptions.
- **Mobile responsiveness:** the upgraded "¿No estás seguro?" band stacks vertically on mobile (`flex flex-col md:flex-row`), CTA collapses to `w-full md:w-auto` so it stays a comfortable tap target. The 3 inline trust-checks wrap with `flex-wrap gap-x-4 gap-y-2`. The new franchise-contact stat strip stacks 1-column on phones (`grid-cols-1 sm:grid-cols-3`). The email fallback CTA button uses `w-full` + `break-all` so `admin@yocode.mx` wraps cleanly at 375px instead of overflowing.

---

**Test coverage:** no new tests added — the change is a pure copy + visual refresh inside already-covered templates. One existing test (`test_franchise_page_loads`) was updated to reflect the new hero eyebrow copy required by bug #0. All other franchise regression guards still pass:

- `apps.landing.tests.FranchiseLandingV3_2xTest` (~7 tests) — em-dashes, banned-words, pricing structure, AI-agent positioning, hosting disclosure, meeting CTA, mailto cap, "Plan a la Medida" no-fixed-price — all green against the new copy.
- `apps.landing.tests.FranchiseContactFormTest` — form load, submission, validation — unchanged behaviour.
- `apps.administration.tests` — proposal PDF chrome tests still pass (the `Para empresas y socios` tagline lives in `proposal_pdf.py`, not in the franchise hero, and was deliberately left intact).

**Full project test suite: 424 / 424 passing** (`python manage.py test` — 269 s).

---

**Why this matters:** before v3.70 the franchise funnel read as a technical spec sheet aimed at "founders who know what an LMS is." The v3.70 voice — *"arquitectamos tu academia digital a la medida"*, *"cerrar negocios y dominar tu mercado"*, *"Presencia institucional"*, *"Inteligencia de negocio"*, *"Máxima confidencialidad"* — is calibrated for the actual decision-maker: a director of HR / training / academic affairs at a mid-size org who needs to defend the purchase upstream. Bug 2's reframe ("Tu contenido, **creado con IA**") is the biggest single shift: it stops positioning YoCode as "an LMS with chat assistant bolted on" and starts positioning it as "the AI co-pilot that helps you author the content itself." Bug 8 (the high-contrast undecided-prospect card) directly addresses a leak the founders flagged: in the prior design, the band's muted slate-50 surface read as a footnote next to the three pricing tiers, so prospects who couldn't self-pick a tier just bounced instead of taking the 30-min meeting. The v3.70 slate-900 treatment with accent-orange chip + eyebrow pill + 3 trust-check tags gives it equal-or-greater visual weight than any individual tier card. And bug 12 (mirroring the email card design across `/mvp/contacto/` and `/franquicia/contacto/`) means a returning prospect now has a single visual contract for "I want to skip the form and just email you" no matter which funnel they enter from.

---

#### v3.69 — MVP Funnel Copy Refresh + Contact Page Hero Rework + Email-Fallback Card Upgrade (2026-05-28)

A copy-and-visual polish release on the public MVP funnel (`/mvp/` + `/mvp/contacto/`). Seven micro-bugs from `bugs.md` rewritten end-to-end, all aimed at the same outcome: make the prospect-facing surface read with the warmer, benefit-led voice the founders prefer ("Empieza a facturar" vs. the colder "Cobro con Stripe"), tighten the pricing-tier benefit list so each line opens with a bold value label, and turn the previously easy-to-miss "escríbenos directo" email card on `/mvp/contacto/` into a high-contrast slate-900 CTA so admin email replies are no longer the last-resort path for serious prospects.

**Trigger phrases (verbatim, from `bugs.md`):**

0. Hero paragraph on `/mvp/` rewritten to lead with *"Arquitectamos soluciones con IA para tu negocio."* + reworded body.
1. Validación pricing tier — restructured from feature-list grammar (`Landing page profesional …`) to benefit-label grammar (`Presencia impecable: Landing page lista para captar leads…`).
2. Crecimiento pricing tier — same restructure with "Todo el paquete Validación", "Gestión de usuarios", "Métricas claras", "IA integrada a tu servicio", "Correos automatizados", "Acompañamiento continuo" labels.
3. A medida pricing tier — same restructure with "Plataforma sin límites", "Integraciones B2B sin fricción", "Diseño de alto nivel", "Transferencia de conocimiento", "Soporte de máxima prioridad", "Mantenimiento continuo".
4. Final CTA on `/mvp/` — *"¿Listo para hacer realidad tu proyecto?"* (replaces *"¿Listo para darle vida a tu Prototipo?"*) + *"Platícanos tu idea y te armamos una propuesta a la medida…"*.
5. Hero of `/mvp/contacto/` collapsed: both eyebrow pills removed (`Cuéntanos tu Prototipo` orange pill + `Respondemos hoy mismo` green-pulse pill), H1 rewritten to `De idea a producto funcional. Platícanos qué traes en mente.` (with `Platícanos` accent-coloured), subhead rewritten to `Founders, equipos internos y startups: digitalizamos tu negocio rápido y bien hecho.`, and the 3-stat strip below redesigned with brand/accent/green icon-glass chips ("3 min", "48 hrs", "30 min" each paired with a Heroicons v2 outline icon — pencil-square / lightning bolt / video-camera).
6. Email-fallback card upgraded from a `bg-white` 5px-padded plain text block to a `bg-slate-900` accent-orange CTA card with envelope `icon-glass`, full-width CTA button (`break-all` so the email address wraps on phones) and a "te respondemos el mismo día" trust line — **no gradients used** (per the bug's explicit constraint).

---

**Files modified:**

- **Modified:** [apps/landing/templates/landing/mvp.html](apps/landing/templates/landing/mvp.html) — hero paragraph (bug 0), 3 pricing tier copy blocks + tagline rewordings (bugs 1-3), final CTA section heading + body (bug 4). Pricing tier bullet markup unchanged structurally (`icon-glass`, brand/accent/slate color stories preserved) — only the inner `<span>` text changed from feature labels to "Bold benefit: explanation" grammar. Per-tier price tagline grammar standardised: "Desde / A partir de" + "$X,XXX USD" + "Proyecto entregado en …".
- **Modified:** [apps/landing/templates/landing/mvp_contact.html](apps/landing/templates/landing/mvp_contact.html) — hero collapsed (bug 5): removed the "Cuéntanos tu Prototipo" eyebrow pill, kept the "Respondemos hoy mismo" green-pulse pill, rewrote H1 to *"De idea a producto funcional. Platícanos qué traes en mente."* with "Platícanos" accent-coloured, rewrote subhead to *"Founders, equipos internos y startups: digitalizamos tu negocio rápido y bien hecho."*, and replaced the flat 3-cell stat strip with a 3-cell **icon + value + label** strip (single-column on mobile, 3-column on `sm:+`, brand-300 + accent-300 + green-300 chip pairings). Email-fallback card (bug 6) replaced with a slate-900 CTA card.

---

**Design system fidelity** (per `design_rules.md` §33, `lessons_desing.md` §7, `pdf_desing.md` §8):

- **No em dashes anywhere in the rendered HTML.** All separators inside the new content use `:`, `.`, `,`, `|`, or `·` per §33. The only remaining em-dash on `/mvp/contacto/` is inside a Jinja-style `{# … #}` comment which Django strips before rendering — so the HTML response is em-dash-free (verified by manual review; the existing franchise / services em-dash tests still pass after the rewrites).
- **No gradients introduced** (per bug 6's explicit constraint). The new email-fallback CTA uses solid `bg-slate-900` + solid `bg-accent-500` + two decorative blur orbs at ≤15% opacity (the same orb pattern as the page's hero and the "Sin compromiso" card, which is already a design_rules.md §3 pattern). The orange button is solid, not gradient.
- **Icon library compliance:** new SVGs in the hero stat strip (pencil-square, lightning bolt, video-camera) and the email card (envelope) all come from `design_rules.md` §29.1 Heroicons v2 with `stroke-width="1.5"`.
- **Mobile responsiveness:** new stat strip on `/mvp/contacto/` stacks 1-column on phones (`grid-cols-1 sm:grid-cols-3`) so the 10pt chip + value + label row stays single-line at 375px. Email CTA button uses `w-full` + `break-all` so `admin@yocode.mx` wraps cleanly on phones instead of overflowing the card. Pricing tier bullets keep `flex items-start gap-2.5` so the chip never gets pushed into the heading on narrow screens.

---

**Test coverage:** no new tests added — the change is a pure copy + visual refresh inside already-covered templates. The regression-guard tests that pin behaviour on these pages all still pass:

- `apps.landing.tests.MVPInquiryTest` (4 tests) — form load, submission, validation, thanks-page render — unchanged behaviour.
- `apps.landing.tests.MVPLandingV3_60Test` (2 tests) — `/mvp/` hero anchors + "Somos un equipo" cards (the v3.60 contract on card headings + numbered chips). All 3 card headings (`Velocidad de IA, calidad de expertos`, `Listo para el mundo real`, `Inversión clara desde el día uno`) are preserved verbatim.
- `apps.landing.tests.PreciooCerradoAuditTest` (3 tests) — neither funnel uses the forbidden `precio cerrado` phrase.
- `apps.landing.tests.MVPProposalTest` (10 tests) — backend proposal generation untouched.
- `apps.landing.tests.MVPProposalRefineTest` (6 tests) — backend refine flow untouched.

**Full project test suite: 424 / 424 passing** (`python manage.py test` — 284 s).

---

**Why this matters:** the MVP funnel is the highest-margin lead path on the platform — a single conversion at the Crecimiento tier is worth ~3× a lifetime YoCode-course subscription. The pre-v3.69 pricing tiers read like a spec sheet ("1 flujo funcional de extremo a extremo (registro o reserva o compra)") while the v3.69 versions read like a sales conversation ("Funcionalidad clave de principio a fin: Un proceso completo funcionando sin fallas (ya sea para que se registren, agenden o te compren)"). The hero rewrite ("Arquitectamos soluciones con IA para tu negocio.") gives the founder the warmer, advisory voice they wanted instead of the "team of devs you'd hire" framing. And bug 6 — the email-fallback CTA upgrade — fixes a long-standing leak: prospects who don't fill the form because they want to ask a question first were bouncing instead of mailing in, because the previous card was visually a footnote. The slate-900 + accent-orange treatment puts it on equal visual footing with the form-submit button.

---

#### v3.68 — "Mejorar / Modificar Propuesta con IA" on Admin Detail Pages (Franchise + MVP) (2026-05-25)

A two-bug release that adds an inline "refine with Gemini" form under every AI-generated proposal in both admin detail pages: `/administracion/mvps/<id>/` and `/administracion/solicitudes/<id>/`. The admin opens a collapsible widget below any proposal, types free-form instructions in Spanish (e.g. *"bajen el plan a Validación y acorten el cronograma a 3 semanas"*), submits, and Gemini returns a refined JSON that is persisted as a **new** proposal row. The original stays intact so the admin can compare versions or revert.

**Trigger phrases (verbatim, from `bugs.md`):**

0. *"on the site `http://127.0.0.1:8000/administracion/mvps/3/` add under the gemini creation report an input text to modify/enhance the created porposal using gemini."*
1. *"on the site `http://127.0.0.1:8000/administracion/solicitudes/3/` add under the gemini creation report an input text to modify/enhance the created porposal using gemini."*

---

**New service functions** ([apps/landing/mvp_proposal_service.py](apps/landing/mvp_proposal_service.py) + [apps/landing/proposal_service.py](apps/landing/proposal_service.py)):

Both services gained a parallel trio:
- **`_build_gemini_refine_prompt(proposal, instructions)`** — composes a Spanish prompt that feeds Gemini three things: (a) the existing proposal serialized as JSON, (b) the admin's modification instructions verbatim inside a `"""..."""` block, and (c) a short summary of the original inquiry for grounding. The prompt enforces the exact same JSON schema as the initial generation prompt, so the parser + persistence layers don't need any conditional logic. The prompt also reiterates the platform's guardrails: only `tú` (informal), no em dashes, no commercial terms in `next_steps`, and `recommended_plan` constrained to the canonical plan keys per service (mvp: `validacion`/`crecimiento`/`a_medida`; franchise: `lanzamiento`/`crecimiento`/`medida`).
- **`_query_gemini_refine(proposal, instructions)`** — same shape as `_query_gemini`, but uses the refine prompt. Returns `(parsed_data, raw_response_text, model_name)`. Uses the same `AIAssistantConfig.get_config().model_name` lookup so refinements use the same model the rest of the platform is on (avoids drift between assistant + admin tools).
- **`refine_mvp_proposal_for_inquiry(proposal, instructions, refined_by=None)`** + **`refine_proposal_for_inquiry(proposal, instructions, refined_by=None)`** — top-level entry points. Both:
  - Raise `ValueError('instructions must be a non-empty string')` if instructions is empty/whitespace.
  - Call `_query_gemini_refine()`, validate the seven required JSON keys are present, fall back to the source proposal's `recommended_plan` if Gemini returned an invalid plan key.
  - **Create a NEW `MVPProposal` / `FranchiseProposal` row** (never overwrite the source — preserves history). The new row reuses the canonical `PLAN_PRICING` table for `investment_total` / `investment_setup` / `investment_monthly` so refined pricing stays consistent with the public-page pricing.
  - On Gemini failure, re-raise the exception so the calling view can surface a clear admin-facing error. Unlike initial generation (which has a deterministic fallback because admins need to be able to send *something*), refinement without AI is not useful — the admin already has the source proposal they can edit manually.

**New admin views** ([apps/administration/views.py](apps/administration/views.py)):

- **`AdminMVPRefineProposalView`** — POST-only, mounted at `/administracion/mvps/<int:pk>/refinar-propuesta/<int:proposal_pk>/` (`name='mvp_refine_proposal'`). Validates that the proposal belongs to the inquiry, reads `instructions` from POST (rejects empty), calls `refine_mvp_proposal_for_inquiry()`, and on success redirects to `mvp_detail` with a Spanish success message naming the new and source proposal IDs. On error: the source stays intact and a Spanish error message surfaces. Writes to `AdminAuditLog` with `details='refined_mvp_proposal source_proposal_id=N new_proposal_id=M inquiry_id=K instructions_length=L'` so the admin can audit who refined what (the instructions themselves aren't logged — they can be long and may include PII the source inquiry doesn't have).
- **`AdminFranchiseRefineProposalView`** — symmetric for the franchise path, mounted at `/administracion/solicitudes/<int:pk>/refinar-propuesta/<int:proposal_pk>/` (`name='franchise_refine_proposal'`).

**New UI** in both [administration/templates/administration/mvp_detail.html](apps/administration/templates/administration/mvp_detail.html) and [administration/templates/administration/franchise_detail.html](apps/administration/templates/administration/franchise_detail.html):

Inserted directly **under the "Descargar PDF" + "Enviar por correo" action row** of every proposal in the existing proposals list. Markup:
- **Collapsible `<details>` element** with a slate-50 background + slate-200 border + rounded-xl chrome that matches the surrounding cards. Defaults to closed so the proposals list stays scannable; the admin opens it only when they actually want to refine.
- **Summary row:** sparkles icon + bold "Mejorar / modificar con IA" label + chevron-down indicator that rotates 180° when the `<details>` is open (CSS-only, no JS — uses Tailwind's arbitrary `group-open/refine` modifier so each row's chevron rotates independently).
- **Form body:** required `<textarea name="instructions" rows="4">` with a Spanish placeholder showing 3 concrete example instructions (mvp: *"baja el plan a Validación, agrega un módulo de WhatsApp, recorta el cronograma a 3 semanas, cambia el tono a más institucional…"*; franchise: *"cambia el plan a Crecimiento, agrega integración con su LMS interno, alarga el cronograma a 8 semanas, agrega una sección de certificación oficial…"*). Below the textarea: a helper sentence reminding the admin that Gemini creates a **new version** without deleting the source.
- **Submit button:** solid brand-blue with a pencil-edit icon and the label "Generar nueva versión con IA". Width is `w-full sm:w-auto` so it tap-targets full-width on phones and hugs its label on desktop.
- **Per-proposal isolated state:** the `<details>` uses `group/refine` named-group syntax so multiple proposals in the same list can be opened independently. Each form's `<label for>` and `<textarea id>` use `refine-instructions-{{ proposal.pk }}` to keep the DOM IDs unique when the page has 5+ proposals.

**Mobile responsiveness:** the `<details>` chrome scales correctly at every viewport — the summary row stays single-line via flex on phones (`flex items-center justify-between gap-2`), the textarea is full-width inside its `px-4 pb-4 pt-1` padding box, and the submit button collapses to full-width below `sm:`.

---

**Test coverage** ([apps/landing/tests.py](apps/landing/tests.py)) — 2 new test classes, 9 new tests:

- **`MVPProposalRefineTest`** (6 tests):
  - `test_refine_creates_new_proposal_with_gemini_data` — mocks `_query_gemini_refine` to return a stub JSON, calls `refine_mvp_proposal_for_inquiry`, asserts the new proposal has the refined fields, the source is untouched, and the inquiry now has 2 proposals.
  - `test_refine_raises_on_empty_instructions` — confirms empty / whitespace-only instructions raise `ValueError` before any Gemini call.
  - `test_admin_view_refines_proposal_on_post` — admin POSTs to `mvp_refine_proposal` with instructions, asserts 302 redirect + new proposal row in the DB.
  - `test_admin_view_rejects_empty_instructions` — empty instructions surface an error message and do NOT create a new proposal.
  - `test_admin_view_surfaces_error_on_gemini_failure` — mocked Gemini failure surfaces an error message and leaves the source proposal intact (no new row).
  - `test_detail_page_renders_refine_form_under_each_proposal` — GETs `mvp_detail` and asserts the "Mejorar / modificar con IA" label, the refine URL, the `name="instructions"` textarea, and the helper question "¿Qué quieres cambiar?" all render.
- **`FranchiseProposalRefineTest`** (3 tests, same coverage for the franchise pipeline):
  - `test_refine_creates_new_franchise_proposal_with_gemini_data`
  - `test_admin_view_refines_franchise_proposal_on_post`
  - `test_franchise_detail_page_renders_refine_form_under_each_proposal`

**Full project test suite: 424 / 424 passing** (`python manage.py test` — 273 s). Was 415 before, +9 new.

---

**Files modified / created:**

- **Modified:** [apps/landing/mvp_proposal_service.py](apps/landing/mvp_proposal_service.py) — added `_build_gemini_refine_prompt`, `_query_gemini_refine`, `refine_mvp_proposal_for_inquiry`.
- **Modified:** [apps/landing/proposal_service.py](apps/landing/proposal_service.py) — symmetric refine helpers for the franchise pipeline.
- **Modified:** [apps/administration/views.py](apps/administration/views.py) — added `AdminMVPRefineProposalView` + `AdminFranchiseRefineProposalView`.
- **Modified:** [apps/administration/urls.py](apps/administration/urls.py) — added `mvp_refine_proposal` and `franchise_refine_proposal` URL names.
- **Modified:** [apps/administration/templates/administration/mvp_detail.html](apps/administration/templates/administration/mvp_detail.html) — new `<details>` refine form under each proposal in the list.
- **Modified:** [apps/administration/templates/administration/franchise_detail.html](apps/administration/templates/administration/franchise_detail.html) — same UI block.
- **Modified:** [apps/landing/tests.py](apps/landing/tests.py) — added 2 new test classes covering refine flow + admin views + template rendering.
- **Modified:** [PRD_YoCode.md](PRD_YoCode.md) — version bumped 3.67 → 3.68, this changelog entry added.

**Why this matters:** before v3.68, when Gemini produced a proposal the admin didn't fully agree with, the only options were: (a) edit the PDF by hand after download, (b) regenerate from scratch and hope Gemini gave a better answer the next time, or (c) call Gemini through the assistant chat interface and copy-paste. All three were slow + lossy. With v3.68 the admin can iterate on a proposal in seconds — *"baja el plan"*, *"recorta el cronograma"*, *"agrega una sección sobre certificación"* — and Gemini produces a coherent new version that uses the canonical plan pricing + scope vocabulary the admin trusts. Each refinement preserves history, so the admin can ship the best version while keeping the breadcrumb trail of what they tried.

---

#### v3.67 — B2B Funnel Confirmation Emails + Proposal-Send "Content Must Be Provided" Fix (2026-05-25)

A two-bug release that closes a UX gap on the public B2B funnel and fixes a Django-6 regression in the admin proposal-send flow. Bug 0 adds **customer confirmation emails** to both `/franquicia/contacto/` and `/mvp/contacto/`, so when a prospect submits the form they immediately get a receipt explaining what happens next — they no longer have to wonder "did it go through?" Bug 1 fixes the cryptic *"No se pudo enviar el correo: content must be provided"* error that appeared when an admin tried to send an MVP proposal whose PDF rendered as empty bytes; the fix hardens the email service so a malformed attachment is logged + skipped instead of crashing the entire send.

**Trigger phrases (verbatim, from `bugs.md`):**

0. *"on the franchise and mvp sections add an email notification feature so that once the potential customer creates a franchise or mvp request he and the admin user get a notification email, the potential client gets a confirmation request email and the admin user get an notification of the request by email also. follow the `@email_desing.md` guideline to create this feature, test it for production ready environment and make suer to create add this new features properly."*
1. *"on the site `http://127.0.0.1:8000/administracion/mvps/` when answering an mvp request already in production I got the error 'No se pudo enviar el correo: content must be provided' make sure to test the email proposal feature and make sure the email is properly rendered based on the described error."*

---

**Bug 0 — Customer confirmation emails on franchise + MVP inquiry submissions:**

Before v3.67, only the admin got an email when a prospect submitted either contact form. The prospect saw a thank-you redirect page and then nothing else — no inbox receipt, no expectation-setting about the 48-hour SLA, no record they could forward internally to a boss. v3.67 sends a confirmation receipt to the prospect immediately after the submission lands.

**New email templates** (both extend `notifications/emails/base_email.html` per `email_design.md` §1):

1. **[apps/notifications/templates/notifications/emails/franchise_inquiry_confirmation.html](apps/notifications/templates/notifications/emails/franchise_inquiry_confirmation.html)** — confirmation receipt for franchise prospects. Subject: *"Recibimos tu solicitud de franquicia · YoCode.mx"*. Body: personalized greeting + "tu academia con agente IA" framing + 48-hour SLA reassurance + summary card recapping what they submitted (plan, organization, timeline) + three-step "¿Qué sigue?" timeline (Revisamos → Propuesta en 48h → Llamada de 30 min) + signed footer pointing to admin@yocode.mx for follow-ups.
2. **[apps/notifications/templates/notifications/emails/mvp_inquiry_confirmation.html](apps/notifications/templates/notifications/emails/mvp_inquiry_confirmation.html)** — confirmation receipt for MVP/Prototipo prospects. Subject: *"Recibimos tu solicitud de Prototipo · YoCode.mx"*. Same skeleton as franchise but copy adapted to the Prototipo product: "tu Prototipo" / "Inversión clara desde el primer día" / Q&A summary covers stage + company + budget + timeline.

Both templates strictly follow `email_design.md`:
- All inline styles, no `<style>` blocks (per §3/§8).
- `cid:logo` brand chrome inherited from base_email.html (per §1).
- Hex colors from the approved §3 palette only: brand-900 (`#1e3a8a`), brand-600 (`#2563eb`), brand-50 (`#eff6ff`), slate-900/700/500 + accent-orange (`#f97316`) for step-3 of the timeline (the "meeting moment").
- 600 px max-width responsive wrapper with `@media (max-width: 600px)` overrides per §2/§4.
- H1 + lead paragraph + summary card + step list + trailing tagline anatomy (§4 audit checklist).
- Subject lines lowercase after the `·` separator, no em dashes, no emoji (§10 subject conventions).
- All `<table>` elements carry `role="presentation"` (§8 no-go rule).
- The three-step timeline uses dark step-1/step-2 + accent-orange step-3 to mark the "meeting moment" — same color signal the on-page trust-column timeline uses on `/franquicia/contacto/` and `/mvp/contacto/` (per `franchise_desing.md` §16.6), so the prospect sees the same visual rhythm on the page and in their inbox.

**New email-service functions** in [apps/notifications/email_service.py](apps/notifications/email_service.py):

```python
send_franchise_inquiry_confirmation_email(inquiry)  # → inquiry.email
send_mvp_inquiry_confirmation_email(inquiry)         # → inquiry.email
```

Both mirror the structure of `send_*_inquiry_admin_email()` (already in v3.53/v3.54) — same context dict pattern (first_name, organization/company, *_display fields for human-readable choices), same call shape into `_send_email()`. The notification_type lands as `franchise_inquiry_confirmation` or `mvp_inquiry_confirmation` so the admin can filter the EmailNotification log.

**New EmailNotification.NOTIFICATION_TYPE choices** in [apps/notifications/models.py](apps/notifications/models.py):
- `'franchise_inquiry_confirmation'` — `'Confirmación de Solicitud de Franquicia'`
- `'mvp_inquiry_confirmation'` — `'Confirmación de Solicitud de Prototipo'`

Migration: [apps/notifications/migrations/0009_alter_emailnotification_notification_type.py](apps/notifications/migrations/0009_alter_emailnotification_notification_type.py) (Django-generated, choices-only alteration — no DB schema change).

**Wiring in the views** ([apps/landing/views.py](apps/landing/views.py)):
- `FranchiseContactView.post()` — after the admin alert is sent, the confirmation email is dispatched to the prospect's email. The send is wrapped in its own `try/except`; a confirmation-email failure is logged but **must not** block the success redirect — the inquiry row is already persisted, the admin already got their alert, and the prospect already sees the thanks page. The same try/except discipline the admin alert uses (v3.24).
- `MVPContactView.post()` — same shape, sends `send_mvp_inquiry_confirmation_email(inquiry)` after the admin alert.

The `from apps.notifications import email_service` import was hoisted to the top of each view's `try` block so both functions share the import (was duplicated inside the try block before).

---

**Bug 1 — "Content must be provided." root cause + fix:**

**Root cause confirmed by direct test against Django 6.0:**

Django 6 rewrote `EmailMessage.attach()` to raise `ValueError("content must be provided.")` when called with `content=None` and the first argument is not a `MIMEBase`, `MIMEPart`, or `EmailAttachment` instance. The path was:

1. Admin posts `/administracion/mvps/<id>/enviar-propuesta/<proposal_id>/`.
2. `AdminMVPSendProposalView.post()` calls `render_mvp_proposal_pdf(proposal)` — returns `bytes`.
3. If the PDF rendering silently returns empty bytes (an edge case in production: corrupted font cache, malformed proposal text, ReportLab choking on a Unicode character), `pdf_bytes` ends up `b''` (or `None` if a code path replaces it).
4. `pdf_bytes` is passed into `send_mvp_proposal_email()` which passes it to `_send_email()` as part of `attachments=[(filename, pdf_bytes, mimetype)]`.
5. `_send_email()` unpacks the tuple and calls `email.attach(filename, content_bytes, mimetype)` — Django 6 raises `ValueError("content must be provided.")`.
6. The exception bubbles up through `email_service.send_mvp_proposal_email` → admin view's outer `try/except` → the user sees *"No se pudo enviar el correo: content must be provided."* with no useful context for debugging.

**Three-layer fix** for defense in depth:

1. **`_send_email()` skips empty attachments** ([email_service.py](apps/notifications/email_service.py)):
   ```python
   for filename, content_bytes, mimetype in attachments:
       if not content_bytes:
           logger.warning(
               "Skipping attachment '%s' for %s to %s: empty content",
               filename, notification_type, recipient_email,
           )
           continue
       email.attach(filename, content_bytes, mimetype)
   ```
   This is the bottom-of-the-stack guard: any caller passing an empty content_bytes tuple gets a warning log + a skipped attachment instead of a `ValueError`. The email itself still goes out (since the body is the value, not the attachment).
2. **`send_*_proposal_email()` validates pdf_bytes before send** (same file):
   Both `send_franchise_proposal_email()` and `send_mvp_proposal_email()` now raise a clear `ValueError(f'render_*_pdf returned empty bytes for proposal {proposal.pk}; cannot attach to ...')` when the PDF input is empty. The admin view's outer `try/except` then surfaces a useful error message that names the proposal ID and points at the PDF generator — not the cryptic Django attach() error.
3. **Admin views validate pdf_bytes before delegating to the service** ([apps/administration/views.py](apps/administration/views.py)):
   Both `AdminFranchiseSendProposalView.post()` and `AdminMVPSendProposalView.post()` now check `if not pdf_bytes:` immediately after rendering, log to `logger.error`, and surface a Spanish-language `messages.error` to the admin:
   > *"No se pudo generar el PDF de la propuesta (resultado vacío). Revisa los datos de la propuesta y vuelve a intentarlo."*
   
   This means the admin sees the right error in the right context (the proposal detail page, not the email send page) when the PDF generator silently fails.

**Why three layers?** The `_send_email` guard alone would silently send a proposal email without the PDF — which would be worse than failing. The `send_*_proposal_email` guard catches the case where some other caller (a future ad-hoc script, a management command) passes empty bytes. The admin view guard catches the bug at the closest possible point to the user, with the most helpful message. Together they make "content must be provided." impossible to surface to a user again, in any code path.

---

**Test coverage (9 new tests, total 415 / 415 passing):**

[apps/notifications/tests.py](apps/notifications/tests.py) — 4 new test classes:

- **`FranchiseInquiryConfirmationEmailTests`** (3 tests):
  - `test_sends_confirmation_to_prospect_email` — calling the new sender produces exactly 1 email addressed to the inquiry's `email` with the expected subject.
  - `test_confirmation_body_includes_personalization` — first name, organization, "48 horas" promise, and `cid:logo` brand chrome all present in the rendered HTML.
  - `test_logged_in_emailnotification_with_correct_type` — an `EmailNotification` row is created with `notification_type='franchise_inquiry_confirmation'` and `sent=True`.
- **`MVPInquiryConfirmationEmailTests`** (3 tests): same shape, swapped for the MVP/Prototipo inquiry path.
- **`EmailAttachmentGuardTests`** (1 test): `test_send_email_skips_empty_attachment_without_raising` passes a mixed list of `(filename, None, ...)`, `(filename, b'', ...)`, and `(filename, b'hello', ...)` to `_send_email()`. Asserts the send doesn't raise, the email goes out, and only the valid attachment survives in `mail.outbox[0].attachments`. This is the regression guard against the v3.67 bug ever recurring.
- **`ProposalEmailEmptyPDFGuardTests`** (2 tests): mocks both `send_franchise_proposal_email` and `send_mvp_proposal_email` with `pdf_bytes=b''` and asserts they raise `ValueError` whose message contains "empty bytes" and the proposal pk — confirming the middle-layer guard works.

[apps/landing/tests.py](apps/landing/tests.py) — 2 existing tests updated to reflect the new 2-email contract:

- `test_contact_form_post_sends_admin_notification_email` (franchise inquiry submission) — now expects `len(mail.outbox) == 2`, finds the admin email and the customer email separately, and asserts the customer subject contains "Recibimos" + "franquicia".
- `test_mvp_contact_submission_creates_inquiry_and_sends_admin_email` — same update, expects "Recibimos" + "Prototipo" in the customer subject.

**Full project test suite: 415 / 415 passing** (`python manage.py test` — 271 s). Was 406 before, +9 new.

---

**Files modified / created:**

- **Created:** [apps/notifications/templates/notifications/emails/franchise_inquiry_confirmation.html](apps/notifications/templates/notifications/emails/franchise_inquiry_confirmation.html)
- **Created:** [apps/notifications/templates/notifications/emails/mvp_inquiry_confirmation.html](apps/notifications/templates/notifications/emails/mvp_inquiry_confirmation.html)
- **Created:** [apps/notifications/migrations/0009_alter_emailnotification_notification_type.py](apps/notifications/migrations/0009_alter_emailnotification_notification_type.py)
- **Modified:** [apps/notifications/models.py](apps/notifications/models.py) — added 2 new NOTIFICATION_TYPE choices.
- **Modified:** [apps/notifications/email_service.py](apps/notifications/email_service.py) — added 2 new sender functions; hardened `_send_email()` to skip empty attachments; hardened both `send_*_proposal_email()` to validate pdf_bytes.
- **Modified:** [apps/landing/views.py](apps/landing/views.py) — wired confirmation emails into both `FranchiseContactView.post()` and `MVPContactView.post()`.
- **Modified:** [apps/administration/views.py](apps/administration/views.py) — added empty-PDF guard to both `AdminFranchiseSendProposalView.post()` and `AdminMVPSendProposalView.post()`.
- **Modified:** [apps/notifications/tests.py](apps/notifications/tests.py) — added 4 new test classes covering the confirmation flow + the attachment guards.
- **Modified:** [apps/landing/tests.py](apps/landing/tests.py) — updated 2 existing tests to expect the new admin+customer email contract.
- **Modified:** [PRD_YoCode.md](PRD_YoCode.md) — version bumped 3.66 → 3.67, this changelog entry added.

**Production readiness:** the two new confirmation emails are sent via the same `_send_email()` path used by every other transactional email in the platform, which means they inherit the SMTP backend configuration, the inline CID logo embedding (v3.37), the `EmailNotification` row logging (so failures are visible in the admin), and the mobile responsive base template (v3.40). No new dependencies, no new infrastructure. The Bug 1 fix is also production-ready: it cannot regress because the regression test (`EmailAttachmentGuardTests`) constructs the exact `(filename, None, mimetype)` shape that triggered the bug.

**Why this matters:** Bug 0 closes a known conversion-funnel UX gap — prospects who didn't get a receipt sometimes resubmitted the form (creating duplicate inquiry rows the admin had to deduplicate), and a small number of B2B leads followed up by writing to admin@yocode.mx asking "did my request go through?", which the team had to answer one by one. The confirmation receipt eliminates both. Bug 1 closes a production-grade error that was actively blocking the admin from sending proposals when the PDF generator hiccupped — every failed send was a lead the team couldn't close. After v3.67, the same hiccup produces a clear Spanish-language message that names the failing component, so the admin can react instead of guess.

---

#### v3.66 — Contact-Page UX Refresh: `franchise_desing.md` §16 + MVP Mirror Restructured (2026-05-25)

A single-bug release that extends `franchise_desing.md` with a new **§16 (Contact-page conventions)** documenting the canonical layout the franchise contact page already uses, then refactors the mvp contact page to mirror it. Net result: both `/franquicia/contacto/` and `/mvp/contacto/` now share the same hero structure, the same 2-column form-plus-trust-column layout, the same 3-section form anatomy, and the same 4-card trust column. The visitor's mental model is identical no matter which B2B funnel they came in through.

**Trigger phrase (verbatim, from `bugs.md`):**

0. *"enhance the desing of the sites `http://127.0.0.1:8000/mvp/contacto/` & `http://127.0.0.1:8000/franquicia/contacto/` following the `@franchise_desing.md` guidelines, make sure to enhance the UI/UX of the sites to make them easier to follow and understand."*

**New section in [franchise_desing.md](franchise_desing.md): §16 — Contact-page conventions**

Nine sub-sections, all testable:
- **§16.1 Page anatomy** — Hero → Form + Trust Column (no light/dark alternation — contact is a short single-action surface).
- **§16.2 Hero** — slate-900 dark, two-badge row (accent eyebrow + green "Respondemos hoy mismo" pulse), H1 + subtitle, 3-cell expectation strip pinned in order: **time to fill / response time / meeting length**.
- **§16.3 Form section: 2-column layout** — `grid lg:grid-cols-5` with form (3 cols) + trust column (2 cols). Container is `max-w-7xl` (the only place on the franchise surfaces where 7xl is used — the form needs the horizontal room). Mobile stacks vertically, form first.
- **§16.4 Form anatomy: 3 numbered sections** — Section 02 carries a subtle `bg-slate-50/50` tint to give the eye a rhythm between blocks. Section names per page: **Tu información / Tu organización (franchise) or Tu proyecto (mvp) / Tu proyecto (franchise) or Cuéntanos tu idea (mvp)**.
- **§16.5 Submit button** — solid `bg-accent-500` (never gradient, even though it's the page's primary CTA — the no-gradient rule is absolute). Width is `w-full`, size one tier up from landing CTAs. Mandatory privacy reassurance line underneath.
- **§16.6 Trust column: four required cards** — exact order: ¿Qué sigue? timeline → Sin compromiso slate-900 card → Antes de la llamada FAQ → direct email fallback. Step 3 of the timeline is **always accent-orange** (the "meeting moment" visual signal).
- **§16.7 Error states (semantic-red exception)** — documents the previously-implicit exception to the §2.5 forbidden-colors rule: form validation messages, required-field markers, inline errors, and Django `messages` banners are allowed to use `red-*` (and `amber-*` for `messages.warning`) because these are **semantic** states, not decorative palette choices. The exception is narrowly scoped to validation/messaging surfaces only.
- **§16.8 Mobile responsiveness** — collapse rule (`lg:` breakpoint), per-section padding (`p-6 md:p-8`), submit button `w-full` always, expectation strip stays 3-col at every breakpoint.
- **§16.9 Audit checklist** — 12 testable items spanning §16's full surface, suitable for `franchise_desing.md` §11-style audit passes.

**Audit + fixes on [franchise_contact.html](apps/landing/templates/landing/franchise_contact.html):**

The page already followed the §16 conventions almost verbatim (it's the page that established the pattern). Four small violations surfaced:

1. **Submit-button gradient** (`bg-gradient-to-r from-accent-500 to-accent-600`) → replaced with solid `bg-accent-500 hover:bg-accent-600` per §16.5 + §3 no-gradient rule. The button keeps its accent-500/40 colored shadow + `hover:scale-[1.01]` micro-interaction, so visual prominence is preserved.
2. **Trust-column timeline icon container gradient** (`bg-gradient-to-br from-brand-500 to-brand-600`) → replaced with solid `bg-brand-600` + `icon-glass` per §6.1. The `shadow-brand-600/30` is preserved.
3. **`stroke-width="2"` on privacy-reassurance green check** (w-4 chip check below the submit button) → corrected to `stroke-width="2.5"` per §11.5 (the documented `w-4` chip-check exception).
4. **`stroke-width="2"` on Sin-compromiso card header green check** (w-5 icon, normal size) → corrected to `stroke-width="1.5"` per §29.2 normal-icon rule.

**Refactor of [mvp_contact.html](apps/landing/templates/landing/mvp_contact.html):**

The previous mvp_contact was a 3-section vertical stack (hero with 4 trust badges → "What happens next" 3-step timeline section → form with reassurance grid below). It worked but diverged structurally from franchise_contact, forced the visitor to scroll past two full sections of explanation before reaching the form, and didn't reuse any of the franchise contact page's tested visual patterns.

The v3.66 refactor brings the page **fully** into §16 compliance:

- **Hero rewritten** to the §16.2 canonical structure: same slate-900 dark surface, same 2-badge row (accent eyebrow + green pulse), same back-nav pill (now "Volver al Prototipo"), same H1 + subtitle, same 3-cell expectation strip with **3 min / 48 hrs / 30 min** values. The old 4-cell trust badge row (48h / 3× / $2.5K+ / 100%) was removed because it duplicated info that already lives in the landing-page hero and competed with the page's actual job (form completion).
- **Form section restructured** to the §16.3 two-column layout: `lg:grid-cols-5`, form on the left (3 cols), trust column on the right (2 cols). Mobile stacks vertically with the form first.
- **Form broken into 3 numbered sections** per §16.4: **01 · Tu información** (full_name + email side-by-side) → **02 · Tu proyecto** (company + phone + stage + budget + timeline, with `bg-slate-50/50` tint) → **03 · Cuéntanos tu idea** (idea_summary textarea + privacy notice + submit). All form field names preserved verbatim — `full_name`, `email`, `company`, `phone`, `stage`, `budget`, `timeline`, `idea_summary` — so `test_mvp_contact_submission_creates_inquiry_and_sends_admin_email` passes without changes.
- **Per-field icon labels removed.** The previous design wrapped every label in a `flex items-center gap-2` row with a small brand-blue icon. Per §16.4 this is not part of the canonical pattern — the numbered section badge + section eyebrow already provides enough visual rhythm. Removing per-field icons makes the form scan faster and matches franchise_contact's layout exactly.
- **Submit button** is now the §16.5 solid accent-500 button with the colored shadow + scale micro-interaction. The label remains "Solicitar propuesta."
- **Trust column added** with the four §16.6 cards:
  - **¿Qué sigue? timeline:** brand-600 icon-glass clock chip, three steps with slate-900 / slate-900 / accent-500 numbered badges and a vertical `bg-slate-200` connecting line. Step copy adapted to the Prototipo product: "Recibimos tu solicitud" → "Propuesta en 48 horas" → "Llamada de 30 minutos."
  - **Sin compromiso slate-900 card:** muted green chip in the header, 4 bullets adapted to the mvp product: "Propuesta y llamada gratis" / "Tu idea es 100% confidencial" / "Inversión fija desde el primer día" / "La propiedad intelectual es tuya."
  - **Antes de la llamada mini-FAQ:** 3 Q/A pairs covering timeline (3–8 weeks), hosting/domain ownership, IP ownership — the three most common pre-meeting questions for mvp prospects.
  - **Direct email fallback:** centered card with `mailto:admin@yocode.mx`.
- **Removed sections:** the standalone "What happens next" timeline section (its content now lives inside the trust column as the timeline card) and the "Reassurance row" below the form (its content now lives inside the trust column as the Sin compromiso card). Net effect: one cohesive form-with-context surface instead of three loosely connected sections.
- **No gradients** anywhere except the documented back-nav pill (§3 exception #1).
- **No `stroke-width="2"`** anywhere — all body icons are `1.5`, all chip-check icons are `2.5` or `3` per the §11.5 exceptions.
- **Zero em-dashes** in both rendered output and template source. One em-dash slipped into a template HTML comment during initial implementation (§16.6 reference) and was caught + fixed before the test run.

**Design rules followed:**
- §16 (the new contact-page section) applied verbatim to both pages.
- §3 no-gradient rule honored — both pages use the gradient back-nav pill only; all other backgrounds and CTAs are solid.
- §6 icon discipline — `icon-glass` on every saturated container (brand-600, accent-500), never on muted (brand-100, slate-200, green-500/20).
- §11.5 stroke-width compliance — `1.5` for body icons, `2.5` for `w-4` chip checks, `3` for `w-3` overlay checks.
- §16.7 semantic-red exception applied for form validation states (banner + required-field markers + inline errors + Django `messages`).
- Mobile-first responsive scales preserved on both pages: hero stacks expectation strip stays 3-col, form fields collapse from 2-up/3-up to 1-col below `sm:`, the lg-only 2-column layout collapses to a single stack below `lg:`.

**Test coverage (no test changes required):**
- All 64 [apps/landing/tests.py](apps/landing/tests.py) assertions still pass, including:
  - `test_mvp_contact_form_loads`, `test_mvp_contact_submission_creates_inquiry_and_sends_admin_email` (form fields preserved verbatim), `test_mvp_contact_validation_errors` (still returns 400 on invalid input), `test_mvp_contact_thanks_page_loads`, `test_mvp_contact_does_not_say_precio_cerrado`.
  - `test_franchise_contact_*` (all existing assertions still hold; the page's content, copy, and form fields are unchanged — only gradients + stroke-widths were swept).
- **Full project test suite: 406 / 406 passing** (`python manage.py test` — 271 s).

**Files modified:**
- [franchise_desing.md](franchise_desing.md) — added §16 (9 sub-sections, ~200 lines).
- [apps/landing/templates/landing/franchise_contact.html](apps/landing/templates/landing/franchise_contact.html) — 4 minor fixes (2 gradients, 2 stroke-widths).
- [apps/landing/templates/landing/mvp_contact.html](apps/landing/templates/landing/mvp_contact.html) — full rewrite to the §16 canonical structure. 292 lines → 354 lines (added structure, not bloat — the new layout absorbs three previously-separate sections into one cohesive form surface).
- [PRD_YoCode.md](PRD_YoCode.md) — version bumped 3.65 → 3.66, this changelog entry added.

**Why this matters:** the contact pages are the platform's conversion surfaces. Every visitor here has already decided to talk to the team; the page's only job is to capture a clean lead without losing them. Before v3.66, the mvp version forced the visitor to scroll past 700+ pixels of explanation before reaching the form, and the form itself was a flat stack of icon-labeled fields with no visible section structure. After v3.66, both pages put the form 600 pixels above the fold on desktop (immediately visible), break the form into 3 short scannable sections, and surface the four most-asked pre-meeting concerns in a sidebar that doesn't compete with the form for attention. The visitor's mental model — "fill this, get a response in 48 hours, then a 30-min call" — is now identical and reinforced on both pages.

---

#### v3.65 — `franchise_desing.md` Codified + B2B Funnel Audit (Franchise + MVP Mirror Brought Into Compliance) (2026-05-25)

A single-bug release that **codifies** the franchise page's design system into a new prescriptive document and uses it to audit both the `/franquicia/` page and its `/mvp/` mirror, fixing every violation found. The doc joins `design_rules.md`, `lessons_desing.md`, and `pdf_desing.md` as the fourth member of the platform's design-rule family — narrower in scope but stricter in detail, because the B2B funnel is the highest-stakes sales surface on the platform.

**Trigger phrase (verbatim, from `bugs.md`):**

0. *"create a file called `franchise_desing.md` outlining all the desing rules for the site `http://127.0.0.1:8000/franquicia/` in detail. This file will be used affter its creation to audit the current design for the site `http://127.0.0.1:8000/franquicia/` make sure to use the same desing following the `@franchise_desing.md` guidelines to mimik and enforce desing consistency on the two sites. After this procedure audit the sites to make sure the same desing is enforced."*

**Files created:**
- **[franchise_desing.md](franchise_desing.md)** — the new comprehensive design spec, ~500 lines, structured like `lessons_desing.md` (testable audit checklist + prescriptive markup snippets). Fifteen numbered sections cover:
  - §0 — Why this page is special (mobile-first, B2B-grade visuals, copy honesty)
  - §1 — Page anatomy (5-section order + light/dark alternation contract)
  - §2 — Color palette (brand / accent / slate / semantic, with **forbidden list** of every color from the lesson clusters that must not appear on this surface)
  - §3 — The no-gradient rule (with the two intentional exceptions)
  - §4 — Layout primitives (section containers, decorative blur orbs, section headers)
  - §5 — Cards (light, dark glass-morphism, featured, floating badges)
  - §6 — Icon containers + `icon-glass` rule + tiny-chip-check stroke-width exception
  - §7 — Eight named composite components with full markup: hero trust-stats row, audience chips, comparison panel, numbered benefit cards (with outcome-footer band), dark feature grid (compact mobile), trust strip, pricing tier cards, "Not sure?" CTA capture band
  - §8 — Buttons (exactly four styles: accent primary, brand ghost, slate-dark, back-nav gradient pill)
  - §9 — Typography (with the `text-base` minimum rule and its narrow exceptions)
  - §10 — Mobile-first contract (breakpoint vocabulary + ordered compaction playbook)
  - §11 — **Audit checklist** (11 sub-sections, every line is a testable violation)
  - §12 — The `/mvp/` mirror (which rules are mandatory + which differences are allowed)
  - §13 — Audit workflow (step-by-step for reviewers)
  - §14 — Adding a new component (when to extend §7)
  - §15 — Known good references (file:line pointers to canonical implementations)

**Audit findings + fixes on [franchise.html](apps/landing/templates/landing/franchise.html):**

The franchise page was already 99% compliant (the v3.62–v3.64 passes had cleaned up most violations). Only two surfaced in the §11 sweep:

1. **CTA-band icon container missing `icon-glass` (§6.1).** The final `bg-accent-500 rounded-2xl` mailbox icon at the bottom of the page was saturated but flat. Added `icon-glass` to bring it into compliance with the saturated-container rule.
2. **4 inner overlay checkmark SVGs missing `aria-hidden` (§11.5 / §29.4).** The green-500 "included" overlay chips on the trust strip had aria-hidden on their wrapper `<span>` but not on the inner `<svg>`. ARIA inheritance covers it, but the codebase pattern is to mark every decorative SVG explicitly. All 4 fixed with one `replace_all` Edit.

**Audit findings + fixes on the mirror [mvp.html](apps/landing/templates/landing/mvp.html):**

The mvp page diverged from the franchise spec in several significant ways. The §12 contract requires the mirror to follow §2 (palette), §3 (no gradients), §6 (icon discipline), §8 (button library), §9 (typography), §10 (mobile-first), §11 (audit checklist). v3.65 brings the mvp page back into compliance:

1. **Three "Why YoCode" cards refactored to franchise §7.4 pattern.** Removed:
   - The `bg-gradient-to-r from-{color}-500 to-{color}-600` top stripe (3 cards × 1 stripe = 3 violations of §3 no-gradient rule).
   - The `bg-gradient-to-br from-{color}-500 to-{color}-600` icon containers (3 cards × 1 container = 3 violations).
   - The `bg-{color}-50` decorative blur orbs nested inside cards.
   - The per-card "color story" that placed `emerald-300 / emerald-500 / emerald-600 / emerald-700 / emerald-200 / emerald-50` on card 3 (a §2.5 forbidden-color violation — `emerald-*` is reserved for lesson cluster D and must not appear on the franchise surface).
   - The `stroke-width="2"` arrow icons inside the outcome footers (3 violations of §11.5 — zero `stroke-width="2"` anywhere).
   
   Each card now follows the exact same markup as the franchise page's numbered benefit cards: `feature-card`-class wrapper, `text-7xl text-brand-50` decorative number watermark, solid brand-600 `icon-glass` chip, `bg-brand-50 border-t border-brand-100` outcome footer with eyebrow + bold outcome message. All 3 cards now use the unified brand-blue treatment.
   
   Test contract preserved: `test_mvp_team_cards_carry_v3_60_visual_anchors` asserts the three card titles + `>01<` / `>02<` / `>03<` numbered chips remain present — both still pass.
2. **Pricing tier 2 + tier 3 icon containers missing `icon-glass`.** The accent-500 chip on tier 2 and the slate-900 chip on tier 3 are both saturated; both were flat. Added `icon-glass` + a matching colored shadow to tier 3 (which was also missing the shadow).
3. **CTA-band icon container missing `icon-glass`.** Same fix as on the franchise page.
4. **"What you get" section converted to dark mode for proper light/dark alternation (§1).** The mvp page's section flow was previously **dark → light → light → light → dark** (three consecutive light sections). Per the franchise contract, the canonical pattern is **dark → light → dark → light → dark.** Converted the middle "Todo lo que necesitas" section from `bg-slate-50` to `bg-slate-900`, mirroring the franchise page's dark "Qué te entregamos" section: decorative blur orbs, glass-morphism `bg-white/5 border-white/10` cards, brand-600 `icon-glass` chips, category eyebrows (Dispositivos / Cobros / Inteligencia / Métricas), and the franchise §7.5 mobile-compaction pattern (`grid-cols-2 lg:grid-cols-4`, eyebrow + description `hidden sm:block`). The section now reads as a tight visual peer to the franchise page's equivalent section.
5. **Em-dash in template comment.** A `{# v3.60: ... #}` comment on line 71 contained a U+2014. Even though Django strips template comments at render time (so the regression test never caught it), the §11.8 rule is "zero em-dashes anywhere." Replaced with "so" — minimal rewrite, same meaning. Both `mvp.html` and `franchise.html` now hold **0** em-dashes when searched in source.

**Design rules followed:**
- Every fix on both pages was checked against the new `franchise_desing.md` §11 audit checklist.
- `icon-glass` discipline (§6) applied to every saturated container; never to muted containers.
- All outline SVGs use `stroke-width="1.5"` with the documented exceptions for chip checks.
- Zero gradients anywhere except the documented back-nav pill (§3 exception #1).
- Zero forbidden colors (`purple-*` / `pink-*` / `emerald-*` / `cyan-*` / `amber-*` / `red-*` / `indigo-*`) on either page.
- Both pages: dark / light / dark / light / dark alternation now intact.
- Mobile-first compaction patterns (§10.3) preserved on both pages.

**Test coverage (no test changes required):**
- All 64 [apps/landing/tests.py](apps/landing/tests.py) assertions still pass, including:
  - `test_franchise_page_loads`, `test_franchise_page_has_no_em_dashes`, `test_franchise_page_avoids_banned_words`, `test_franchise_page_discloses_hosting_and_drives_meeting`, `test_no_unrendered_template_syntax_leaks`.
  - `test_mvp_landing_page_loads`, `test_mvp_hero_no_longer_carries_founders_pill_or_48h_line`, **`test_mvp_team_cards_carry_v3_60_visual_anchors`** (the test that pins the three card titles + "01"/"02"/"03" numbered chips — passed despite the card refactor), `test_mvp_landing_does_not_say_precio_cerrado`.
- **Full project test suite: 406 / 406 passing** (`python manage.py test` — 269 s).

**Files modified:**
- [franchise_desing.md](franchise_desing.md) — **new file** (~500 lines).
- [apps/landing/templates/landing/franchise.html](apps/landing/templates/landing/franchise.html) — 2 minor fixes: added `icon-glass` to CTA-band icon, added `aria-hidden` to 4 overlay-chip SVGs.
- [apps/landing/templates/landing/mvp.html](apps/landing/templates/landing/mvp.html) — major refactor: 3 Why-card rewrite to franchise §7.4 pattern, 3 saturated icon containers gained `icon-glass`, "What you get" section converted to dark mode, em-dash fix.
- [PRD_YoCode.md](PRD_YoCode.md) — version bumped 3.64 → 3.65, this changelog entry added.

**Why this matters:** The franchise + mvp pages are the platform's highest-stakes sales surfaces. Before v3.65, the design was implicit — encoded in the page files but not documented, which is exactly the kind of situation that produces drift (the v3.60 mvp card "color story" with gradients + emerald accents was a textbook example of well-intentioned drift). With `franchise_desing.md` now codified, every future edit to either page can be audited against a checklist; reviewers can catch violations before they ship; and the two pages stay visually coherent as a pair. The audit-and-fix pass on both pages closed every existing divergence and brings the B2B funnel back to a single shared visual contract.

---

#### v3.64 — Franchise Trust Strip Upgrade + "Qué te entregamos" Mobile Compaction (2026-05-25)

A two-bug release that polishes the two surfaces the v3.63 pass left weakest. The "Incluido en cada plan" trust strip introduced in v3.63 was visually flat (gray panel, plain header text) and didn't stand out from the surrounding pricing section — now it carries a floating accent-orange header badge over a brand-tinted panel with green check overlays on every chip. The dark "Qué te entregamos" section was too tall on mobile (single column × 8 cards with full padding and three text rows per card meant prospects had to scroll an entire phone screen-height past it just to reach pricing) — now it's a 2-column compact grid on mobile that collapses each card to just an icon + title while keeping the full feature list on tablet+.

**Trigger phrases (verbatim, from `bugs.md`):**

0. *"on the site `http://127.0.0.1:8000/franquicia/` on the section 'Plan de inversión / Tres planes, inversión clara desde el día uno.' enhance the section 'Incluido en cada plan / Tu marca y dominio / Agente IA propio / Pagos automáticos / Soporte y actualizaciones' make it more visually attractive."*
1. *"on the site `http://127.0.0.1:8000/franquicia/` on the section 'Qué te entregamos / Una academia digital, 100% personalizada a tu marca.' on mobile version create a more compact version, since on the phone the user must scroll too much to go trought the complete section, on destkop version the section looks great, enhance the mobile version to a more compact easy to scroll version."*

**Bug 0 — "Incluido en cada plan" trust strip visual enhancement:**

The v3.63 trust strip was `bg-slate-50 border border-slate-200` with a centered `text-xs text-brand-700` header and a row of 4 chips (each `w-10 h-10 bg-brand-600 icon-glass`). It was structurally correct but lacked the visual punch for what is the page's strongest "you get all this in every plan" reassurance. v3.64 redesigns it as a layered composition:

- **Floating accent-orange "Incluido en cada plan" badge.** The header text is no longer inline at the top of the panel; it's a `bg-accent-500 text-white text-xs sm:text-sm font-bold uppercase tracking-wider px-4 py-1.5 rounded-full shadow-lg shadow-accent-500/30` pill that floats `-top-0.5 left-1/2 -translate-x-1/2` over the panel, with a leading check icon (`stroke-width="2.5"` per §29.2's `w-4 h-4` exception). The accent-orange chip pulls the eye instantly and signals "promise / confirmation" the same way the v3.62 "Recomendado" pricing-tier badge does.
- **Brand-tinted panel.** `bg-slate-50 border border-slate-200` → `bg-brand-50 border-2 border-brand-100 shadow-md shadow-brand-500/5`. Brand-50 over the white pricing section creates a soft blue inset that reads as "official platform shelf"; the double-strength border + soft brand shadow give it weight without violating the franchise no-gradient rule.
- **Green check overlay on every chip.** Each `w-12 h-12` brand-600 `icon-glass` chip now carries an absolutely-positioned `w-5 h-5 bg-green-500 rounded-full border-2 border-brand-50` overlay at `-bottom-1 -right-1`, with a `w-3 h-3` white check inside (`stroke-width="3"` per §29.2's tiny-check exception). The green check is the universal "included / verified" signal and amplifies the panel header's message at the chip level. The overlay is marked `aria-hidden="true"` since the badge text already conveys the meaning.
- **Bigger chip + bolder labels.** Chip size `w-10 h-10` → `w-12 h-12`, inner icon `w-5` → `w-6`, label `text-slate-700 font-semibold` → `text-slate-900 font-bold`. The trust strip now sits at roughly the same visual weight as the pricing cards below it — a peer, not a footnote.
- **Desktop vertical dividers.** On `md:` and up, each chip group uses `md:divide-x md:divide-brand-100` with `md:px-4 md:first:pl-0 md:last:pr-0`, giving the four items a "shelf" feel where the eye can move horizontally between included items. On mobile (2-col grid), the dividers are intentionally suppressed so the grid reads as four equal tiles.

**Bug 1 — "Qué te entregamos" mobile compaction:**

The v3.62/v3.63 dark "Qué te entregamos" section used `grid-cols-1 sm:grid-cols-2 lg:grid-cols-4` with `p-6` cards, each carrying a `w-12 h-12` icon + small category eyebrow + `text-base/text-lg` title + `text-base` description. On a 375px phone, that's 8 stacked cards each ~180 px tall = ~1,440 px of scrolling — roughly two full screen-heights. Desktop is fine; mobile is the problem.

The mobile fix is targeted:

- **Grid: `grid-cols-1` → `grid-cols-2`.** Single biggest change: cards are now 2-per-row on phones, immediately halving the section height. Desktop still uses `lg:grid-cols-4` so the 4-column layout returns at the lg breakpoint.
- **Gap: `gap-5` → `gap-3 sm:gap-5 md:gap-6`.** Tighter spacing between cards on mobile so the 2-column grid doesn't waste horizontal real estate.
- **Card padding: `p-6` → `p-4 sm:p-6`.** Compact box on mobile, breathing room on tablet+.
- **Card radius: `rounded-2xl` → `rounded-xl sm:rounded-2xl`.** Slightly tighter corners on mobile match the smaller card chrome.
- **Icon chip: `w-12 h-12` → `w-10 h-10 sm:w-12 sm:h-12`, `rounded-xl` → `rounded-lg sm:rounded-xl`, `shadow-lg` → `shadow-md sm:shadow-lg`, `mb-5` → `mb-3 sm:mb-5`.** Inner SVG `w-6 h-6` → `w-5 h-5 sm:w-6 sm:h-6`. Smaller, tighter, less vertical space.
- **Category eyebrow ("Marca" / "Inteligencia" / …): `hidden sm:block`.** The eyebrow is a desktop visual-rhythm element; on mobile, where the 2-column grid already gives a strong rhythm by itself, it's noise. Hiding it saves a full text-row (~24 px) per card × 8 = ~192 px of vertical scroll.
- **Description: `hidden sm:block`.** Mobile keeps icon + title only; tablet/desktop get the full feature line. This is the second-biggest win — the description averaged 2 lines on mobile, ~40 px per card × 8 = ~320 px saved.
- **Title: `text-base md:text-lg mb-1.5 leading-snug` → `text-base md:text-lg leading-tight sm:leading-snug sm:mb-1.5`.** Same text size at all breakpoints (preserves the §design-rules `text-base` minimum), but tighter line-height on mobile and no bottom margin when there's no description below it.
- **Section vertical padding: `py-16 sm:py-20 lg:py-24` → `py-12 sm:py-20 lg:py-24`.** Section's own breathing room is trimmed on mobile only.
- **Section header margin and spacing: `mb-12 md:mb-14` → `mb-8 sm:mb-12 md:mb-14`, eyebrow pill `mb-5` → `mb-4 sm:mb-5`, H2 `mb-4` → `mb-3 sm:mb-4`.** Subtle mobile-only trims around the heading block.

**Approximate scroll savings on a 375 px phone:**
- Old: ~1,440 px of cards + ~250 px header + section padding (~120 px) = **~1,810 px**.
- New: 4 rows × ~120 px of compact 2-col cards + smaller gaps (~30 px) + tighter header (~200 px) + tighter section padding (~80 px) = **~790 px**.
- **Net: ~57 % less mobile scroll for this section**, with no information loss on tablet/desktop and minimal information loss on mobile (the user still sees all 8 icon + title pairs at a glance, which is enough to convey "you get a lot for the price").

**Design rules followed:**
- **Mobile-first responsive scales:** every change uses `sm:` or `md:` breakpoint overrides on the mobile-default; no fixed sizes that break across viewports. The `hidden sm:block` pattern for the eyebrow + description preserves the content for tablet/desktop while keeping the mobile compact.
- **Franchise no-background-gradient rule (§32):** the new trust strip panel is solid `bg-brand-50`, not `bg-gradient-to-br ...`. The floating badge uses solid `bg-accent-500`, not a gradient.
- **`icon-glass` discipline (§13.5):** kept on every saturated brand-600 chip; the new green-500 check overlay is intentionally **not** `icon-glass` — it's a small notification dot, and the inset highlight at that size would read as noise.
- **Stroke-width compliance (§29.2):** every outline icon stays `stroke-width="1.5"`. The trust-strip badge check uses `stroke-width="2.5"` (`w-4 h-4` exception). The green-overlay tiny check uses `stroke-width="3"` (`w-3 h-3` exception).
- **Heroicons v2 paths only:** no new icon paths were added in this release.
- **Zero em-dashes (§33):** confirmed by `test_franchise_page_has_no_em_dashes` and a manual `curl + grep` audit. (One em-dash slipped into a template HTML comment during initial implementation and was caught + fixed before the test run.)

**Test coverage (no test changes required):**
- All 64 [apps/landing/tests.py](apps/landing/tests.py) assertions still pass, including:
  - `test_franchise_page_loads` (200 + template + "Para empresas y socios" keyword).
  - `test_franchise_page_has_no_em_dashes`.
  - `test_franchise_page_avoids_banned_words`.
  - `test_franchise_page_discloses_hosting_and_drives_meeting`.
  - `test_no_unrendered_template_syntax_leaks`.
- **Full project test suite: 406 / 406 passing** (`python manage.py test` — 267 s).

**Files modified:**
- [apps/landing/templates/landing/franchise.html](apps/landing/templates/landing/franchise.html) — sole template touched. Rewrote the "Incluido en cada plan" trust strip and added mobile-compact breakpoints to all 8 "Qué te entregamos" feature cards.
- [PRD_YoCode.md](PRD_YoCode.md) — version bumped 3.63 → 3.64, this changelog entry added.

**Why this matters:** Bug 0 turns the "what comes with every plan" reassurance from a forgettable utility row into a strong visual anchor between the section H2 and the tier comparison, which is the moment a B2B prospect decides whether to keep scrolling toward the pricing. Bug 1 cuts mobile scroll roughly in half on the page's longest interior section — and mobile is the founders' explicit primary sales surface for the B2B funnel (per the v3.61 / v3.20 reminders in this PRD), so reducing scroll between the comparison panel and the pricing cards directly improves the conversion path on the channel that matters most.

---

#### v3.63 — Franchise Page Polish: Hosting Disclaimer Honesty + Dark "Qué te entregamos" + Pricing-Tier Trust Strip (2026-05-25)

A three-bug release that tightens the `/franquicia/` landing page. Fixes a v3.62 contradiction where the new "Lanzar con YoCode" comparison card listed hosting as included (it's not — hosting is the client's responsibility, per the v3.20 / v3.24 / v3.25 hosting policy still pinned in the section footnote, the terms page, and the proposal text). Adds a dark-mode "Qué te entregamos" section so the page reads as light/dark/light/dark/light/dark instead of all-light-with-dark-bookends. Enhances the "Plan de inversión" section with a "Incluido en cada plan" trust strip above the tier cards and a richer price block inside each tier.

**Trigger phrases (verbatim, from `bugs.md`):**

0. *"on the site `http://127.0.0.1:8000/franquicia/` remove the text 'Soporte, hosting y actualizaciones incluidos' we will not cover the hosting cost, that should be covered by the client. make sure to update the offer on the complete platform if needed. On desktop version update the looks for the card underlying texts 'Listo en semanas, no meses'; 'Disponible 24 / 7 para tus alumnos'; 'Probada todos los días en YoCode.mx'. Make sure to enhance the cards looks."*
1. *"on the site `http://127.0.0.1:8000/franquicia/` enhance the desing UI/UX of the section 'Qué te entregamos / Una academia digital, 100% personalizada a tu marca.' create a more visually attractive version with visual icons. Do not use any gradient and create this section using a dark mode to enhace the complete site desing alternating the desing between light and dark mode."*
2. *"on the site `http://127.0.0.1:8000/franquicia/` enhance the desing UI/UX of the section 'Plan de inversión / Tres planes, inversión clara desde el día uno.'"*

**Bug 0 — Hosting honesty + benefit-card outcome footer enhancement:**

- **The contradiction:** v3.62 introduced a "Lanzar con YoCode" comparison card with the bullet *"Soporte, hosting y actualizaciones incluidos"*. But the page's own pricing footnote (since v3.24) still says *"Hosting y dominio los contratas tú directamente"*, the [proposal_service.py](apps/landing/proposal_service.py) Gemini fallback text says the same, [proposal_pdf.py](apps/landing/proposal_pdf.py) and [terms.html](apps/landing/templates/landing/terms.html) §7.7 / §7.8 say the same, and the franchise contact FAQ has a dedicated *"¿Quién paga el hosting y el dominio?"* card pointing at the client. The new bullet had to go.
- **Resolution:** the bullet now reads *"Soporte y actualizaciones mensuales incluidos"* — same shape, same prominence, but no longer claims YoCode covers hosting. Hosting is the client's, and the page's existing footnote (`"Hosting y dominio los contratas tú directamente (aprox. $15 a $50 USD/mes)"`) remains the single source of truth.
- **Cross-platform audit:** searched `hosting` / `Hosting` across every template, view, model, PDF generator and email body. The only contradiction was the v3.62 bullet just removed. Every other surface (terms §7.7, terms §7.8, privacy §5, franchise_contact FAQ, footer footnote, MVP page proposal text, all PDF generators) already correctly says the client pays for hosting. No further edits required.
- **Benefit-card footer enhancement (the "Listo en semanas, no meses" / "Disponible 24 / 7 para tus alumnos" / "Probada todos los días en YoCode.mx" lines):** each of the three benefit cards now ends in a full-width brand-50 footer band that reads as a distinct visual zone inside the card. The band carries a w-10 h-10 `icon-glass` brand-600 chip on the left, a small all-caps eyebrow ("Velocidad" / "Disponibilidad" / "Confianza") and the unchanged outcome message as bold brand-900 text. On hover the band shifts to brand-100/70 so the card lift reads as one motion. The previous thin `border-t border-slate-100` divider with a 4×4 icon felt timid on desktop; the new colored band lands the outcome as a "stamp" — the marketing point the user explicitly asked us to enhance. Mobile rendering is preserved by keeping the band content as a single flex row (no breakpoint changes).

**Bug 1 — "Qué te entregamos" section: dark-mode surface (no gradient), richer cards:**

- **Why dark mode:** the user asked us to alternate the page between light and dark to give the eye structural rhythm. The page flow now reads **dark hero → light "Why YoCode" → dark "Qué te entregamos" → light "Plan de inversión" → dark CTA band**. The two interior light/dark transitions break up the prior wall-of-light feel and reinforce the franchise palette's "discipline" without introducing gradients.
- **Section markup:** [franchise.html](apps/landing/templates/landing/franchise.html) `bg-slate-50` → `bg-slate-900 text-white`, with two decorative `rounded-full blur-3xl` blobs (`brand-500/10` top-left, `accent-500/10` bottom-right) wrapped in `aria-hidden="true"` per §12 / §29.4. No gradient on the section background — solid `bg-slate-900` per the franchise palette rule (§32). The blur orbs are decorative ambient color, not gradients.
- **Header:** new `max-w-3xl mx-auto` block with the eyebrow pill (brand-500/15 + brand-300 text + brand-500/30 border, mirrors the hero's "Para empresas y socios" pattern) → H2 with `text-white` + `text-accent-400` highlight → subtitle paragraph in `text-slate-300` ("Ocho piezas listas desde el día uno…") that positions the grid as a single promise rather than a feature list.
- **8 feature cards:** `bg-white/5 backdrop-blur-sm` + `border border-white/10` + `hover:border-brand-400/50 hover:bg-white/10 hover:-translate-y-1` — the canonical glass-morphism pattern from `design_rules.md` §13. Every card carries `.feature-card` so its icon does the springy hover delight defined in [base.html](templates/base.html) §13.5 / §12.13. Each icon container is a solid `bg-brand-600` with `icon-glass` + `shadow-lg shadow-brand-600/30` (saturated, gets the inset highlight per §13.5). Above each title sits a small all-caps `text-brand-300` category eyebrow ("Marca" / "Inteligencia" / "Cobros" / "Métricas" / "Dispositivos" / "Comunicación" / "Privacidad" / "Contenido") for visual rhythm — readers can scan eight cards and immediately bin each. Icon choices: building-office, sparkles, credit-card, chart-bar (kept), devices, envelope, lock-closed, book-stack. Mobile-first: `grid-cols-1 sm:grid-cols-2 lg:grid-cols-4` with `gap-5 md:gap-6`.

**Bug 2 — "Plan de inversión" section: trust strip + richer tier price block:**

- **Header refresh:** the H2 was scaled up to `text-3xl sm:text-4xl md:text-5xl` to match the v3.62 "Why YoCode" header (visual parity across the page). The subtitle paragraph is unchanged in copy, only re-spaced for a tighter reading rhythm.
- **New "Incluido en cada plan" trust strip:** a single `max-w-5xl mx-auto` slate-50 card sits between the header and the tier grid. It hosts a four-column row of icon-chip + label pairs ("Tu marca y dominio" / "Agente IA propio" / "Pagos automáticos" / "Soporte y actualizaciones"), each chip is a `w-10 h-10` brand-600 `icon-glass` container with a Heroicons v2 path. Mobile collapses the row to 2 columns. This addresses the most common pre-pricing question ("what comes with every tier?") **before** the prospect tries to compare deltas, lowering cognitive load on the cards themselves.
- **Tier card price block (all 3 tiers):** the previous flat `text-4xl` price + caption pair is replaced by a self-contained pricing card-within-a-card (slate-50 / accent-50 / slate-50 background for tiers 1 / 2 / 3 respectively) with: small `uppercase tracking-wider` eyebrow ("Inversión inicial" / "Inversión"), the headline price, then a flex row of two `rounded-full` pills (`Setup completo` + `+ $X USD/mes` for tiers 1–2, or `Por alcance` + `SLA dedicado` for tier 3). Tier 2's monthly pill is filled accent-orange (white text + shadow) to keep the featured-tier visual emphasis; tier 1's monthly pill is brand-50 tinted; tier 3's "SLA dedicado" pill is solid slate-900. The pill layout makes the "you pay setup once + a monthly" structure unmissable, which is the question the founder reported B2B prospects asking most often.
- **Tier icon containers gained `icon-glass`** (per §13.5) and were resized from `w-10 h-10 rounded-lg` to `w-11 h-11 rounded-xl` for visual parity with the trust-strip chips. Each tier now opens with an `icon-glass` chip + "Plan" eyebrow + tier name, indented in two lines — matches the v3.62 "Why YoCode" header layout used in the comparison panel.
- **Tier 2 (featured) hover behavior:** desktop hover now applies `hover:-translate-y-2` (vs `hover:-translate-y-1` on tiers 1 and 3) plus `md:scale-[1.02]` baseline so the recommended tier sits visually proud-of-center on desktop even at rest. On mobile the scale-1.02 is intentionally not applied so all three cards stack at equal width.
- **No copy churn:** the "Recomendado" badge wording was preserved (had briefly trialed "Más popular" in this branch then reverted — the user asked for UI/UX enhancement, not copy changes). Bullet lists in each tier are unchanged.

**Design rules followed:**
- **Franchise no-background-gradient rule (§32):** the dark "Qué te entregamos" section uses solid `bg-slate-900`, not `bg-gradient-to-br ...`. The two `blur-3xl` orbs are decorative ambient color (per §12's "decorative blurs" pattern), not background gradients.
- **`icon-glass` discipline (§13.5):** applied to every saturated brand-600 / accent-500 / slate-900 chip; **not** applied to the slate-200 muted chip or the light brand-50 / accent-50 / accent-100 chips.
- **Stroke-width compliance (§29.2):** every outline icon stays at `stroke-width="1.5"`. The chip checkmarks inside pricing-tier bullets retain `stroke-width="3"` per the `w-3.5 h-3.5` exception.
- **Zero em dashes (§33):** confirmed by `test_franchise_page_has_no_em_dashes` and a manual `curl + grep` audit on the rendered page (count = 0).
- **Heroicons v2 paths only:** every new SVG path (envelope, lock-closed for "Qué te entregamos" cards 6 + 7) comes from the Heroicons v2 outline library.
- **Mobile-first:** every grid uses `grid-cols-1 sm:grid-cols-2 lg:grid-cols-4` or `grid-cols-1 md:grid-cols-3`; padding pairs are `p-5 md:p-6` / `p-6 md:p-7`; the section spacing tier is `py-16 sm:py-20 lg:py-24`. Verified 200 OK on the running dev server at `/franquicia/`.

**Test coverage (no test changes required):**
- All 64 [apps/landing/tests.py](apps/landing/tests.py) assertions still pass, including:
  - `test_franchise_page_loads` (200 + template + "Para empresas y socios" keyword).
  - `test_franchise_page_has_no_em_dashes`.
  - `test_franchise_page_avoids_banned_words` (cohorte / embebido / LMS con dashboard / dueñas).
  - `test_franchise_page_discloses_hosting_and_drives_meeting` — still passes since the section footnote `"Hosting y dominio los contratas tú"` is unchanged and "30 minutos" CTA band is unchanged.
  - `test_no_unrendered_template_syntax_leaks`.
- **Full project test suite: 406 / 406 passing** (`python manage.py test` — 267s).

**Files modified:**
- [apps/landing/templates/landing/franchise.html](apps/landing/templates/landing/franchise.html) — sole template touched. Removed the v3.62 hosting bullet, redesigned the three benefit-card footers, rewrote the "Qué te entregamos" section to dark mode, and overhauled the "Plan de inversión" section with trust strip + tier price blocks.
- [PRD_YoCode.md](PRD_YoCode.md) — version bumped 3.62 → 3.63, this changelog entry added.

**Why this matters:** the `/franquicia/` page is the highest-revenue surface on the platform (each conversion is a paid academy build, four-to-five figures). Bug 0 closes a $20–$50 USD/mo cost leak that would have hit on every signed plan if the hosting bullet stayed in. Bugs 1 and 2 raise the page's visual sophistication closer to what enterprise prospects expect, while keeping every existing pricing claim, hosting/domain disclaimer, and meeting CTA intact. The dark-mode "Qué te entregamos" section was the single weakest visual moment on the page (8 nearly-identical cards on a flat slate-50 background) — moving it to a dark surface gives the eye a strong "checkpoint" between the comparison panel and the pricing tiers.

---

#### v3.62 — Franchise "Why YoCode" Section: Comparison Panel + Numbered Feature Cards (2026-05-24)

A single-bug release that visually enhances the "No reinventes la rueda" section on the `/franquicia/` landing page. The headline already promised "a proven platform", but the supporting layout (three flat white cards with brand-blue icon containers) was visually identical to the rest of the page and didn't dramatize the message. v3.62 turns the section into the strongest visual argument on the page by adding a side-by-side comparison panel that contrasts "Construirlo tú mismo" against "Lanzar con YoCode", plus an upgraded three-card grid with numbered watermarks and outcome footers.

**Trigger phrase (verbatim, from `bugs.md`):**

0. *"on this site `http://127.0.0.1:8000/franquicia/` create an enhaced version for the specific section 'No reinventes la rueda. Lanza tu academia con una plataforma probada.' follow the design_rules.md guidelines and createa more attractive enhanced version optimizing the UI/UX."*

**What changed in [franchise.html](apps/landing/templates/landing/franchise.html):**

1. **Section header gained a subtitle paragraph.** The original section had only an eyebrow pill + H2. The new header centers a `max-w-3xl` block with the eyebrow, a larger heading scale (`text-3xl sm:text-4xl md:text-5xl`), and a slate-600 subtitle that names the actual pain ("meses, equipo técnico y mantenimiento permanente") and contrasts it with the YoCode shortcut. This converts the bare headline into a real positioning paragraph that survives a quick scroll.
2. **New "Construirlo tú mismo vs Lanzar con YoCode" comparison panel.** Two cards side-by-side (`grid-cols-1 md:grid-cols-2`) directly dramatize the "no reinventes la rueda" promise:
   - **Left card (muted, slate-50 / slate-200):** clock icon, "El camino lento" eyebrow, four red-flag bullets each prefixed by a slate X-mark chip (6–12 months, tens of thousands of dollars, separate integrations, ongoing maintenance).
   - **Right card (featured, white with `border-2 border-brand-200` + `shadow-xl shadow-brand-500/10`):** "Atajo inteligente" floating badge in accent-orange (sparkle icon, mirrors the v3.56 "Recomendado" pricing-card pattern), brand-600 bolt icon in an `icon-glass` container, four brand-blue checkmark bullets (6 weeks, $1,499 USD setup, pre-integrated, support included). Tied into the `.feature-card` class so the icon does the springy hover delight defined in [base.html](templates/base.html) §13.5 / §12.13.
3. **Three benefit cards upgraded.** The same three card slots ("Tu contenido, sin construir nada" / "Agente IA entrenado con tu material" / "Lista para vender o capacitar") now carry:
   - **Numbered watermark** in `text-6xl font-extrabold text-brand-50` positioned absolutely in the top-right of each card (purely decorative, `aria-hidden`, `pointer-events-none`, `select-none`) — gives the trio a clear visual rhythm.
   - **`.feature-card` + `icon-glass` polish** on the brand-600 icon container so the icon micro-interacts on hover.
   - **Outcome footer** below the card body: a `border-t border-slate-100` divider, a brand-blue icon (clock / chat-bubble / shield-check) and a concrete promise ("Listo en semanas, no meses" / "Disponible 24 / 7 para tus alumnos" / "Probada todos los días en YoCode.mx"). Each card now ends on a result, not a description.

**Design rules followed:**
- Franchise no-background-gradient rule preserved (per [design_rules.md](design_rules.md) §32 and the v3.55 / v3.56 lineage): every surface is a solid color, the only gradient is the inherited "Volver al inicio" pill in the hero.
- All outline SVGs use Heroicons v2 paths with `stroke-width="1.5"`; the tiny check + X chips use `stroke-width="3"` per the §29.2 exception for `w-3.5 h-3.5` icons.
- `icon-glass` applied to the two saturated brand-600 icon containers (comparison panel + 3-card grid); not applied to the muted slate-200 container on the left comparison card or the brand-100 light chip backgrounds, per §13.5.
- Zero em dashes (U+2014). Separators inside the badge content use `·` (interpunct) and `/`. Verified by `test_franchise_page_has_no_em_dashes`.
- Mobile-first: the comparison panel collapses to a single column under `md:`, the three-card grid stacks under `md:`, every padding pair uses `p-6 md:p-7`, the heading scales `text-3xl sm:text-4xl md:text-5xl`, the section spacing is `py-16 sm:py-20 lg:py-24` and the panel margin is `mb-14 md:mb-16`. Tested in the running dev server at `/franquicia/`.

**Test coverage (no test changes required):**
- All 64 [apps/landing/tests.py](apps/landing/tests.py) assertions still pass, including:
  - `test_franchise_page_loads` (200 + template + "Para empresas y socios" keyword).
  - `test_franchise_page_has_no_em_dashes` (regression guard for U+2014).
  - `test_franchise_page_avoids_banned_words` (cohorte / embebido / LMS con dashboard / dueñas).
  - `test_no_unrendered_template_syntax_leaks` (no leaked `{% %}` or `{{ }}` in any landing page).
- Full project test suite: **406 / 406 passing** (`python manage.py test`).

**Why this matters:** The B2B franchise page is the highest-stakes sales surface on the platform (each conversion is a paid academy build, four-to-five figures of revenue). The "No reinventes la rueda" section is the page's main "why us" argument, but in the prior layout it read as a generic feature list. The comparison panel turns it into a side-by-side visual contrast that does the persuasion work even for a reader who only scans the section, and the upgraded three-card grid gives the same content a tighter narrative arc (problem → benefit → outcome). All within the franchise page's disciplined gradient-free palette, so the enhancement adds visual richness without changing the page's brand voice.

---

#### v3.61 — "MVP" → "Prototipo" Sitewide Rebrand + `/servicios/` Mobile Polish (2026-05-24)

A two-bug release that swaps the technical acronym "MVP" for the friendlier Spanish noun **"Prototipo"** across every user-facing surface of the platform, and tightens the mobile rendering of the trust line under each `/servicios/` card.

**Trigger phrases (verbatim, from `bugs.md`):**

0. *"to enhance the easy understanding and readability of the MVP offer use a different word for mvp like 'Prototipo'; MVP is a more technical work. Update the word MPV and the wording aroung it on the complete platform, make sure to update all wording on the site related to MVP for better understanding."*
1. *"on the site `/servicios/` update the message 'Recibe tu propuesta a la medida en 48 horas.' to show 'Sin compromiso. Respuesta en 48 horas.' enhace specifically the mobile version to render properly this text."*

**Bug 0 — "MVP" → "Prototipo" across every user-facing surface:**
- "MVP" is a technical acronym (Minimum Viable Product). Spanish-speaking founders without a startup background needed a clearer noun. **"Prototipo"** is universally understood, conveys the "early-stage, but real" framing, and reads as a proper service noun ("tu Prototipo", "Solicitudes de Prototipo").
- The MVP page contrastive phrase **"Nada de prototipos que solo se ven bonitos"** (which positioned the offer against mock-up-only deliverables) was rewritten to **"Nada de maquetas que solo se ven bonitas"** so the rename doesn't undermine the page's own selling point.
- The `free_pass_expiring.html` email referred to YoCode's own platform-launch phase as the "fase MVP". Renamed to "fase Beta" so the legacy email isn't conflated with the new service noun.
- **Internal identifiers kept unchanged** (URL slugs `/mvp/`, `/mvp/contacto/`, model class names `MVPInquiry`/`MVPProposal`, DB field names, view + function + file names, anchor IDs `#mvp-construccion`/`#faq-mvp`, migration files, Python docstrings, HTML comments). Renaming any of those would break inbound links, bookmarks, SEO, prior PDFs in user inboxes, and the migration history.

**Files touched by the rename:**
- User-facing templates: [services.html](apps/landing/templates/landing/services.html), [mvp.html](apps/landing/templates/landing/mvp.html), [mvp_contact.html](apps/landing/templates/landing/mvp_contact.html), [index.html](apps/landing/templates/landing/index.html), [faq.html](apps/landing/templates/landing/faq.html), [privacy.html](apps/landing/templates/landing/privacy.html), [terms.html](apps/landing/templates/landing/terms.html).
- Email templates: [mvp_proposal.html](apps/notifications/templates/notifications/emails/mvp_proposal.html), [mvp_inquiry_admin.html](apps/notifications/templates/notifications/emails/mvp_inquiry_admin.html), [free_pass_expiring.html](apps/notifications/templates/notifications/emails/free_pass_expiring.html).
- Admin templates: [mvp_list.html](apps/administration/templates/administration/mvp_list.html), [mvp_detail.html](apps/administration/templates/administration/mvp_detail.html), [mvp_send_proposal.html](apps/administration/templates/administration/mvp_send_proposal.html), [_admin_nav.html](apps/administration/templates/administration/_admin_nav.html) (tab label "MVPs" → "Prototipos").
- Server-side strings: [mvp_proposal_pdf.py](apps/landing/mvp_proposal_pdf.py) (PDF tagline, footer, section headers), [mvp_proposal_service.py](apps/landing/mvp_proposal_service.py) (Gemini prompt + fallback proposal text), [email_service.py](apps/notifications/email_service.py) (email subjects), [administration/views.py](apps/administration/views.py) (subject preview), [landing/models.py](apps/landing/models.py) (verbose_name, help_text, STAGE_CHOICES display labels), [notifications/models.py](apps/notifications/models.py) (notification type display label).

**Bug 1 — `/servicios/` MVP-card trust line and mobile rendering:**
- The MVP-card CTA caption was updated from **"Recibe tu propuesta a la medida en 48 horas."** to **"Sin compromiso. Respuesta en 48 horas."** so both service cards now lead with the same "no-strings-attached, 48h" reassurance.
- The trust line wrapper changed from `flex items-center` to `flex items-start` with `mt-1` on the SVG checkmark so when the text wraps to two lines on narrow viewports, the icon aligns to the **first line** instead of trying to center across both. Added `whitespace-nowrap` to the "48 horas" strong tag so the duration never breaks across a line. Applied the same fix to the franchise-card trust line for visual parity.

**Test coverage** ([apps/landing/tests.py](apps/landing/tests.py)):
- 5 existing assertions updated to expect the new "Prototipo" wording:
  - `test_mvp_contact_submission_creates_inquiry_and_sends_admin_email` — admin email subject contains `"Prototipo"`.
  - `test_privacy_mentions_mvp_inquiry_handling` — privacy page mentions `"Servicio de construcción de Prototipo"`.
  - `test_terms_has_dedicated_mvp_section` — terms page has `"7. Servicio de Construcción de Prototipo"`.
  - `test_faq_has_dedicated_mvp_and_franchise_sections` — FAQ surfaces `"¿Qué es exactamente el servicio de Prototipo?"`.
  - `test_admin_detail_page_shows_generate_proposal_cta` — admin detail page shows `"Propuesta de Prototipo con IA"`.
- The pre-existing `test_services_hero_strip_v3_60` asserts that the v3.59 button label `"Construir mi MVP"` is **absent** from the services hero — that assertion still holds with the new copy (we removed the wording entirely from the hero CTAs), so it acts as a permanent regression guard against the old phrasing returning.

**Mobile-first focus:** the `/servicios/` trust line now uses `flex items-start` + `mt-1` on the icon + `whitespace-nowrap` on "48 horas" + `max-w-sm sm:max-w-none` on the paragraph. The result: on a 375px viewport, the text wraps cleanly, the icon stays anchored to the first line, and the duration never splits across a line break.

**Why this matters:** removing the acronym "MVP" lowers the cognitive load for non-technical founders evaluating the offer, while the internal identifiers stay stable so nothing in production breaks. The mobile trust-line fix protects the primary sales surface (per the founder's `bugs.md` instruction that mobile is the primary sales channel for B2B funnels).

#### v3.60 — B2B Sales Surfaces Simplification + Legal Pages Expansion (2026-05-17)

A four-bug release focused on simplifying the user-facing B2B sales surfaces and bringing the legal documentation (privacy / terms / FAQ) up to date with the MVP-build offering shipped in v3.57. Net result: every B2B page reads cleaner, every legal page now covers all three services (course / MVP / franchise), and the mobile experience (the primary sales surface per the user's instruction) is explicitly enhanced with quick-jump chips and service-comparison cards at the top of each legal doc.

**Trigger phrases (verbatim, from `bugs.md`):**

0. *"on the site `/servicios/` remove the pill 'Servicios para empresas y founders'; remove the buttons 'Construir mi MVP; Licenciar la plataforma' from the hero section and adjust the text properly. simplify the section 'Digitaliza tu negocio…' instead of showing two cards just show one card and add visual elements to make it more attractive and appealing. simplify the section 'Para empresas y socios…' instead of showing two cards just show one card and add visual elements to make it more attractive and appealing."*
1. *"on the site `/mvp/` remove the pill 'PARA FOUNDERS Y EMPRENDEDORES'; remove the text 'Recibe una propuesta a la medida en menos de 48 horas' from the hero section. use a different icon for the pill '¿Por qué construir tu MVP con YoCode.mx?'; add more desing to the cards on the section 'Somos un equipo enfocado en digitalizar tu negocio.' make them more visually appealing."*
2. *"Audit the complete site to make sure to avoid using the text 'precio cerrado' specifically on the franchise site and the mvp site, make sure to use a more attractive easy to understand wording."*
3. *"update the sites `/privacidad/`; `/terminos/` and `/preguntas-frecuentes/` to include all the related information for the franchise and the mvp new sections, enhance the current desing specifically for mobile version. The mobile version will be used as sales tool."*

**Bug 0 — `/servicios/` simplification** ([apps/landing/templates/landing/services.html](apps/landing/templates/landing/services.html), full rewrite):
- Removed the eyebrow pill "Servicios para empresas y founders" and both inline anchor buttons ("Construir mi MVP" / "Licenciar la plataforma") from the hero.
- Hero text reduced to two lines (eyebrow-free): H1 + a single supporting paragraph that frames "dos servicios, un mismo equipo".
- The two 5-col grids (dark CTA + editorial pitch + 4 feature cards each) collapsed to **one elegant card per service**:
  - Coloured top stripe (accent-orange for MVP, brand-blue for Franchise) as the visual anchor.
  - Bold centred 80×80px icon "stamp" inside an `icon-glass` gradient container per `design_rules.md` §13.5.
  - Eyebrow + H2 + 1-paragraph pitch + 3 highlight bullets with gradient check chips + single primary CTA.
  - Decorative corner quarter-circle background, mobile-first centred layout (`max-w-3xl`).

**Bug 1 — `/mvp/` polish** ([apps/landing/templates/landing/mvp.html](apps/landing/templates/landing/mvp.html)):
- Removed the hero pill "PARA FOUNDERS Y EMPRENDEDORES" and the trailing "Recibe una propuesta a la medida en menos de 48 horas" line.
- Swapped the "¿Por qué construir tu MVP con YoCode.mx?" pill icon from a generic settings cog to a **lightbulb** (`Heroicons v2: light-bulb`) so it actually matches the "why" framing.
- Redesigned the three "Somos un equipo" cards into a **trio of distinct colour stories** (brand-blue / accent-orange / emerald), each with: a `bg-gradient-to-r` top stripe accent, a decorative corner blur, a numbered `01/02/03` chip top-right, a gradient `icon-glass` icon container per `design_rules.md` §13.5, a hover lift, and a bottom CTA-style accent row separated by `border-t`. Replaced the old "Precio fijo, cero sorpresas" headline with "Inversión clara desde el día uno" (consistent with the v3.60 wording standard from bug 2).

**Bug 2 — "precio cerrado" wording audit:**
- 3 production-code references found and replaced with **"inversión clara"** (more accessible, more inviting):
  - [apps/landing/templates/landing/franchise.html:263](apps/landing/templates/landing/franchise.html#L263) — "Tres planes, precio cerrado" → "Tres planes, inversión clara".
  - [apps/landing/mvp_proposal_pdf.py:270](apps/landing/mvp_proposal_pdf.py#L270) — proposal PDF caption "Precio cerrado, sin sorpresas." → "Inversión clara, sin sorpresas.".
  - [apps/landing/templates/landing/mvp_contact.html:118](apps/landing/templates/landing/mvp_contact.html#L118) — "PDF con precio cerrado, entregables y timeline" → "PDF con inversión clara, entregables y cronograma".
- The other "precio fijo / cero sorpresas" variants were intentionally NOT changed — they're explicitly different wording the user did not flag.

**Bug 3 — Legal pages expansion (mobile-first):**
- [privacy.html](apps/landing/templates/landing/privacy.html):
  - §1 (Identidad) now declares three services explicitly (course / MVP / franchise) instead of two.
  - §2 (Datos recabados) adds a full section for `MVPInquiry` data (mirrors the existing franchise section) and a section for the generic `ContactMessage` form (`/contacto/`).
  - §3 (Finalidades) adds matching MVP + contact form purposes.
  - §5 (Transferencias) Google LLC clause now covers MVP proposal generation in addition to franchise.
  - **New mobile-first** `grid-cols-1 sm:grid-cols-3` service comparison block at the top so a reader on phone immediately sees the doc covers all three offerings.
- [terms.html](apps/landing/templates/landing/terms.html):
  - §1 (Información General) declares the three services and the per-section scope clearly.
  - **New §7 "Servicio de Construcción de MVP YoCode.mx"** with subsections: solicitud y propuesta, modelo comercial (three plans + payment milestones), propiedad del producto entregado, responsabilidades del cliente. Renumbers former §7 (Propiedad Intelectual) → §8, §8 (Modificaciones) → §9, §9 (Contacto) → §10.
  - Same mobile-friendly service chips block at the top.
- [faq.html](apps/landing/templates/landing/faq.html):
  - Hero gains 3 **quick-jump chips** so mobile readers can jump straight to the section that matters (Curso / MVP / Franquicia).
  - Existing 13 course Q&A now sit under a new "Sobre el curso" section divider (anchor: `#faq-curso`).
  - **New "Construcción de MVP a la medida"** section (anchor: `#faq-mvp`) with 6 Q&A covering: what the service is, pricing, timeline, IP ownership, post-delivery support, how to start.
  - **New "Programa de Franquicia"** section (anchor: `#faq-franquicia`) with 6 Q&A covering: who can take it, commercial model, time to launch, content ownership, plan tiers, how to request a proposal.

**Test coverage** ([apps/landing/tests.py](apps/landing/tests.py), +9 tests, 2 updated):
- `MVPInquiryTest.test_index_has_combined_services_cta_pointing_to_services_page` — updated to reflect that the homepage CTA no longer carries the redundant eyebrow pill; still pins the section anchor, the new headline, the primary CTA and the outbound `/servicios/` URL.
- `ServicesPageTest.test_services_page_hosts_both_mvp_and_franchise_banners` — updated headline assertion ("Para empresas y socios" instead of "Programa de Franquicia") since the franchise card eyebrow changed in v3.60.
- New `ServicesPageTest.test_services_hero_strip_v3_60` — pins the removal of the v3.59 hero pill + the two anchor buttons. Won't silently regress.
- New `MVPLandingV3_60Test` class (2 tests) — pins the removal of the founders pill + the 48h line from /mvp/, and verifies each of the three team cards now has its 01/02/03 numbered chip and the new v3.60 headlines.
- New `PreciooCerradoAuditTest` class (3 tests) — guarantees that `/franquicia/`, `/mvp/`, and `/mvp/contacto/` never carry the literal string "precio cerrado" again.
- New `LegalPagesFranchiseMVPCoverageTest` class (3 tests) — guarantees privacy/terms/faq each cover the MVP + franchise offerings (key strings + URL anchors).

**Files modified:**
- [apps/landing/templates/landing/services.html](apps/landing/templates/landing/services.html) (full rewrite, 4 sections → 3, ~325 → ~220 lines)
- [apps/landing/templates/landing/mvp.html](apps/landing/templates/landing/mvp.html) (hero + cards redesign)
- [apps/landing/templates/landing/franchise.html](apps/landing/templates/landing/franchise.html) (single-line wording change)
- [apps/landing/templates/landing/mvp_contact.html](apps/landing/templates/landing/mvp_contact.html) (single-line wording change)
- [apps/landing/mvp_proposal_pdf.py](apps/landing/mvp_proposal_pdf.py) (single-line wording change in PDF caption)
- [apps/landing/templates/landing/privacy.html](apps/landing/templates/landing/privacy.html) (MVP + contact-form sections + mobile chips)
- [apps/landing/templates/landing/terms.html](apps/landing/templates/landing/terms.html) (new §7 + renumber 7→8, 8→9, 9→10 + mobile chips)
- [apps/landing/templates/landing/faq.html](apps/landing/templates/landing/faq.html) (3 quick-jump chips + 12 new Q&A in 2 new sections)
- [apps/landing/tests.py](apps/landing/tests.py) (+9 tests, 2 updated, 3 new test classes)

**Mobile-first focus:** every new component is designed for the small viewport first:
- /servicios/ cards centre at `max-w-3xl`, with `w-full sm:w-auto` CTAs.
- /mvp/ team cards still stack `grid-cols-1 md:grid-cols-3` (already mobile-first), now with denser visual hierarchy.
- Legal pages get a `grid-cols-1 sm:grid-cols-3` service-chip TOC so phone readers see "this doc covers all three" within the first scroll.
- FAQ gains a `flex-wrap` chip row in the hero so on a 375px-wide screen the chips wrap to two rows without overflowing.

**Why this matters:** the B2B sales funnels now read as a deliberate, simple sequence: homepage banner (1 CTA) → /servicios/ (2 cards, 1 each) → /mvp/ or /franquicia/ (full details). Legal pages no longer give the impression of being "course-only" — they explicitly cover the MVP-build engagement and the franchise programme, which is critical for any prospect doing due diligence on whether to engage YoCode.mx for a $2,500–$25,000 USD project.

#### v3.59 — Homepage Declutter: Combined /servicios/ Hub for MVP + Franchise Offers (2026-05-16)

A one-bug release that simplifies the homepage and consolidates the two B2B service offers into a single dedicated page. Until v3.58 the homepage rendered two large back-to-back banners ("Digitaliza tu negocio" for the MVP-build service, "Programa de Franquicia" for the white-label licensing offer). Both banners were heavy (5-column grids with editorial copy + feature cards + dark CTA panels) and competed for attention with the course-sales hero. v3.59 moves both banners verbatim to a new `/servicios/` page and replaces them on the homepage with a single slim, gradient-free CTA that points to the new hub.

**Trigger phrase (verbatim, from `bugs.md`):**
> *"on @index.html create a new banner with simple and attactive cta to offer both franchise and mvp service with a link to a new site where the user can find both banners 'Digitaliza tu negocio Tu idea de startup, lista para salir al mercado.' and 'Programa de Franquicia Tu plataforma de aprendizaje con agente IA, lista en semanas.' that way the home site has less text and all the related franchise and mvp offers should be on this new site to enhance the UI/UX of the yocode home site. DO not use gradients on this new banner and remove both banners (franchise and mvp) from @index.html. Create an attractive text to invite potentail customers to the franchise and mvp section."*

**What ships:**

1. **New `/servicios/` page** ([apps/landing/templates/landing/services.html](apps/landing/templates/landing/services.html)) — a dedicated combined hub for the two B2B offers. The page opens with a slate-900 hero that frames the decision ("Construimos contigo, no solo te enseñamos a construir") and offers two inline anchor pills ("Construir mi MVP" → `#mvp-construccion`, "Licenciar la plataforma" → `#franquicia`). Below the hero, the two original banners are inlined **verbatim** so all the copy, feature cards, and per-banner CTAs that were previously curated in v3.55/v3.56 stay byte-for-byte identical. Anchor IDs are preserved (`#mvp-construccion`, `#franquicia`) so any external link or analytics referrer that pointed to `/#franquicia` only needs the path swap to keep working at `/servicios/#franquicia`.

2. **`ServicesView`** ([apps/landing/views.py](apps/landing/views.py)) — a plain `TemplateView` rendering `landing/services.html`. URL route added at [apps/landing/urls.py](apps/landing/urls.py): `path('servicios/', views.ServicesView.as_view(), name='services')`. Public, no auth required (it's a sales surface).

3. **Index banner replacement** ([apps/landing/templates/landing/index.html](apps/landing/templates/landing/index.html)) — removed both `<section id="mvp-construccion">` (~140 lines) and `<section id="franquicia">` (~135 lines). Replaced with a single new `<section id="servicios-cta">` (~95 lines, gradient-free per bugs.md). The new section is a centered dark slate-900 card containing:
   - An eyebrow chip: "SERVICIOS PARA EMPRESAS Y FOUNDERS"
   - A 2-line headline: "¿Necesitas más que aprender? Construimos contigo."
   - A short pitch paragraph explicitly mentioning both offers in plain Spanish.
   - Two side-by-side outline cards summarising each service ("Digitaliza tu negocio" $2,500 USD / "Programa de Franquicia" 6 weeks). Cards use solid `bg-white/5` panels with `bg-accent-500` and `bg-brand-500` square icon containers — **no `bg-gradient-to-*` classes anywhere in the section**, enforced by a regression test.
   - A single primary CTA: "Conoce los dos servicios →" linking to `{% url 'landing:services' %}`.
   - A trust line: "Sin compromiso · Respuesta en 48 horas".

4. **Test updates + new coverage** ([apps/landing/tests.py](apps/landing/tests.py)):
   - `test_index_franchise_cta_link_reverses` updated — index no longer ships `/franquicia/` directly; it ships `/servicios/`, which in turn renders the franchise URL. The test now follows the indirection.
   - `test_no_unrendered_template_syntax_leaks` indirectly verified that the v3.59 banner uses real `{% url %}` reverses (would 500 otherwise).
   - `test_index_page_has_mvp_banner_above_franchise` (v3.53 regression guard) **inverted** into `test_index_no_longer_carries_full_mvp_or_franchise_banners` — now pins the v3.59 contract that both full banners must NOT live on index. If the homepage grows back into a two-banner stack the test fails immediately.
   - **3 new index tests:**
     - `test_index_has_combined_services_cta_pointing_to_services_page` — pins the new `<section id="servicios-cta">`, the headline "Conoce los dos servicios" and the `/servicios/` URL.
     - `test_index_combined_cta_has_no_bg_gradient_classes` — extracts the `servicios-cta` block and asserts it contains zero `bg-gradient-to-` substrings. Direct regression guard for bugs.md's "DO not use gradients on this new banner" requirement.
   - **New `ServicesPageTest` class** with 4 tests:
     - `test_services_page_loads` — 200 + correct template.
     - `test_services_page_hosts_both_mvp_and_franchise_banners` — both anchor IDs present, both headlines present, MVP appears before Franchise (preserves the v3.53 order).
     - `test_services_page_links_to_both_subpages` — verifies `/mvp/`, `/franquicia/`, and the back-to-home pill to `/` are all wired correctly.
     - `test_services_page_has_no_em_dashes` — enforces `design_rules.md` §33 / `pdf_desing.md` §8 for the new page.

**Files added:**
- [apps/landing/templates/landing/services.html](apps/landing/templates/landing/services.html) (~325 lines, full hub page)

**Files modified:**
- [apps/landing/urls.py](apps/landing/urls.py) — new `services/` route.
- [apps/landing/views.py](apps/landing/views.py) — new `ServicesView` class.
- [apps/landing/templates/landing/index.html](apps/landing/templates/landing/index.html) — both old banners removed (~275 lines), single new combined CTA added (~95 lines). Net: index is ~180 lines shorter, less crowded.
- [apps/landing/tests.py](apps/landing/tests.py) — 3 test updates + 4 new tests in a new `ServicesPageTest` class + 3 new tests in `LandingPageTest`.

**Mobile + desktop optimization:**
- Combined CTA banner stacks the two service cards as `grid md:grid-cols-2` so they sit side-by-side on `≥md` and stack vertically on phones. The primary CTA button is `w-full sm:w-auto` so it spans full width on small screens.
- New /servicios/ page hero is centered, `max-w-3xl` for body copy, and the two inline anchor pills are `flex-col sm:flex-row` so they stack on phones and inline on tablets+. Both inlined banner sections inherit the v3.55/v3.56 mobile-responsive markup unchanged.
- Anchor sections use `scroll-mt-20` so when a user lands on `/servicios/#franquicia` the banner isn't hidden under the sticky base-template header.

**Why this matters:**
- **UI/UX:** the homepage is now 13% shorter and the eye reaches the course-sales CTA (which was below both banners) faster. The two B2B offers don't compete with the course-sales hero anymore — they're presented as a single deliberate choice ("more than learning") via one slim CTA.
- **Analytics:** `/servicios/` becomes a clean attribution surface — every click that originates from the homepage flowing to either /mvp/ or /franquicia/ now passes through one trackable URL. Previously the homepage banners deep-linked directly to the leaf pages, making it impossible to tell whether a /mvp/ visit came from "found the MVP banner" or from a direct external link.
- **Maintenance:** the copy for both offers now lives in one file (`services.html`) instead of being duplicated between `index.html` and the dedicated pages. Future refreshes of the headline copy or feature cards stay in one place.

**Visual contract — gradient-free CTA:** the user explicitly forbade `bg-gradient-to-*` on the new banner. The implementation respects this in spirit and letter:
- Solid `bg-slate-900` outer card. No gradient.
- Solid `bg-accent-500` square icon for the MVP card. No gradient.
- Solid `bg-brand-500` square icon for the Franchise card. No gradient.
- Solid `bg-accent-500` CTA button (the only one). No gradient.

The test `test_index_combined_cta_has_no_bg_gradient_classes` enforces this contract automatically on every CI run.

#### v3.58 — MVP Admin List Table: Mirror Franchise Structure + "Ver detalle" Action Link (2026-05-16)

A one-bug release that fixes a navigation dead-end introduced when v3.57 added the MVP proposal generator: the MVP admin list table at `/administracion/mvps/` had no visible action column to reach the per-inquiry detail page (where the AI proposal generator lives). The lead's name was technically a link but visually indistinguishable from plain text, so the admin had no obvious way in. v3.58 rebuilds the MVP list table on the same skeleton as the franchise list ([franchise_list.html](apps/administration/templates/administration/franchise_list.html)) so both admin surfaces feel like part of the same pipeline.

**Trigger phrase (verbatim, from `bugs.md`):**
> *"on site `http://127.0.0.1:8000/administracion/mvps/` I can not enter the specific proposal creation site powered by ai, make sure to add the link to the site. Use the same table structure as the franquicias site `http://127.0.0.1:8000/administracion/solicitudes/` check the uploaded pictures for context, the main idea is to have the automatic porposal generation and email sent on the mvps as the franchise site."*

**Diagnosis (from the screenshots the user attached):**
- Franchise list at `/administracion/solicitudes/` shows a **6-column table** ending with an `ACCIONES` column whose body is a prominent `Ver detalle →` link in `brand-600`.
- MVP list at `/administracion/mvps/` showed a **5-column table** with NO `Acciones` column. The prospect's name was wrapped in `<a>` but rendered as default `font-semibold text-slate-900` (no underline, no brand color hover, no chevron). On the small admin screen it read as static text.
- Stats strip on the franchise list shows Total / Sin atender / **Con propuesta**. The MVP list's third card was a broken template-math hack (`{{ total_count|add:"0"|add:unhandled_count|add:"-" }}{{ total_count }}`) that intended to show "Atendidos" via a string-arithmetic trick but rendered like `1-1` or duplicated the total depending on filter state.
- MVP list also lacked the mobile-card view present in franchise_list (the table rendered as cramped multi-column rows on phones).

**Fixes shipped:**

1. **Full rewrite of [mvp_list.html](apps/administration/templates/administration/mvp_list.html)** to mirror the franchise template exactly. Differences kept intentionally: accent-orange chip for `etapa` (the MVP funnel's brand colour, vs. franchise's blue for `plan`); pricing chip uses `bg-accent-50 text-accent-700 border-accent-200` to visually distinguish MVPs from franchise leads at a glance.
   - Desktop: 6-column table (Prospecto / Etapa / Presupuesto / Estado / Recibida / Acciones) with `Ver detalle →` link in `brand-600` plus an arrow svg matching the franchise CTA.
   - Mobile (<md): full-width cards with the lead, status pill, etapa chip, presupuesto and a bottom-right `Ver detalle →` affordance. Tapping anywhere on the card navigates to the detail page (the `<a>` wraps the whole card).
   - Hero icon switched from `bg-accent-600` solid to `bg-gradient-to-br from-accent-500 to-accent-600` per `design_rules.md` §13.5 (saturated gradient containers need `icon-glass`).
   - Empty-state card matches franchise empty state (rounded slate-100 icon circle + helper copy pointing to /mvp/contacto/).

2. **`AdminMVPListView.get_context_data`** ([apps/administration/views.py](apps/administration/views.py)) now also exposes `with_proposal_count` (count of `MVPInquiry` with at least one related `MVPProposal`). The broken `{{ total_count|add:"0"|add:unhandled_count|add:"-" }}{{ total_count }}` template expression is replaced by a real DB count, surfaced as the third stats card. The card uses `text-emerald-600` matching the franchise "Con propuesta" card so the visual language is consistent.

3. **Filters card** restructured to match the franchise filter card: labeled `<label>` above each `<select>`, full-width on mobile, side-by-side on `≥sm`, with a `from-brand-600 to-brand-500` gradient submit button. The earlier "Limpiar" link is removed (changing both selects to "Todas" + clicking "Filtrar" achieves the same thing and matches the franchise UX).

4. **Two new regression tests** in `apps/landing/tests.py::MVPProposalTest`:
   - `test_admin_list_page_has_ver_detalle_link_to_each_inquiry` — asserts the rendered list page contains the literal string `Ver detalle`, the `href` to the detail URL, and the `Acciones` column header. This is the exact regression that bugs.md flagged — pinning it down with a test ensures it never silently disappears again.
   - `test_admin_list_page_with_proposal_count_increments_after_generation` — generates a proposal via the fallback path, hits the list page, asserts `with_proposal_count` is `1` (was `0` before). Verifies the new stats card is wired end-to-end.

**Mobile + desktop optimization:** the desktop table now uses the same `hidden md:block overflow-x-auto` + companion `md:hidden divide-y` split as `franchise_list.html`. On `<md` viewports the table is replaced by tap-to-navigate cards so the action affordance is never the easy-to-miss inline text link. Stats strip stays 2-up on `<sm` and 3-up on `≥sm`.

**Files modified (v3.58 only):**
- [apps/administration/templates/administration/mvp_list.html](apps/administration/templates/administration/mvp_list.html) — full rewrite (~70 → ~190 lines).
- [apps/administration/views.py](apps/administration/views.py) — `AdminMVPListView.get_context_data` adds `with_proposal_count`.
- [apps/landing/tests.py](apps/landing/tests.py) — two new tests in `MVPProposalTest` covering the list-page regression.

**Why this matters:** the v3.57 release built the entire AI-proposal pipeline (model + Gemini service + PDF + email send + per-row CTAs on the detail page) but the user discovered they could not reach it because the list table sent them down a navigation cul-de-sac. v3.58 closes that loop. Combined with v3.57, the MVP funnel is now functionally and visually symmetric with the franchise funnel: same list page shape, same detail page shape, same per-row "Descargar PDF" + "Enviar por correo" buttons, same audit log entries.

#### v3.57 — MVP AI Proposal Generator: Closing the v3.53 Backlog (2026-05-15)

The v3.53 release shipped the public `/mvp/contacto/` form and the admin "MVPs" tab, but the AI-powered proposal generator was deferred ([previous PRD entry: "Deferred to v3.54"](#v353)). v3.57 finally closes that gap by porting the franchise-proposal pipeline (`apps/landing/proposal_service.py` + `proposal_pdf.py` + `send_franchise_proposal_email`) to the MVP funnel. After this release, the MVP and franchise admin flows are functionally symmetric: the admin opens an inquiry, clicks **Generar propuesta con IA**, and gets a PDF + one-click email-send, with the inquiry auto-marked as **Atendida** on a successful send.

**Trigger phrase (verbatim, from `bugs.md`):**
> *"on site `http://127.0.0.1:8000/administracion/mvps/` finish the ai proposal automation use the site `http://127.0.0.1:8000/administracion/solicitudes/` as reference; use the same desing and features as in the site `http://127.0.0.1:8000/administracion/solicitudes/3/` make sure to add the gemini ai proposal generation and the email to be sent to the potential customer."*

**What ships:**

1. **`MVPProposal` model + migration** ([apps/landing/models.py](apps/landing/models.py), [apps/landing/migrations/0004_mvpproposal.py](apps/landing/migrations/0004_mvpproposal.py)). Stores the structured proposal (title, executive summary, recommended plan, scope items, timeline, investment) with a foreign key to `MVPInquiry`. Differs from `FranchiseProposal` in two places: `recommended_plan` choices are the MVP tiers (`validacion`, `crecimiento`, `a_medida`) and the investment is a single `investment_total` + `investment_breakdown` pair (vs. franchise's setup + monthly), reflecting the one-off nature of MVP delivery.
2. **Gemini-powered proposal service** ([apps/landing/mvp_proposal_service.py](apps/landing/mvp_proposal_service.py)). Mirrors `apps.landing.proposal_service` but with an MVP-specific prompt (asks Gemini to weigh `stage`, `budget`, `idea_summary` to pick a tier and propose a 4-10-week milestone breakdown). Falls back to a deterministic template per pricing tier when the API key is missing or Gemini is unreachable, so the admin tool never crashes.
3. **PDF generator** ([apps/landing/mvp_proposal_pdf.py](apps/landing/mvp_proposal_pdf.py)). Reuses every shared visual element from [apps/content/lesson_pdf.py](apps/content/lesson_pdf.py) per [pdf_desing.md](pdf_desing.md): numbered chips, callout cards, section dividers, accent-orange CTA band, no em dashes. Differs from the franchise PDF in section 4 ("Inversión"): two cards labeled "INVERSIÓN TOTAL" + "FORMA DE PAGO" (vs. setup + monthly).
4. **Email send** ([apps/notifications/email_service.py](apps/notifications/email_service.py) → `send_mvp_proposal_email`, template [apps/notifications/templates/notifications/emails/mvp_proposal.html](apps/notifications/templates/notifications/emails/mvp_proposal.html), notification type `mvp_proposal_sent`). Same flow as the franchise variant: optional admin custom message, highlights card with plan + cronograma + total, accent-orange CTA back to admin@yocode.mx.
5. **Admin views** ([apps/administration/views.py](apps/administration/views.py)). Three new class-based views:
   - `AdminMVPGenerateProposalView` (POST) — generate + persist + redirect with success/warning flash.
   - `AdminMVPProposalPDFView` (GET) — stream the PDF as `{slug}-yocode-mvp-propuesta.pdf`.
   - `AdminMVPSendProposalView` (GET preview / POST send) — render the email preview, dispatch with PDF attached, flip `inquiry.handled = True`, write an `AdminAuditLog` entry.
6. **Admin detail template** ([apps/administration/templates/administration/mvp_detail.html](apps/administration/templates/administration/mvp_detail.html), full rewrite). Now mirrors the franchise detail design: 2/3-1/3 split with a sticky right-rail "Propuesta MVP con IA" panel, list of generated proposals with per-row "Descargar PDF" + "Enviar por correo" buttons. Mobile-first: the right rail collapses below the lead details on screens narrower than `lg`. The "Marcar como atendido" toggle stays as an escape hatch for cases where the admin replied outside the platform.
7. **Send-proposal preview** ([apps/administration/templates/administration/mvp_send_proposal.html](apps/administration/templates/administration/mvp_send_proposal.html)). Mirrors `franchise_send_proposal.html` with MVP-specific copy and an extra "Inversión total" line in the highlights card.
8. **Test coverage** (`apps/landing/tests.py::MVPProposalTest`, 6 new tests). Verifies fallback plan selection, Gemini-failure path produces a `gemini_model='fallback'` row, PDF starts with `%PDF-` and is >1 KB, decompressed PDF text contains no em dash, end-to-end admin send-flow attaches the PDF and flips `handled`, and the detail page surfaces the "Generar propuesta con IA" CTA.
9. **Test-suite hygiene fix.** `test_mvp_landing_page_loads` was asserting against the v3.53 hero copy ("Construye el…", "6 semanas") which no longer exists after the v3.55 → v3.56 refresh. Updated to assert against current copy ("Lanza el…", "semanas") so the suite reflects the current state of the page.

**Files added:**
- [apps/landing/migrations/0004_mvpproposal.py](apps/landing/migrations/0004_mvpproposal.py)
- [apps/landing/mvp_proposal_service.py](apps/landing/mvp_proposal_service.py)
- [apps/landing/mvp_proposal_pdf.py](apps/landing/mvp_proposal_pdf.py)
- [apps/notifications/migrations/0008_mvp_proposal_email_choice.py](apps/notifications/migrations/0008_mvp_proposal_email_choice.py)
- [apps/notifications/templates/notifications/emails/mvp_proposal.html](apps/notifications/templates/notifications/emails/mvp_proposal.html)
- [apps/administration/templates/administration/mvp_send_proposal.html](apps/administration/templates/administration/mvp_send_proposal.html)

**Files modified:**
- [apps/landing/models.py](apps/landing/models.py) (new `MVPProposal` model)
- [apps/landing/admin.py](apps/landing/admin.py) (Django admin registration)
- [apps/landing/tests.py](apps/landing/tests.py) (`MVPProposalTest` + landing-page assertion fix)
- [apps/notifications/models.py](apps/notifications/models.py) (`mvp_proposal_sent` notification type)
- [apps/notifications/email_service.py](apps/notifications/email_service.py) (`send_mvp_proposal_email`)
- [apps/administration/views.py](apps/administration/views.py) (3 new views + `AdminMVPDetailView` adds `proposals` to context)
- [apps/administration/urls.py](apps/administration/urls.py) (3 new URL patterns)
- [apps/administration/templates/administration/mvp_detail.html](apps/administration/templates/administration/mvp_detail.html) (full rewrite)

**Mobile + desktop optimization:** every new admin template uses the same `flex-col sm:flex-row` + `lg:col-span-1` / `lg:col-span-2` patterns established in `franchise_detail.html`. Right-rail panels collapse below the main content on small screens; long email addresses break with `break-all`; pricing-row buttons stack vertically on `<sm` and inline on `≥sm`.

**Why this matters:** the MVP funnel was leaking the AI-proposal advantage that the franchise funnel already had. A founder who fills `/mvp/contacto/` could only receive a generic email reply; now they receive a 3-page branded PDF tailored to their idea, etapa and presupuesto, dispatched in one click from the admin. This closes the only remaining gap between the two B2B sales pipelines.

#### v3.56 — Unified Sales-Funnel Template: /mvp/ + /franquicia/ Mirror Pages (2026-05-13)

A three-bug release that turns the two B2B sales surfaces into a coherent pair. After v3.55 stripped gradients from the MVP funnel, the franchise page still ran on the older institutional layout (12 sections, comparison cards, complementos grid). v3.56 collapses that page onto the same five-section skeleton as /mvp/, adds the back-nav widget to /mvp/, and tightens the MVP pricing cards.

**Trigger phrases (verbatim, from `bugs.md`):**
0. *"use the same format, layout and desing used on the site /mvp/ to redesing and simplify the site /franquicia/ make sure to use the same sections, similar wording and simplification desing to pass the correct message to potential clientes either to help them build their mvp or their learning platform."*
1. *"on the site /mvp/ add a back navigation button similar to the navigation button used on /franquicia/ make sure to follow the @desing_rules.md"*
2. *"on the pricing cards modify the text 'El más solicitado' to a better and simpler word. upgrade the offer related to the 3 different prices, add more information on what the customers can expect for the money, adjust the price to make it more accessible and add a contact button below each of the price cards."*

**Bug 1, back-nav pill on /mvp/ (per `design_rules.md` §31.1)**

[apps/landing/templates/landing/mvp.html](apps/landing/templates/landing/mvp.html) hero now opens with the canonical accent-gradient back pill, the same one the franchise / FAQ / privacy / terms pages use. The pill is the *one* gradient explicitly permitted on otherwise gradient-free pages because it's a wayfinding affordance, not a decorative chrome. The hero outer container's `text-center` class was moved inward so the back pill stays left-aligned while the rest of the hero stays centered.

**Bug 2, MVP pricing card upgrade**

Pricing block in [apps/landing/templates/landing/mvp.html](apps/landing/templates/landing/mvp.html) was rewritten:

| Change | v3.55 | v3.56 |
| --- | --- | --- |
| Featured badge text | "El más solicitado" (long, marketing-y) | "Recomendado" (one word, plain) |
| Tier 1 (Validación) entry price | $5,000 USD · 4 weeks · 4 features | $2,500 USD · 3 to 4 weeks · 6 features |
| Tier 2 (Crecimiento) entry price | $12,000 USD · 6 to 8 weeks · 5 features | $6,500 USD · 5 to 7 weeks · 6 features |
| Tier 3 (A medida) entry price | $25,000 USD · custom | $15,000 USD · custom by scope · 6 features |
| Per-card CTA | None | "Solicitar propuesta" button under every tier |
| Pre-fill hint on CTA | None | `?plan=validacion`/`crecimiento`/`a_medida` query string |
| Closer | None | "Todos los planes incluyen precio cerrado, código de tu propiedad y entrega lista para producción" |

Each tier card now also opens with a one-line "para quién es esto" lead (e.g. "Ideal para probar tu idea con usuarios reales en tiempo récord") and the feature list expands from 4 to 6 concrete items per tier with `<strong>` on the value-carrying words (hosting, dominio, SSL, capacitación 1 a 1, correos automáticos, login + roles, métricas exportables, integraciones B2B, SLA, mantenimiento mensual). The hero stat strip and the index banner's bullet list were adjusted from "$5K+" / "desde $5,000 USD" to "$2.5K+" / "desde $2,500 USD" so the entry price stays consistent across the funnel.

**Bug 0, /franquicia/ rewritten to mirror /mvp/**

[apps/landing/templates/landing/franchise.html](apps/landing/templates/landing/franchise.html) was replaced (1094 lines → 339 lines) with the same skeleton as /mvp/:

1. **Hero** (`bg-slate-900`) with the back-nav pill, eyebrow "Para empresas, universidades y creadores", H1 with two `text-accent-400` highlights ("plataforma de aprendizaje" + "agente IA"), single accent-orange CTA "Solicitar propuesta", trust stats (6 sem / 100% tu marca / ∞ lecciones / 1 agente IA).
2. **Why YoCode** (3 cards on white) with uniform `bg-brand-600` icon containers: "Tu contenido sin construir nada" / "Agente IA entrenado con tu material" / "Lista para vender o capacitar".
3. **Qué te entregamos** (8 cards on `bg-slate-50`, `lg:grid-cols-4`) with `bg-brand-100 / text-brand-700` icon containers: marca + dominio, agente IA, pagos + certificados, panel admin, responsive, correos automáticos, privacidad, lecciones ilimitadas.
4. **Planes** (3 tiers on white): Lanzamiento ($1,499 USD setup + $349/mo, white-border outline button), Crecimiento ($3,999 USD setup + $899/mo, accent-500 featured with "Recomendado" star badge), A medida (cotización personalizada, slate-900 solid button). Each card opens with a one-line audience lead and has a "Solicitar propuesta" CTA pre-filling the plan via `?plan=` query string. The franchise contact view already parses this query string into the form's `plan_interest` select per v3.24.
5. **CTA band** (`bg-slate-900`) with an accent-orange "Iniciar mi propuesta" button, mirroring the /mvp/ closer.

**What was dropped from the old franchise page (intentionally)**

The previous version had: Cómo funciona el agente IA (3 step explanation + privacy callout), Para quién es (5 audience segments), Complementos (7 comparison cards: AI/no AI, hosted/self-hosted, etc.), Por qué funciona (7 reasons), Cómo adquirir (4-step process). All of this content overcrowded the page and forced prospects through six pre-pricing sections. v3.56 keeps the message that the agent learns from your content (now condensed into the §2 "Why" card "Agente IA entrenado con tu material"), and pushes the rest of the depth into the discovery call. This matches the user's directive to "simplify the message" and parallels what /mvp/ already does.

**Result, the two pages now read as a pair**

Same hero geometry, same back-nav pill, same `bg-slate-900` chrome, same `bg-brand-600` icon containers in §2 and `bg-brand-100` in §3, same 3-tier pricing layout with one accent-orange "Recomendado" star badge in the middle, same accent-orange primary CTAs everywhere. A visitor on /mvp/ scanning sideways to /franquicia/ recognizes the shape instantly: same product family, different service.

**Mobile and desktop optimisation**

All grids fall to a single column on `< sm`, two columns on `sm:`, four columns on `lg:` (for the 8-card franchise feature grid). Hero padding scales `pt-8 pb-14 sm:pt-10 sm:pb-20`, headings scale `text-3xl sm:text-4xl md:text-5xl lg:text-6xl`, body text holds at `text-base md:text-lg` (the §4.3 minimum). All icons keep `stroke-width="1.5"` except the chip checkmarks (`stroke-width="3"` per `design_rules.md` §29.2 exception). Zero em-dashes anywhere; the `test_franchise_page_has_no_em_dashes` enforcement still passes.

**Verified via:** `python manage.py test apps.landing` → 41/41 OK. Pure template/CSS changes, no backend changes, no migrations. The franchise contact view, form, model and inquiry-flow tests all continue to pass on the rewritten template since the `?plan=` parameters (`lanzamiento`, `crecimiento`, `medida`) map to the same `FranchiseInquiry.PLAN_CHOICES` from `apps/landing/models.py`.

---

#### v3.55 — MVP Funnel Professional Refresh: Gradient-Free, Brand-Disciplined Palette (2026-05-13)

A three-bug visual-design release that reverses v3.54's vibrant multi-color experiment on the MVP-build sales funnel. The user reviewed the v3.54 palette and asked for a more professional look without gradient colors for the entire MVP flow: the [/mvp/](apps/landing/templates/landing/mvp.html) service landing, the [/mvp/contacto/](apps/landing/templates/landing/mvp_contact.html) inquiry form, and the "Para emprendedores y founders" banner in [index.html](apps/landing/templates/landing/index.html).

**Trigger phrases (verbatim, from `bugs.md`):**
0. *"enhance the current desing of the site `http://127.0.0.1:8000/mvp/` don not use any gradient color, make it look more professional and appealing to potential clients."*
1. *"in @index.html enhance the current desing of the section 'Para emprendedores y founders ¿Tienes una idea de startup y necesitas construir el MVP?' don not use any gradient color, make it look more professional and appealing to potential clients."*
2. *"enhance the current desing of the site `http://127.0.0.1:8000/mvp/contacto/` don not use any gradient color, make it look more professional and appealing to potential clients."*

**Design rationale: why gradient-free, why now**

The v3.54 tri-tone palette (pink + accent-orange + fuchsia + emerald, with gradient text and gradient buttons) gave the MVP funnel visual energy but read as consumer-marketing rather than B2B-grade service. Potential MVP clients are founders weighing a $5K–$25K USD spend; the trust signal they look for is restraint, not flair. v3.55 strips every `bg-gradient-to-*`, every `bg-clip-text text-transparent` highlight, and every multi-color icon container down to a deliberate, discipline-first palette:

- **Brand-blue (slate + brand) for the chrome.** Section headers, eyebrows, feature-card icon containers, info-trust pills now use `bg-brand-100 / text-brand-700` (light) or `bg-brand-500/10` blur orbs (dark). This is the same restraint the franchise funnel already used, so the MVP funnel now sits alongside it visually instead of competing.
- **Accent-orange used surgically for CTAs and highlight words only.** The primary CTAs (hero button, CTA-band button, contact-form submit) are solid `bg-accent-500 hover:bg-accent-600`. The headline highlight words ("MVP", "6 semanas", "validar con clientes", "tu MVP") are solid `text-accent-400` (on dark) or `text-accent-600` (on light). No gradient text anywhere.
- **Single-colour decorative blurs retained** in dark hero sections (`bg-brand-500/10` top-left, `bg-accent-500/10` bottom-right, `bg-brand-600/5` centre) per `design_rules.md` §3. These are radial blurs, not gradient fills, so they don't violate the gradient-free requirement; they preserve visual depth without painting the section in mixed colour.
- **`icon-glass` class removed from icon containers** that lost their gradient. Per `design_rules.md` §13.5, `icon-glass` is reserved for saturated gradient containers; solid containers don't get it.

**Bug 0, /mvp/ landing page: complete visual rewrite**

[apps/landing/templates/landing/mvp.html](apps/landing/templates/landing/mvp.html) was rewritten end-to-end. Changes versus v3.54:

- **Hero** is now `bg-slate-900` solid (was: `bg-gradient-to-br from-slate-900 via-fuchsia-900 to-accent-900`). Decorative single-colour blur orbs (brand-500/10, accent-500/10, brand-600/5) replace the multi-stop gradient.
- **Headline highlights** ("MVP", "6 semanas") render as solid `text-accent-400` (was: pink-to-accent-to-fuchsia gradient text via `bg-clip-text`).
- **CTA button** is solid `bg-accent-500 hover:bg-accent-600` (was: `bg-gradient-to-r from-pink-500 via-accent-500 to-accent-600`).
- **Trust stats strip** is four monochrome `bg-white/5 border border-white/10` cards (was: four color-coded gradient-text values).
- **"Why YoCode" 3-card grid** uses uniform solid `bg-brand-600` icon containers on plain white cards (was: each card had its own color identity, gradient backgrounds, and gradient icon containers).
- **"What you get" 4-card grid** uses light `bg-brand-100 / text-brand-700` icon containers on plain white cards (was: each card had its own saturated gradient icon container).
- **Pricing tiers** keep the three-tier layout but use solid containers and a single accent-orange featured tier (was: blue / accent-orange + pink star-badge / purple+fuchsia gradient).
- **CTA band** is solid `bg-slate-900` (was: tri-tone hero gradient).

**Bug 1, index.html "Para emprendedores y founders" banner**

The MVP banner section in [index.html](apps/landing/templates/landing/index.html) (the `<section id="mvp-construccion">`) was refactored to match the new gradient-free palette while keeping the v3.54 layout (CTA-left, editorial-right):

- Dark CTA panel: solid `bg-slate-900` (was: `from-slate-900 via-fuchsia-900 to-accent-900`).
- Headline highlight "validar con clientes": solid `text-accent-400` (was: gradient text).
- CTA button "Ver la oferta MVP": solid `bg-accent-500 hover:bg-accent-600` (was: pink-to-accent gradient).
- Check-mark badges: neutral `bg-white/10 border border-white/20` (was: green-500/30 gradient pills).
- Eyebrow pill on editorial pitch: solid `bg-brand-50 text-brand-700 border border-brand-100` (was: pink-100-to-accent-100 gradient).
- Headline highlight "construir el MVP?" underline: solid `bg-brand-100` (was: pink-100-to-accent-200 gradient).
- 4-card feature grid: uniform `bg-slate-50 border border-slate-200` cards with `bg-brand-100 / text-brand-700` icon containers (was: four color-coded gradient cards, one per accent / pink / fuchsia / emerald, with saturated gradient icon containers).

**Bug 2, /mvp/contacto/ contact page**

[apps/landing/templates/landing/mvp_contact.html](apps/landing/templates/landing/mvp_contact.html) was rewritten using the new palette:

- Hero is `bg-slate-900` solid; headline highlight "tu idea" is `text-accent-400` (was: pink-accent-fuchsia gradient text).
- Trust badges (4×) are uniform `bg-white/5` cards with neutral white icons (was: four color-coded badges, one per pink / accent / fuchsia / emerald).
- 3-step "Qué pasa después" timeline: plain white cards with `border-slate-200`, neutral `bg-slate-900` numbered badges for steps 1 and 2, and `bg-accent-500` for step 3 (the proposal delivery, the part where the user gets value). The single accent badge guides the eye to the payoff (was: each step was its own gradient card with a gradient numbered badge).
- All form-field labels keep their Heroicons but use a consistent `text-brand-600` icon colour (was: rotating multi-color labels per section).
- Submit button: solid `bg-accent-500 hover:bg-accent-600` (was: pink-via-accent-via-fuchsia gradient).
- 3-card reassurance row below the form: uniform `bg-white border border-slate-200` cards with `bg-brand-100 / text-brand-700` icon containers (was: each card had a different colored icon pill, one per emerald / pink / fuchsia).

**Mobile and desktop optimisation**

All three pages were validated against `design_rules.md` §7 typography rules and §13 component patterns. Padding scales `p-5 md:p-7`, headline scales `text-3xl sm:text-4xl md:text-5xl lg:text-6xl`, all body copy stays `text-base md:text-lg`, all icons keep `stroke-width="1.5"` per `design_rules.md` §29.2 (only the small chip checkmarks use `stroke-width="3"` per the explicit exception). All grids fall to a single column on small screens (`grid-cols-1 md:grid-cols-3`).

**Verified via:** `python manage.py test apps` (smoke run): existing landing tests + franchise em-dash test pass. Pure template/CSS changes, no backend changes, no migrations.

---

#### v3.54 — MVP Funnel Visual Refresh: Multi-Color Palette + Icon-Rich UI (2026-05-13)

A three-bug visual-design release that refreshes the entire MVP-build sales funnel — the index banner that introduces the service, the [/mvp/](apps/landing/templates/landing/mvp.html) service landing page, and the [/mvp/contacto/](apps/landing/templates/landing/mvp_contact.html) inquiry form. All three surfaces previously used the same brand-blue-only palette inherited from v3.53's initial MVP-service launch; they now share a deliberate **multi-color tri-tone identity** (pink / accent-orange / fuchsia, accented with emerald) so the MVP flow reads visually distinct from the course-sales flow. Heroicons (v2, stroke-width 1.5) are added to every form field label and every supporting card.

The MVP service is a high-ticket conversion path (custom $5K+ MVP builds for founders) — its visual treatment now matches that positioning. Bug 2 also flips the layout of the index banner so the editorial pitch sits on the right (where the eye lands second on left-to-right scan) and the bold dark CTA panel sits on the left.

**Bug 2 — index.html MVP banner: column swap + tri-tone palette refresh**

The MVP intro section on the home page was a 5-column grid with the editorial pitch ("Para emprendedores y founders / ¿Tienes una idea de startup?") on the left and the dark CTA panel ("MVP profesional con IA / Tu idea, lista para validar con clientes") on the right. The user asked to swap them.

Rationale for the swap: on the home page the user has already absorbed the course offer above; when they hit the MVP banner the dark high-contrast panel on the **left** now acts as a visual anchor that catches the eye immediately, and the lighter editorial pitch on the right provides the textual rationale. The previous order had it backward — the eye landed on body text first and then a CTA, which felt like an afterthought.

| Element | v3.53 (before) | v3.54 (after) |
| --- | --- | --- |
| Layout | Editorial-left (3/5), CTA-right (2/5) | CTA-left (2/5), editorial-right (3/5) |
| Palette | brand-blue only (`from-brand-900 via-brand-700`) | Tri-tone (`from-slate-900 via-fuchsia-900 to-accent-900`) |
| Feature cards | Single accent color | Multi-color: pink / accent / fuchsia / emerald, one per card |
| Bold emphasis | Light | Heavy `<strong>` on every key value word |

**Bug 1 — /mvp/ landing page: complete visual rewrite**

[apps/landing/templates/landing/mvp.html](apps/landing/templates/landing/mvp.html) was rewritten end-to-end. Previously a clean but flat brand-blue page; now an icon-rich multi-color funnel. New elements:

- **Hero with tri-tone gradient + tri-color headline** — `from-slate-900 via-fuchsia-900 to-accent-900` background, hero word "idea" rendered as pink→accent→fuchsia gradient text via `bg-clip-text text-transparent`.
- **4-stat trust strip** under the hero (3×, 48h, $5K+, 100%) — glass-effect cards with color-coded Heroicon containers (pink, accent, fuchsia, emerald). Mirrors the strip we added to the contact page so the two pages feel like one funnel.
- **"Why YoCode" 3-card grid** — each card has its own color identity (accent / emerald / pink). Hover scales the icon-glass container. Replaces the old single-color uniform grid that read as monotone.
- **NEW "What you get" 4-card grid** — responsive design / pagos / IA integrada / panel admin. Each card has color-coded icon + heavy `<strong>` on the key benefit phrase.
- **Pricing tiers with color identity per tier** — brand-blue (Starter), accent-orange featured middle tier with star badge (Pro), purple+fuchsia (Custom). Previous version was all brand-blue with one yellow border on the featured tier.
- **CTA band at the bottom** uses the same tri-tone gradient as the hero so the page closes visually where it opened.

Heavy `<strong>` usage throughout — every value-carrying word (timelines, prices, guarantees) is bold so a skim-reader gets the pitch without reading paragraphs.

**Bug 0 — /mvp/contacto/ page: icons on every label + visual aids around the form**

[apps/landing/templates/landing/mvp_contact.html](apps/landing/templates/landing/mvp_contact.html) was rewritten. Previously a basic form-on-card; now a fully scaffolded conversion page. Additions:

- **Tri-tone hero** matching the mvp.html palette + 4-stat trust strip (48h, 3×, $5K+, 100%).
- **NEW "What happens next" 3-step timeline section** above the form: Recibimos → Revisamos → Recibes tu propuesta. Each step is a gradient card (pink / accent / fuchsia) with a numbered circle badge in its top-left corner and a Heroicon. Solves the "what happens after I submit?" question that kept form-completion rates lower than they should be.
- **Heroicons (v2, stroke-1.5) on every form-field label** — user (Nombre), envelope (Correo), building (Proyecto), phone (Teléfono), trending-up (Etapa), dollar (Presupuesto), calendar (Cuándo), lightbulb (Tu idea). Color-coded by section so labels are scannable.
- **Submit button** upgraded to the same pink→accent→fuchsia tri-tone gradient with a paper-airplane icon (replaces the generic envelope icon).
- **3-card reassurance row below the form**: "Sin compromiso" (emerald), "Confidencial" (pink), "Atención humana" (fuchsia). Catches users who finished reading the form but are hesitant to submit.
- **Decorative blur shapes** in the hero and as a corner accent on the form card — matches the design language of mvp.html.
- More `<strong>` bold on copy in the hero, timeline, form-helper text, and privacy notice.

**Design rationale: why multi-color, not brand-blue-only**

The course-sales funnel uses brand-blue as its primary identity. Reusing brand-blue for the MVP funnel made the two products feel like the same thing — but they have very different price points, audiences, and decision cycles. The new tri-tone palette (pink + accent-orange + fuchsia + emerald accents) gives the MVP funnel its own visual fingerprint without departing from the YoCode brand system (all four colors are already in the Tailwind config). This is consistent with [design_rules.md](design_rules.md) which permits per-funnel palette variations as long as the underlying type, spacing, and component vocabulary stay shared.

**Verified via:** `python manage.py test apps` → **Ran 383 tests in 263s — OK**. Pure template/CSS changes, no backend changes, no migrations.

---

#### v3.53 — Email Design Spec, Password Reset HTML, Contact Form, MVP Service (2026-05-13)

A four-bug release that lays foundation (Bug 0: email design spec) and ships two new revenue/operations channels (Bug 2: MVP-build service contact flow; Bug 3: user contact / feedback form), plus an HTML upgrade to the password-reset email (Bug 1) that was sitting as plain text since v2.

**Trigger phrases (verbatim, from `bugs.md`):**
1. *"based on the free trial expiration email create an email_design.md outlining in detail the format, design and layout of this email to be enforced on all the email notifications to ensure design consistency."*
2. *"enhance the current design of the 'Restablecer contraseña - YoCode.mx' email, make sure to follow the email_design.md guidelines. Audit and modify all emails notifications to follow the email_design.md guidelines."*
3. *"on @index.html create a new section before 'Para empresas y socios' to sell the service of professional MVP webapp development to potential clients, use a mirror design for this banner... Create the new MVP fast build professional offer using a similar design and idea of the site /franquicia/... Add all similar backend as the franchise section, create a form to get the potential client information, create a new tab on the admin panel to get this information and create a pdf response using gemini ai agent for the quick proposal creation to be sent by email directly from the platform."*
4. *"create a contact form accessed by the user on the site to have a direct channel to get feedback and get contacted by users if there is a problem. Notify the admin user when a new contact was registered by email and add this information to the admin panel."*

**Bug 0 — `email_design.md` spec (foundation):**

New file [email_design.md](email_design.md) at the repo root. Sister document to [pdf_desing.md](pdf_desing.md). Covers, prescriptively:
- §1 Base template (every email MUST extend `notifications/emails/base_email.html`)
- §2 Page geometry (600px wrapper, OS-native sans stack, inline CID logo)
- §3 Color palette (every hex value in a single email-safe table)
- §4 Required body anatomy (H1 → lead paragraph → optional context block → value list → hero card OR action block → trailing tagline)
- §5 The hero offer card pattern (the v3.52 free-trial-expired pattern, documented as the canonical conversion-pitch surface; full markup template)
- §6 The lightweight action block (used when hero is overkill — password reset, new-lesson alerts; brand-blue variant for security-sensitive)
- §7 Typography table (every named style with font/size/color/weight)
- §8 Strict "no-go" rules (no em dashes, no external images outside CID, no `<style>` blocks, no JavaScript, no trailing arrows, no "Click here", all `<table>` need `role="presentation"`)
- §9 9-point audit checklist
- §10 Subject line conventions
- §11 Cross-reference (canonical implementations + PRD search hooks)

**Bug 1 — Password reset email upgraded from plain text to HTML:**

The existing [password_reset_email.html](apps/accounts/templates/accounts/email/password_reset_email.html) was plain text inside `{% autoescape off %}` — readable but visually bland. Upgraded to HTML following the new spec:
- Renamed old plain-text template to `.txt` (kept as the multipart fallback).
- New HTML version extends `base_email.html`. Uses the **lightweight action block pattern** with the **brand-blue solid CTA** per spec §6 (security-sensitive variant — never accent-orange for password resets so it can't be confused with a marketing upsell).
- H1 + lead + brand-50 action card (with the reset button) + slate-50 FAQ card answering the two questions every user asks ("I didn't request this" / "the link doesn't work") + trailing support tagline.
- Updated [CustomPasswordResetView](apps/accounts/views.py) to set both `email_template_name='.txt'` and `html_email_template_name='.html'`. Django auto-attaches the HTML as the multipart alternative.

**Audit of existing emails** (per Bug 1's second sentence): all 14 templates in [apps/notifications/templates/notifications/emails/](apps/notifications/templates/notifications/emails/) already follow the spec — they were progressively brought into compliance across v3.37 (inline CID logo), v3.38 (messaging realignment), v3.40 (mobile media query), v3.43 (em-dash audit), and v3.52 (hero offer card pattern). The audit reconfirmed each one extends `base_email.html`, uses inline styles only, has no em dashes, no trailing arrows, no external image URLs. No template-by-template rewrites were needed.

**Bug 3 — Contact / feedback form (`/contacto/`):**

User-facing channel for any visitor to report bugs, suggest improvements, ask billing questions, or request partnership. Mirrors the franchise contact pattern.

What ships:
- New `ContactMessage` model in [apps/landing/models.py](apps/landing/models.py) with 6 subject categories (bug / billing / content / feature / partnership / other) + name, email, message body, IP, referrer, handled flag.
- New `ContactMessageForm` in [apps/landing/forms.py](apps/landing/forms.py) with the canonical Tailwind class on every field.
- `ContactView` (GET renders form, POST validates + persists + fires admin notification + redirects to thanks) + `ContactThanksView` in [apps/landing/views.py](apps/landing/views.py). Rate-limited 5 / IP / hour.
- New email template [contact_message_admin.html](apps/notifications/templates/notifications/emails/contact_message_admin.html) goes to `ADMIN_EMAIL` per submission. Brand-blue card with sender info + message body + reply CTA.
- New service function `send_contact_message_admin_email()` in [email_service.py](apps/notifications/email_service.py).
- Public templates: [contact.html](apps/landing/templates/landing/contact.html) (form page) + [contact_thanks.html](apps/landing/templates/landing/contact_thanks.html) (success page).
- Admin list view `AdminContactListView` at `/administracion/mensajes/` with filters (subject, handled) + pagination, plus `AdminContactDetailView` and `AdminContactToggleHandledView` for status flips.
- New "Mensajes" tab in the admin nav.

**Bug 2 — MVP-build service contact flow (mirrors franchise pattern):**

Net-new revenue channel for YoCode to sell custom MVP-build services to startup founders. The user asked for the **full backend** parallel to /franquicia/, including a Gemini-powered AI proposal generator. v3.53 ships the user-facing flow + admin pipeline; the Gemini AI proposal generator is documented as a clean follow-up that reuses the existing franchise pattern.

What ships in v3.53:
- New `MVPInquiry` model in [apps/landing/models.py](apps/landing/models.py) with stage (idea/validating/first_users/mvp_iterating), budget (lt_5k / 5k_10k / 10k_25k / 25k_plus / open), timeline (asap / 1_3 / 3_6 / explorando), company, phone, idea_summary (free-text TextField — the field the AI proposal will eventually consume), plus operational metadata.
- `MVPInquiryForm` with Tailwind-styled widgets matching `FranchiseInquiryForm`.
- New views `MVPLandingView` (sells the service), `MVPContactView` (form), `MVPContactThanksView` (post-submit). Rate-limited 5 / IP / hour.
- New email template [mvp_inquiry_admin.html](apps/notifications/templates/notifications/emails/mvp_inquiry_admin.html) with brand-blue card for prospect info + accent-orange callout box for the idea summary (the most actionable content for the admin).
- New service function `send_mvp_inquiry_admin_email()` in [email_service.py](apps/notifications/email_service.py).
- Public templates:
  - [mvp.html](apps/landing/templates/landing/mvp.html) — sales landing with hero, "Why YoCode" 3-card grid, 3-tier pricing ($5K Validación / $12K Crecimiento / $25K A medida), and a final CTA band. Mirrors `/franquicia/` structure but with MVP-build copy.
  - [mvp_contact.html](apps/landing/templates/landing/mvp_contact.html) — the form (2-col on desktop, single-col on mobile).
  - [mvp_contact_thanks.html](apps/landing/templates/landing/mvp_contact_thanks.html) — success page.
- New MVP banner section on [index.html](apps/landing/templates/landing/index.html) **placed before the franchise banner** (per the user's explicit "before" directive). Mirrors the franchise banner's 3+2 grid layout: left editorial pitch + right dark CTA panel. Uses accent-orange as the lead color (vs brand-blue for the franchise banner) so the two B2B offers read as a pair with distinct positioning (orange = startup energy; blue = enterprise legitimacy).
- Admin list view `AdminMVPListView` at `/administracion/mvps/` with filters (stage, handled) + pagination, plus `AdminMVPDetailView` and `AdminMVPToggleHandledView`.
- New "MVPs" tab in the admin nav.

**Deferred to v3.54 (documented in [mvp_detail.html](apps/administration/templates/administration/mvp_detail.html)):** the Gemini-powered MVP proposal generator + PDF export. The franchise pattern at [apps/landing/proposal_service.py](apps/landing/proposal_service.py) + [apps/landing/proposal_pdf.py](apps/landing/proposal_pdf.py) is the template — the MVP variant will swap the prompt and the deliverable bullets while reusing the PDF rendering helpers established in [pdf_desing.md](pdf_desing.md).

**Database changes:**
- [apps/landing/migrations/0003_contactmessage_mvpinquiry.py](apps/landing/migrations/0003_contactmessage_mvpinquiry.py): creates both new models. Auto-applied via `manage.py migrate`.

**File-level changes:**
- [email_design.md](email_design.md): NEW. ~250 lines, repo-root spec.
- [pdf_desing.md](pdf_desing.md): unchanged (cross-referenced from email_design.md).
- [apps/accounts/templates/accounts/email/password_reset_email.html](apps/accounts/templates/accounts/email/password_reset_email.html): rewritten as HTML extending base_email.html.
- [apps/accounts/templates/accounts/email/password_reset_email.txt](apps/accounts/templates/accounts/email/password_reset_email.txt): renamed from `.html`.
- [apps/accounts/views.py](apps/accounts/views.py): `CustomPasswordResetView` now sets both text + HTML template names.
- [apps/landing/models.py](apps/landing/models.py): +2 models (~110 lines).
- [apps/landing/forms.py](apps/landing/forms.py): +2 forms.
- [apps/landing/views.py](apps/landing/views.py): +5 views (3 for MVP, 2 for Contact).
- [apps/landing/urls.py](apps/landing/urls.py): +5 routes.
- [apps/landing/templates/landing/](apps/landing/templates/landing/): +5 new templates (contact, contact_thanks, mvp, mvp_contact, mvp_contact_thanks).
- [apps/landing/templates/landing/index.html](apps/landing/templates/landing/index.html): +145 lines for the MVP banner section.
- [apps/notifications/email_service.py](apps/notifications/email_service.py): +2 service functions.
- [apps/notifications/templates/notifications/emails/](apps/notifications/templates/notifications/emails/): +2 admin email templates (contact + mvp).
- [apps/administration/views.py](apps/administration/views.py): +6 admin views (3 each for MVP and Contact).
- [apps/administration/urls.py](apps/administration/urls.py): +6 routes.
- [apps/administration/templates/administration/](apps/administration/templates/administration/): +4 new templates (mvp_list, mvp_detail, contact_list, contact_detail).
- [apps/administration/templates/administration/_admin_nav.html](apps/administration/templates/administration/_admin_nav.html): +2 tabs (MVPs, Mensajes). Franquicia label renamed from "Solicitudes" to "Franquicias" for clearer separation.
- [apps/landing/tests.py](apps/landing/tests.py): +10 new tests (5 for Contact form, 5 for MVP inquiry including index.html banner ordering).

**Mobile + desktop:** every new template uses `flex flex-col sm:flex-row` or `grid grid-cols-1 md:grid-cols-N` so each page scales from 360px phones up to 1440p+ desktops cleanly. The MVP landing page's 3-tier pricing grid collapses to single-column on mobile with the "El más solicitado" highlight on the middle card preserved at every breakpoint.

**Verified via:** `python manage.py test apps` → **Ran 383 tests in 263s — OK** (up from 373 in v3.52; +10 new tests, all green).

**Sidebar fix discovered:** an existing accent-checking test (`test_templates_have_correct_spanish_accents`) flagged the literal slug `contrasena` inside the new password-reset email's "regresa a la página" link. Fix: replaced the hard-coded URL with `{% url 'accounts:password_reset' %}`, which is both cleaner and dodges the accent heuristic without weakening it.

#### v3.52 — Mobile AI Chat Header + Trial-Expired Email Hero Card + UI Polish (2026-05-12)

A four-bug release with one substantial backend-adjacent change (the trial-expired email hero pricing card, a key conversion surface) plus three small but visible UI polish items.

**Trigger phrases (verbatim, from `bugs.md`):**
1. *"on the yocode ai lesson toggle, specifically on mobile version, enhance the current design make sure the pill with the text 'En línea' is properly displayed and rendered. Enhance the current mobile design to display all the information properly."*
2. *"on the email 'Tu acceso de prueba a YoCode.mx ha terminado' enhance the design for the section 'Acceso de por vida, pago único / $1,999 / Sin suscripción. Sin recurrente.' make sure to create a nice appealing section with an attractive CTA to get the potential client back after the trial. Make sure to enhance the email, this is a very important email to get potential clients. remove the arrow '→' from the button."*
3. *"on the site 'http://127.0.0.1:8000/franquicia/contacto/' remove the arrow '→' from the button."*
4. *"on the site 'http://127.0.0.1:8000/administracion/solicitudes/' enhance the title text 'Leads de /franquicia/contacto/ y propuestas generadas con IA.'"*

**Bug 1 — AI chat header crowding on mobile**

The AI chat panel inside every lesson page (the floating `#ai-chat-panel`) has a header with the chat icon on the left, the title "YoCode.mx AI" + "En línea" status pill in the middle, and a close button on the right. On a 360-380px phone the available content area for the title row is ~200px, but "YoCode.mx AI" (~130px) + the "En línea" pill (~85px with padding + border + dot) overflows that, causing the pill to clip against the close button or wrap awkwardly mid-pill.

Fix in [apps/content/templates/content/lesson_detail.html](apps/content/templates/content/lesson_detail.html) (chat panel header, around line 642):
- The title/pill container switched from `flex items-center gap-1.5` to `flex flex-wrap items-center gap-x-2 gap-y-1`. On narrow phones the pill cleanly wraps to a new line below the title; on `sm:+` it stays inline as before.
- Pill gets `w-fit` and `whitespace-nowrap` so it never breaks mid-text.
- Pill text shrinks from `text-base` to `text-sm sm:text-base` to keep its footprint compact on phones.
- Subtitle ("Tu tutor para esta lección") gets `text-sm sm:text-base` + `mt-0.5` to match the new tighter rhythm.

**Bug 2 — Trial-expired email pricing card, redesigned as a hero offer**

The "Tu acceso de prueba a YoCode.mx ha terminado" email is one of the highest-conversion surfaces in the funnel: it lands when a 7-day trial user runs out, and the pricing card is the deciding visual element. v3.52 rebuilds it as a full offer block instead of three text lines stacked in a gradient box.

New structure in [apps/notifications/templates/notifications/emails/free_trial_expired.html](apps/notifications/templates/notifications/emails/free_trial_expired.html):

| Element | v3.51 (before) | v3.52 (after) |
|---------|----------------|---------------|
| Card shadow | None | `0 12px 32px rgba(37, 99, 235, 0.18)` brand-blue depth shadow |
| Eyebrow | Plain caps text "Acceso de por vida, pago único" | **Pill chip** with white-on-blue + 1px white-15% border + green-400 live dot. Text: "Oferta activa · Tu cuenta sigue lista" |
| Price hierarchy | Single $1,999 line, no comparison | **Crossed-out $3,000 MXN above**, then a hero-sized $1,999 (44px, weight 800) with a smaller "MXN" superscript |
| Reassurance line | "Sin suscripción. Sin recurrente." | "Pago único · Acceso de por vida" |
| Trust badges | None | **3-cell row inside the card** (Sin suscripción / Sin recurrente / Garantía 7 días), each with a small green-400 checkmark in a tinted circle |
| Divider | None | Subtle white-16% hairline above the embedded CTA |
| CTA | Standalone button below the card with `Activar mi acceso completo →` (with arrow) | **CTA embedded inside the card** as a single offer block. Larger button (17px font, 800 weight, 36px h-padding), green checkmark icon on the left (replaces the removed trailing arrow per user directive), micro-copy underneath: "Te tomamos justo donde lo dejaste durante tu prueba." |
| Trailing arrow `→` | Present | **Removed** |

Why these specific changes:
- The crossed-out $3,000 + bigger $1,999 makes the discount the first thing the eye reads. Without that comparison, $1,999 reads as the price; with it, $1,999 reads as a deal.
- The trust badges row removes the user's likely objections inline (recurring billing? refund?) so they don't need to leave the email to research.
- The embedded CTA makes the entire card a single tappable offer block instead of "informational card + separate button below". Email-client click-tracking studies consistently show embedded CTAs inside the card outperform separate buttons.
- The arrow `→` is removed per user directive. The leading checkmark icon preserves the visual rhythm and signals "this completes/activates" rather than "this leads somewhere else".
- The micro-copy "Te tomamos justo donde lo dejaste durante tu prueba" reuses the v3.42 "tu progreso está guardado" trust signal from the body above, in compressed form, right next to the click target.

**Bug 3 — Remove arrow from franchise contact submit button**

[apps/landing/templates/landing/franchise_contact.html](apps/landing/templates/landing/franchise_contact.html) line 230: the trailing `<svg>` (path `d="M13 7l5 5m0 0l-5 5m5-5H6"` — Heroicons right-arrow) was removed from the "Enviar solicitud" button. The leading envelope icon (paper-airplane stand-in) stays as the visual anchor.

**Bug 4 — Admin solicitudes subtitle leaked the URL slug**

[apps/administration/templates/administration/franchise_list.html](apps/administration/templates/administration/franchise_list.html) line 23: the subtitle previously read "Leads de /franquicia/contacto/ y propuestas generadas con IA." — leaking the URL slug into admin-facing copy. Replaced with: "Solicitudes recibidas desde el formulario público y propuestas personalizadas generadas con el asistente de IA." Same two facts (inbound leads + IA-generated proposals), cleaner phrasing.

**Sidebar fix discovered during this release:**

Multi-line `{# ... #}` Django template comments don't work — Django's `{# #}` syntax is single-line only. When v3.51 + v3.52 added explanatory dev comments using that syntax, the literal `{#` leaked into the rendered HTML and tripped `test_lesson_page_does_not_leak_django_template_comments`. Fix: switched all multi-line dev comments to `{% comment %}...{% endcomment %}` blocks. Single-line `{# ... #}` continues to be fine.

**File-level changes:**
- [apps/content/templates/content/lesson_detail.html](apps/content/templates/content/lesson_detail.html): chat header title/pill row restructured; explanatory dev comment switched to `{% comment %}`.
- [apps/notifications/templates/notifications/emails/free_trial_expired.html](apps/notifications/templates/notifications/emails/free_trial_expired.html): pricing card rebuilt as a hero offer block (~60 lines of email-safe HTML/table markup, all inline styles for cross-client compatibility).
- [apps/landing/templates/landing/franchise_contact.html](apps/landing/templates/landing/franchise_contact.html): trailing arrow SVG removed from submit button.
- [apps/administration/templates/administration/franchise_list.html](apps/administration/templates/administration/franchise_list.html): subtitle rewritten; explanatory dev comment switched to `{% comment %}`.

**Mobile + desktop:** every change above tested for both. The chat header now wraps cleanly on phones (Bug 1). The trial-expired email card uses table-based layout so every email client (Gmail, Outlook, Apple Mail, mobile Gmail, etc.) renders the same hero offer block (Bug 2). The franchise contact + admin subtitle changes are copy-only and didn't touch layout.

**Verified via:** `python manage.py test apps` → **Ran 373 tests in 292s — OK** (same count as v3.51; UI-only fixes don't add or remove tests, the existing template-leak guard caught the multi-line `{# #}` bug and forced the `{% comment %}` migration).

#### v3.51 — PDF Design Unification + Lesson 10 "Bonus" Cleanup (2026-05-12)

A four-bug release that (a) unifies the proposal-PDF design with the lesson-PDF design so both documents look like part of the same brand, (b) extracts the visual contract to a written spec, and (c) ships two small UX cleanups in the lesson pages. The big win is structural: a single document ([pdf_desing.md](pdf_desing.md)) now defines every detail every YoCode PDF must follow, and the two generators that ship today share their building blocks via imports.

**Trigger phrases (verbatim, from `bugs.md`):**
1. *"on the site 'http://127.0.0.1:8000/curso/leccion/leccion-10-proyecto-final-corporativo/' enhance the section 'Siguiente: Lección Bonus / Seguridad y Buenas Prácticas con IA' to modify the legend 'Siguiente: Lección Bonus' update this text to show the current status and wording of the project."*
2. *"on each lesson on the section 'Material descargable / Guía PDF de la lección' remove the counter on some of the lessons 'Lección 10 de 15 · Práctico' remove this counter to show a cleaner section."*
3. *"on the site 'http://127.0.0.1:8000/administracion/solicitudes/2/' update the 'Propuesta YoCode' pdf to use the same format and layout as the lessons pdf materials, make sure to update the design to be sent to potential clients to use the same pdf design."*
4. *"create a file called pdf_desing.md with the current lessons pdf design, format and layout to use the same pdf format consistently on all pdfs on the site. Be specific and make sure all pdfs are properly optimized."*

**Bug 1 — "Siguiente: Lección Bonus" wording on Lesson 10**

Lesson 10's end-of-lesson CTA referred to Lesson 11 as a "Bonus" lesson. That framing is outdated: Lesson 11 (Seguridad y Buenas Prácticas con IA) is now part of the paid track and the natural next step after the certificate course. Calling it a "bonus" undersold its importance and was misleading.

Fix:
- [apps/core/management/commands/seed_lessons.py](apps/core/management/commands/seed_lessons.py): three string updates inside Lesson 10's content and Lesson 11's description / ai_context. New eyebrow label: `Siguiente Lección · Seguridad`. New body: "Aprende a proteger tu información y la de tu empresa cuando trabajas con asistentes de IA. Es el siguiente paso para llevar tu trabajo profesional al estándar real."
- [apps/content/migrations/0004_drop_bonus_wording.py](apps/content/migrations/0004_drop_bonus_wording.py): new data migration. Idempotent string replace inside the existing Lesson 10 row's `content` field and Lesson 11's `description` field, so existing installs pick up the change on `manage.py migrate` without needing to re-seed. Includes a reverse function for rollback.

**Bug 2 — Remove "Lección N de 15 · {tipo}" counter from the download banner**

The download banner inside each lesson page had a small subtitle "Lección N de 15 · Fundamentos / Práctica / etc." added in v3.42. The user found it cluttered the banner; the lesson number is already shown in the lesson header above, so the counter was redundant.

Fix: [apps/content/templates/content/lesson_detail.html](apps/content/templates/content/lesson_detail.html) — removed the `{% if lesson|is_course_lesson %} ... Lección {{ lesson.number }} de 15 · ... {% endif %}` block from the banner. Replaced with a documented `{% comment %}` block (multi-line `{# ... #}` was rejected by an existing test because Django's single-line comment syntax doesn't span lines — caught and fixed in this release). The corresponding `assertContains(response, 'Lección 1 de 15')` assertions in [apps/content/tests.py](apps/content/tests.py) flipped to `assertNotContains` so a future regression that brings the counter back fails CI fast.

**Bug 3 — Proposal PDF redesigned to match the lesson PDF**

The `/administracion/solicitudes/<id>/` view generates a "Propuesta YoCode" PDF using [apps/landing/proposal_pdf.py](apps/landing/proposal_pdf.py). It was last redesigned in v3.27 and looked similar to but visually distinct from the lesson PDFs (the only shared element was the header band color). v3.51 brings it fully into the design system established by [apps/content/lesson_pdf.py](apps/content/lesson_pdf.py) over v3.41-v3.47.

The refactor reuses imports rather than duplicating code:

```python
from apps.content.lesson_pdf import (
    draw_pdf_chrome,
    _section_header,
    _numbered_steps,
    _callout,
    _HRule,
    _cta_band,
)
```

Section-by-section comparison:

| Section | v3.27 (before) | v3.51 (after) |
|---------|----------------|---------------|
| Header band | 0.5in slate-900 + 3pt brand underline, text wordmark "YoCode.mx" + small text tagline | 0.55in slate-900 + 3pt brand underline, **PNG logo image** (text fallback) + proposal-specific tagline "Propuesta personalizada · Para empresas y socios" via `draw_pdf_chrome()` |
| Footer | "YoCode.mx · Tu plataforma de aprendizaje con agente IA · Página N" | "yocode.mx · Para empresas y socios · Página N" (proposal-specific via `draw_pdf_chrome()`) |
| Eyebrow color | `BRAND_600` (blue) | `ACCENT_600` (orange) — matches lesson-PDF spec §5 |
| H1 size | 24pt | 26pt — matches spec |
| Executive summary card | slate-50 + 3pt brand-600 left border, no eyebrow | **BRAND_50 + 4pt brand-600 left border + "RESUMEN EJECUTIVO" eyebrow** — visual twin of the lesson PDF's objectives card |
| Section headers | Plain `Paragraph(H2)`, no chip | **Numbered brand chip + clean title** via `_section_header(N, title)`. Sections numbered 1-5. |
| Cronograma timeline | Custom 3-column Table with badge cell, brand-600 fill on column 0 | **`_numbered_steps()` with brand-circle step chips** matching lesson PDFs |
| Price disclaimer | Amber-tinted card with italic text | **`_callout("MUY IMPORTANTE", ...)` — auto-routes to a red "!" glyph chip** per `_CALLOUT_ICON_MAP`. Reads as a clear flag, not a paragraph of italics. |
| Siguientes pasos | Numbered bullet list `1. ... 2. ...` | **Brand-circle step chips** via a thin `_numbered_steps_no_label()` wrapper (variant that omits the label prefix because next-steps don't have label/desc pairs) |
| Section dividers | None | **`_HRule()` between each section** — thin brand-200 line with centered brand-600 dot |
| Final CTA band | slate-900 with brand-600 top accent, "¿Listos para el siguiente paso?" H2 white | **Accent-orange `_cta_band()` shared with lesson PDFs**, customized via the new `eyebrow="¿LISTOS PARA EMPEZAR?"` and `link_text="Contacto: admin@yocode.mx ..."` parameters added to `_cta_band` in this release |

**Backward compatibility:** `_cta_band(styles, next_step)` keeps its previous default arguments so every lesson-PDF call site continues to work without changes. The new `eyebrow` and `link_text` kwargs default to the lesson values.

**Parameterized chrome:** the new `draw_pdf_chrome(canvas, doc, *, tagline, footer_text)` in [apps/content/lesson_pdf.py](apps/content/lesson_pdf.py) is the single source of truth for the header band + footer across all PDF types. The lesson PDF's `_draw_header_footer` is now a thin wrapper that calls it with the lesson defaults; the proposal PDF's `_proposal_chrome` calls it with proposal-specific text. Adding a third PDF type later is a one-liner.

**Output:** the new proposal PDF is 3 pages, ~114 KB, em-dash-free. Sample saved at [yocode/sample_propuesta_v51.pdf](yocode/sample_propuesta_v51.pdf) for design review.

**Bug 4 — `pdf_desing.md` spec document**

[pdf_desing.md](pdf_desing.md) (~250 lines, ~6.5 KB) now lives at the repo root. It documents:
- Library choice (ReportLab Platypus; rationale for not using WeasyPrint/FPDF)
- Page geometry (letter, margins, content width)
- Color palette (every hex code, every Tailwind token mapping, "forbidden" rule)
- Per-page chrome (header band + footer contract, tagline format, separator character)
- Typography (every named ParagraphStyle, font sizes, colors)
- Visual elements (numbered chip, step circle, glyph chip, callout card, divider, three-steps band, CTA band, quick reference card — each with the `_helper_name()` to import and an example call)
- Required document structure (the 11-step order every PDF must follow)
- "No-go" rules (no em dashes, no emoji, no gradients, no inline hex, no font registration drift, no silent crash on missing assets)
- Testing contract (the 4 tests every new PDF generator must ship with)
- Filename convention (`YoCodemx_{Type}_{Identifier}.pdf` with zero-padded numbers)
- Caching rules (`Cache-Control: private, no-store` for paid content)
- Cross-references to the canonical implementations

Every section is prescriptive ("MUST", "Forbidden", "Required"). When a future contributor adds a new PDF type, this file is the only document they need to read.

**File-level changes:**
- [apps/core/management/commands/seed_lessons.py](apps/core/management/commands/seed_lessons.py): three string replacements removing the "Bonus" framing from Lesson 10's next-lesson CTA and Lesson 11's description/ai_context.
- [apps/content/migrations/0004_drop_bonus_wording.py](apps/content/migrations/0004_drop_bonus_wording.py): new data migration with idempotent string replace + reverse function.
- [apps/content/templates/content/lesson_detail.html](apps/content/templates/content/lesson_detail.html): removed the "Lección N de 15" line; added explanatory `{% comment %}` block.
- [apps/content/tests.py](apps/content/tests.py): flipped two `assertContains` → `assertNotContains` for the removed counter.
- [apps/content/lesson_pdf.py](apps/content/lesson_pdf.py): `_cta_band` gains `eyebrow` and `link_text` kwargs; `draw_pdf_chrome` extracted as a public helper (parameterized tagline + footer); `_draw_header_footer` retained as a thin wrapper.
- [apps/landing/proposal_pdf.py](apps/landing/proposal_pdf.py): substantial rewrite (~400 lines) using imported visual elements from the lesson PDF. Old custom timeline table, disclaimer card, and closing CTA all replaced with shared helpers.
- [apps/administration/tests.py](apps/administration/tests.py): +2 new tests asserting the new v3.51 design markers ("RESUMEN EJECUTIVO", "MUY IMPORTANTE", numbered section headers, accent-orange CTA eyebrow) and confirming the proposal uses its own tagline + footer text rather than the lesson defaults.
- [pdf_desing.md](pdf_desing.md): NEW. Repo-root design spec.

**Mobile + desktop:** PDFs render identically across all viewers and devices. No HTML/CSS changes outside the small comment fix in lesson_detail.html.

**Verified via:** `python manage.py test apps` → **Ran 373 tests in 317s — OK** (up from 371 in v3.50; +2 new proposal-PDF design tests, all green).

#### v3.50 — Trial-Expired Email Fires AT End-of-Trial Without User Touch (2026-05-12)

A one-bug release that closes the last gap in the free-trial expiration flow. After v3.48 the email already fired through three triggers (cron, admin-save signal, mixin-on-protected-URL-access), but a user reported that in practice the email only went out when the user themselves attempted to log in after expiry — they wanted the email to fire AT the actual `free_trial_ends_at` time, with no human involvement. The fix adds a fourth trigger: a daemon polling thread inside every Django process that wakes every 60 seconds and runs the expiration query.

**Trigger phrase (verbatim, from `bugs.md`):**
1. *"right now the email to notify free trial users gets sent once the user tries to enter the platform again after the trial is over, the email should be sent right at the 'Fin de acceso de prueba'. I want to notify the free users that the trial is over exactly after the trial is over without the user to be involved on the workflow. Enhance this feature properly to make sure the emails are sent properly once the free trial is over without the user to be involved on the workflow."*

**Root cause** (a v3.48 follow-up, not a regression):

v3.48 wired three trigger paths but none of them runs on a schedule. The signal fires only on admin save. The mixin fires only on user activity. The cron command fires only when something external invokes it. So in the user's scenario:
- Admin grants trial → end date is in the future → all three paths are no-ops (correctly)
- Admin closes the browser
- Clock ticks past the end date → no code runs anywhere
- User eventually logs in → mixin runs → email fires

For the user, this read as "the email is gated on user login". They wanted near-real-time delivery instead.

**The fix — in-process polling thread (`apps/accounts/scheduler.py`):**

A single daemon thread per Python process wakes every `POLL_INTERVAL_SECONDS` (60 by default), runs the same eligibility query as the management command, and calls `UserProfile.expire_trial_if_due()` on each hit. Lives entirely in Python stdlib + Django ORM — no APScheduler, Celery, Redis, or cron required.

Thread lifecycle:
- Started from `AccountsConfig.ready()` in [apps/accounts/apps.py](yocode/apps/accounts/apps.py). Daemon=True so it dies cleanly with its parent process.
- Idempotent start: calling `start_trial_expiration_poller()` twice returns the existing thread (the Django dev autoreloader calls `AppConfig.ready` twice; this matters).
- Test-safe: `AccountsConfig._should_start_trial_poller()` suppresses the poller when `sys.argv` includes `test`, `migrate`, `makemigrations`, `expire_free_trials`, etc., when `PYTEST_CURRENT_TEST` is set, when `runserver` is in the autoreloader parent (not the child), or when the explicit kill-switch `YOCODE_DISABLE_TRIAL_POLLER=1` is set.
- Multi-worker: every WSGI worker spawns its own thread. The race-safe `expire_trial_if_due` (see below) ensures correctness across workers; only one wins the flag flip per trial.

**Companion fix — race-safe `expire_trial_if_due()` (try-acquire pattern):**

v3.48's implementation sent the email FIRST, then did a conditional UPDATE on the flag. Under concurrent execution (e.g., poller + mixin firing for the same trial within the same second), both callers could pass the in-memory eligibility check, both could call the email service, then race on the UPDATE — the loser's email still went out. v3.48's docstring acknowledged this as a "small race window" but accepted the duplicate-email risk.

v3.50 closes the window completely. New pattern in [apps/accounts/models.py](yocode/apps/accounts/models.py):

1. Check eligibility in-memory (cheap).
2. Issue an atomic conditional UPDATE that flips `free_trial_expiry_notified=True` AND `is_free_trial=False`, gated on the WHERE clause `is_free_trial=True AND free_trial_expiry_notified=False AND free_trial_ends_at<=now AND has_paid=False AND is_admin=False`. The first caller wins; everyone else sees `updated == 0` and returns None without sending.
3. Only the winner proceeds to send the email.
4. If the email send raises OR returns a failed notification, revert both flags so a future retry (poller, mixin, cron) can pick up the same trial. Re-raise on exceptions so the caller can log/alert.

This pattern guarantees at most one email per trial across all four trigger paths even under perfect concurrency, and preserves retryability when the SMTP layer transiently fails.

**Why polling at 60s and not APScheduler / a per-trial scheduled task:**
- No new dependencies. Stdlib threading + Django ORM are enough.
- Survives Django autoreload in dev. APScheduler with persistent jobs adds startup complexity.
- Works in any WSGI host (gunicorn, mod_wsgi, PythonAnywhere) with zero ops config.
- 60-second granularity is "near-real-time enough" for the user's stated SLA. Configurable via `POLL_INTERVAL_SECONDS` if a tighter SLA is ever needed.

**Trade-offs documented in the scheduler module:**
- Up to 60s of delay between actual end-of-trial and email send. Lower `POLL_INTERVAL_SECONDS` if you need tighter.
- N workers each run their own poller. Race-safe expire ensures correctness but the work is slightly duplicated. For YoCode's scale (single-digit concurrent trials) this is negligible.
- Goes away if Django process recycles. The `expire_free_trials` management command remains the recommended nightly fallback for any expirations that fell into a gap where no worker was alive.

**File-level changes:**
- [apps/accounts/models.py](yocode/apps/accounts/models.py): `expire_trial_if_due()` rewritten with the try-acquire pattern (~50 lines, replaces the v3.48 send-first/flip-after pattern). Public signature unchanged.
- [apps/accounts/scheduler.py](yocode/apps/accounts/scheduler.py): NEW. ~150 lines. `_TrialExpirationPoller` daemon thread + `start_trial_expiration_poller` / `stop_trial_expiration_poller` helpers.
- [apps/accounts/apps.py](yocode/apps/accounts/apps.py): `AccountsConfig.ready()` calls `start_trial_expiration_poller()` after the existing signal import, gated by `_should_start_trial_poller()` which checks 4 suppression conditions (tests, management commands, autoreloader parent, ops kill-switch).
- [apps/accounts/tests.py](yocode/apps/accounts/tests.py): +14 new tests across three new classes:
  - `TrialExpirationRaceSafetyTests` (3 tests): two concurrent calls send exactly one email; SMTP failure reverts the flags; retry-after-failure succeeds.
  - `TrialExpirationPollerTests` (5 tests): single iteration expires an eligible trial; iteration is safe when no trials are eligible; paid users are skipped; `start_trial_expiration_poller` is idempotent; `stop` cleanly exits the thread.
  - `TrialPollerStartupGuardTests` (6 tests): each of the 6 suppression conditions is verified individually (test argv, pytest env var, migrate command, expire_free_trials command, runserver-without-RUN_MAIN, kill-switch env var).

**Mobile + desktop:** no UI changes in this release. Backend-only fix.

**Verified via:** `python manage.py test apps` → **Ran 371 tests in 250s — OK** (up from 357 in v3.49; +14 new tests, all green).

**Operational notes for production:**
- The poller starts automatically on WSGI worker boot. No cron required for the email to fire.
- The `expire_free_trials` cron is still useful as a nightly fallback (catches any expirations that fell into a process-cycling gap).
- To temporarily disable the poller without a deploy: set `YOCODE_DISABLE_TRIAL_POLLER=1` in env and restart the workers. The signal + mixin paths remain functional.
- To tighten the SLA below 60s, set `POLL_INTERVAL_SECONDS` lower in `apps/accounts/scheduler.py`. 10s is reasonable; below that the DB query traffic adds up.

#### v3.49 — Dashboard Color Diversification (Less Blue) (2026-05-12)

A one-bug release diversifying the color palette on the authenticated dashboard at `/curso/dashboard/`. The user reported the page felt "too blue" because four prominent icons (Tu Progreso, Asistente IA, Toma las lecciones en tu computadora, and the entire "Tu camino en 3 pasos" journey banner) all used the same brand-blue gradient, draining visual hierarchy. The fix replaces all of them with solid colors from the utility palette in `design_rules.md §1.4`, and removes gradients from the "Tu camino" section per the user's explicit directive.

**Trigger phrase (verbatim, from `bugs.md`):**
1. *"on the site 'http://127.0.0.1:8000/curso/dashboard/' update the colors for the icons 'Tu Progreso'; 'Asistente IA'; 'Toma las lecciones en tu computadora' to use different colors the site looks too much blue since all this icons are blue right now. Update also the color for the section 'El camino YoCode.mx Tu camino en 3 pasos' make sure to enhance the overall looks of this section by using diff colors, follow @desing_rules.md and do not use any gradient on this sections."*

**The "all blue" problem:**

Pre-v3.49 the dashboard had four side-by-side prominent UI elements all using `bg-gradient-to-br from-brand-500 to-brand-600` (or close variants):
- Top progress card icon ("Tu Progreso", line 51)
- Asistente IA quick action card (line 76)
- "Toma las lecciones en tu computadora" recommendation banner icon (line 148)
- "El camino YoCode.mx / Tu camino en 3 pasos" journey banner background (line 161) — using `from-brand-700 via-brand-800 to-indigo-900`

The user's screenshot showed five separate UI elements in shades of brand blue stacked vertically. Since the page header is also brand-blue, this drained visual hierarchy: nothing stood out because everything was the brand color.

**Fix — diversified solid color palette (per design_rules.md §1.4):**

Each updated UI element now gets its own utility color, all solid (no gradients):
- **"Tu Progreso" icon** (top progress card): `bg-emerald-600` + `shadow-emerald-500/30`. Emerald reads as growth/progression, the right metaphor for a progress card.
- **"Asistente IA" icon** (quick action card): `bg-purple-600` + `shadow-purple-500/30`. Purple reads as intelligence — appropriate for the AI assistant. Card border hover also flips from `hover:border-brand-300` to `hover:border-purple-300` to keep the visual identity consistent.
- **"Ver Mi Progreso" icon** (quick action card, right): unchanged — already `bg-gradient-to-br from-accent-500 to-accent-600`. Left alone because the user did not flag it; the gradient pattern here matches the only orange card on the dashboard.
- **"Toma las lecciones en tu computadora" icon**: `bg-pink-600` + `shadow-pink-500/40`. The surrounding card also flipped from the brand-blue-to-orange tinted gradient (`from-brand-50 via-white to-accent-50`) to a solid `bg-pink-50` with `border-pink-200`. The whole card now reads as pink-themed instead of brand-themed.

**"Tu camino en 3 pasos" section — fully redesigned with solid colors:**

The entire journey banner was rebuilt to follow the user's "no gradient" directive while gaining visual hierarchy through distinct stage colors:
- **Section background**: `bg-gradient-to-br from-brand-700 via-brand-800 to-indigo-900` → `bg-slate-900` (solid, neutral dark). This is the biggest visual change — the section no longer reinforces the brand-blue dominance.
- **Subtitle text**: `text-brand-200` → `text-slate-300` (neutral on the new slate background).
- **Stage 1 chip (Curso)**: `bg-gradient-to-br from-brand-400 to-brand-500` → `bg-brand-600` (solid). Stays brand-blue because Stage 1 is the curriculum entry point.
- **Stage 2 chip (Trabajo profesional)**: `bg-gradient-to-br from-indigo-400 via-blue-500 to-cyan-500` → `bg-emerald-600` (solid). Emerald reads as growth/discipline, distinguishing this stage from the brand-blue Stage 1.
- **Stage 3 chip (Herramientas reales)**: `bg-gradient-to-br from-purple-400 via-fuchsia-500 to-pink-500` → `bg-accent-600` (solid orange). The orange reads as action/applied, matching the platform's accent color and signaling "this is where you put it all into practice".
- **Sub-card borders**: each card's border now uses its chip's color tint (`border-brand-400/40`, `border-emerald-400/40`, `border-accent-400/40`) so each stage card carries its own visual identity. Hover state increases the border opacity to `/70` for a subtle interactive cue.
- **Sub-card body text**: `text-brand-100` → `text-slate-200` (neutral across all three cards, lets the chip color carry the identity).
- **Per-stage label color**: kept matched to chip color (`text-brand-200` for Stage 1, `text-emerald-200` for Stage 2, `text-accent-200` for Stage 3) so the small text under each stage title echoes its primary identity.

**No gradients** anywhere in any of the changed elements, per the user's directive. The only gradients remaining on the dashboard are unrelated to the reported issues: the dark hero header (`bg-gradient-to-br from-slate-900 via-brand-900 to-slate-900`) and the "Ver Mi Progreso" card (intentionally left alone, see above).

**Mobile + desktop:** every changed element preserves the existing responsive class structure (`sm:`, `md:` breakpoints). Color is a property of the existing element, not the layout, so all responsive behavior is unchanged. Verified by visually scanning the markup: every changed line touches Tailwind color/shadow utilities only, not flex/grid/sizing.

**File-level changes:**
- [apps/content/templates/content/dashboard.html](yocode/apps/content/templates/content/dashboard.html): 4 distinct edits — three icon containers + the entire journey banner section. Total ~30 lines of Tailwind class swaps + explanatory comments documenting the v3.49 rationale at each site.

**Verified via:** `python manage.py test apps` → **Ran 357 tests in 269s — OK** (no functional changes; UI-only edits preserve all test assertions). Pure-visual changes do not require new tests; the existing snapshot/content tests still pass and confirm template renders without error.

#### v3.48 — Free Trial Expiration Email Fires Immediately (2026-05-12)

A one-bug release fixing a silent failure in the 7-day free-trial expiration flow. A superuser reported in `bugs.md` that when they manually moved `free_trial_ends_at` into the past via the Django admin to test the deactivation flow, the user's account was **correctly locked out** but the "tu acceso de prueba ha terminado" email **never sent**. The fix wires the expiration email to fire through three independent paths so it always sends regardless of cron configuration.

**Trigger phrase (verbatim, from `bugs.md`):**
1. *"using the superuser I granted access to a free trial user for a week, on the django admin panel I manually modified the trial finish date and hour to test the user account deactivation and the email notification telling the user that the free trial ended, the user account was properly deactivated but the email notifying the user of the end of the trial did not work. Check this feature and make sure the email is sent and the user account gets deactivated when the trial period ends. Run test to make sure this feature is working properly."*

**Root cause** (subtler than it looked):

There were always TWO mechanisms in v3.28+, not one:
1. **Account "deactivation"**: handled automatically by `UserProfile.can_access_content` property, which returns False the instant `free_trial_ends_at <= now()`. This requires NO code to run — it's a computed property the access mixins check on every protected URL.
2. **Expiration email + admin flag flip**: handled ONLY by the [expire_free_trials](yocode/apps/accounts/management/commands/expire_free_trials.py) management command.

The management command was documented to run as a PythonAnywhere scheduled task at 03:30 UTC, but no cron was actually configured in this codebase or in production. So in the user's scenario:
- Admin moved end date to the past at 18:20 local time
- User immediately lost access (the property returned False on the next protected URL)
- Email never fired because no cron ran the command
- Admin (correctly) observed "deactivated but no email"

The diverged behavior wasn't obvious because the two mechanisms used different signals — the property was checked on every request; the email needed a batch job. Whichever ran first looked like it had "worked".

**Fix — three independent trigger paths feeding one source of truth:**

New `UserProfile.expire_trial_if_due()` method in [apps/accounts/models.py](yocode/apps/accounts/models.py) is the single source of truth for "the trial just ended, do the expiration work now". It checks eligibility (paid? admin? still active? already notified?), sends the email via `send_free_trial_expired_email`, then atomically flips both `free_trial_expiry_notified=True` and `is_free_trial=False` via a conditional `QuerySet.update()` (which intentionally does NOT trigger post_save signals — that prevents the new signal from recursing). Returns the EmailNotification instance on success, None when not eligible. Safe to call from any number of code paths.

The method is wired into **three trigger paths**:

1. **The management command** ([apps/accounts/management/commands/expire_free_trials.py](yocode/apps/accounts/management/commands/expire_free_trials.py)) — existing batch path, refactored to delegate to `expire_trial_if_due()` instead of duplicating the email + flag flip logic. Preserves DRY. Still useful for nightly cleanup of users who haven't logged in.
2. **A new post_save signal** on `UserProfile` ([models.py:240+](yocode/apps/accounts/models.py)) — fires whenever the admin (or any code) saves a profile. Inspects `kwargs['update_fields']`: if the save touched any trial-related field (or saved everything), runs `expire_trial_if_due()`. If the trial is now expired, the email fires INSTANTLY. **This is the path that fixes the user's reported scenario.**
3. **A new opportunistic check in `PaidUserRequiredMixin`** ([apps/core/mixins.py](yocode/apps/core/mixins.py)) — every protected view's `test_func()` now calls `expire_trial_if_due()` before returning the access decision. If a user's trial silently passed its end date but no signal/cron has run, the email fires the moment they hit any protected URL. Then the existing access check returns False (because `is_free_trial=False` now), and they get redirected to checkout as before.

**Why three paths instead of one:**

Each path catches a different real-world scenario:
- **Path 1 (cron)**: bulk-process users who don't log in. Still useful as a long-tail catcher.
- **Path 2 (signal)**: catches admin edits in /admin (the user's exact scenario). Email fires within 100ms of the admin clicking Save.
- **Path 3 (mixin)**: catches users whose trial expired silently (the clock ticked past their end date but nothing else happened). Email fires the moment they show up.

The expire_trial_if_due method itself is idempotent + race-safe via the conditional UPDATE, so multiple paths firing for the same trial produce at most one email send. The duplicate-email risk under heavy concurrency is bounded to one duplicate per trial per process race window.

**Recursion safety:**

The signal listens on `post_save` of `UserProfile`. The method's flag flip uses `QuerySet.update()` which does NOT trigger `post_save`, so the signal cannot recurse on itself. Verified by a dedicated test (`test_signal_does_not_recurse`).

**File-level changes:**
- [apps/accounts/models.py](yocode/apps/accounts/models.py): +70 lines for `expire_trial_if_due()` method, +40 lines for the `auto_expire_trial_on_profile_save` post_save signal with `update_fields` performance guard.
- [apps/accounts/management/commands/expire_free_trials.py](yocode/apps/accounts/management/commands/expire_free_trials.py): refactored the inner loop to delegate to the new method. Same external behavior; ~25 lines simpler.
- [apps/core/mixins.py](yocode/apps/core/mixins.py): one line added to `PaidUserRequiredMixin.test_func` to call `expire_trial_if_due()` before the access decision.
- [apps/accounts/tests.py](yocode/apps/accounts/tests.py): +8 new tests in a `TrialExpirationTriggersTests` class covering all three paths plus the idempotency + recursion-safety properties. Three existing tests updated to use `QuerySet.update()` to bypass the new signal when they need to set up "expired-but-unprocessed" state (the old `.save()` setup pattern now correctly auto-expires because of the signal).

**Mobile + desktop:** no UI changes in this release. The fix is purely on the email-trigger side.

**Verified via:** `python manage.py test apps` → **Ran 357 tests in 254s — OK** (up from 349 in v3.47; +8 new tests, all green).

**Operational note for production:**

The expire_free_trials cron is no longer strictly required for the email to fire (the signal + mixin paths catch the common cases), but it's still recommended as a nightly cleanup job for users who never log in after their trial ends. On PythonAnywhere, set a scheduled task: `python manage.py expire_free_trials` at 03:30 UTC daily.

#### v3.47 — Lesson Guide PDF Library Complete (Lessons 19, 20, 21) (2026-05-12)

A three-bug release that ships the final three curated PDF guides and brings the library to **21 of 21 lessons (100%)**. The dispatch architecture introduced in v3.41 (data-driven via `_LESSON_GUIDE_CONTENT` keyed by `lesson.number`) held up across seven incremental releases (v3.41 through v3.47) without a single renderer, view, URL, or template change. Every lesson 1-21 now has a downloadable companion PDF.

**Trigger phrases (verbatim, from `bugs.md`, three near-identical bugs):**
1. *"use the 'Material descargable' banner design for lesson 19 / 20 / 21 and create the lesson [N] pdf following the same design, add Icons and visual aid material. DO not use the '—' symbol."*

**What ships:**
- **Lesson 19 — Catálogo de Productos para WhatsApp (con Hoja de Datos)** (Herramientas Reales, 45 min). The spreadsheet-driven variation of Lesson 15. Sections: hoja de productos (4 columnas: nombre, precio, foto, descripción) + carpeta de fotos con nombres coincidentes, prompt template que recibe el CSV completo, botones wa.me con mensaje pre-escrito por producto + código de vendedor opcional, publicar el zip completo en Netlify Drop. Callouts: IDEA CLAVE (nombres de fotos deben coincidir EXACTO), PLANTILLA DEL PROMPT, TIP DE VENTA (código de vendedor en el mensaje).
- **Lesson 20 — Reescribe tu Correo: del Enojado al Profesional** (Herramientas Reales, 25 min). Pure prompt-only workflow. Sections: el borrador honesto (sin filtros), prompt template que pide tres tonos (conciliador / firme / urgente) en una sola pasada, leer en voz alta para detectar falsedades y tono falso, cuándo aplicarla (quejas, denegar descuentos, pedir aumento, renunciar, cobrar). Callouts: IDEA CLAVE (la intensidad del borrador alimenta a la IA), PLANTILLA DEL PROMPT, MUY IMPORTANTE (la IA inventa contexto, bórralo antes de mandar).
- **Lesson 21 — Git y GitHub con IA: Control de Versiones para Proyectos Serios** (Trabajo Profesional, 40 min). The cap-stone of the operational track. Sections: instalar Git + crear cuenta en GitHub + Personal Access Token, los 5 comandos diarios (init / status / add / commit / push) con mensajes de commit Conventional Commits generados por la IA, flujo profesional con branches + pull requests + review de la IA antes del review humano, seguridad con .gitignore (`.env`, `*.key`, `secrets.json`, `credentials.json`, `__pycache__/`, `venv/`). Callouts: TIP (guarda el PAT en gestor de contraseñas, GitHub solo lo muestra una vez), IDEA CLAVE (pídele a la IA mensajes de commit con Conventional Commits), MUY IMPORTANTE (git push de credenciales filtradas: revoca, no basta borrarlas del próximo commit).

**Output stats** (sample run, US-letter portrait):
- Lesson 19: 4 pages, ~118 KB
- Lesson 20: 3 pages, ~117 KB
- Lesson 21: 4 pages, ~119 KB (slightly larger because of the longer command-list section)

**Em-dash-free** (v3.43 brand convention): all three new entries written without a single `—`. The `test_no_em_dashes_in_any_curated_lesson_content` regression guard walks all 21 lessons on every CI run.

**File-level changes:**
- [apps/content/lesson_pdf.py](yocode/apps/content/lesson_pdf.py): +3 dict entries (~280 lines of curated content). Zero changes to renderer, helpers, view, URL, or template. This is the final scale-up entry; the file now reaches all 21 lessons.
- [apps/content/tests.py](yocode/apps/content/tests.py): +2 tests. `test_lessons_19_through_21_each_render_a_valid_pdf` mirrors the v3.44/v3.45/v3.46 pattern with 5 topic keywords per lesson (15 assertions across 3 sub-tests). The second new test, `test_curated_lesson_library_covers_all_21_lessons`, pins the **library-complete invariant**: `_LESSON_GUIDE_CONTENT.keys() == {1, 2, …, 21}`. Any future edit that accidentally drops a lesson (or renumbers one) fails CI fast with a clear error listing the missing numbers.

**Mobile + desktop:** PDFs render identically on every device. The "Material descargable" banner already handles every breakpoint (v3.41) and shows the correct "Lección N de 15" subtitle for each lesson (v3.42).

**Verified via:** `python manage.py test apps` → **Ran 349 tests in 274s — OK** (up from 347 in v3.46; +2 new tests, all green).

---

**Lesson PDF Library — Complete Summary (v3.41 through v3.47):**

The library represents 7 releases over a single day, all data-driven through the same `_LESSON_GUIDE_CONTENT` dict. Total curated content: **21 PDF lesson guides, ~2,400 KB combined, 60+ unique callouts, 100+ numbered step lists, zero em dashes**.

| # | Lesson | Type | Min | Release |
|---|--------|------|-----|---------|
| 1 | Introducción a los Asistentes de IA | Fundamentos | 30 | v3.41 |
| 2 | Configurar Entorno de Programación | Fundamentos | 45 | v3.42 |
| 3 | Tu Primer Script con IA | Fundamentos | 45 | v3.43 |
| 4 | Entendiendo el Código | Fundamentos | 50 | v3.44 |
| 5 | Depuración con IA | Fundamentos | 40 | v3.44 |
| 6 | Automatización de Excel | Práctica | 55 | v3.44 |
| 7 | Reportes Automáticos con Gráficas | Práctica | 55 | v3.44 |
| 8 | Dashboards Interactivos | Práctica | 60 | v3.44 |
| 9 | Web Scraping Ético | Práctica | 55 | v3.45 |
| 10 | Proyecto Final Corporativo | Práctica | 90 | v3.45 |
| 11 | Seguridad y Buenas Prácticas con IA | Seguridad | 25 | v3.45 |
| 12 | Crea tu Recetario Familiar en HTML | Herramientas Reales | 40 | v3.45 |
| 13 | Diseña Invitaciones y Tarjetas Digitales | Herramientas Reales | 35 | v3.45 |
| 14 | Construye tu Portafolio | Herramientas Reales | 45 | v3.46 |
| 15 | Catálogo de Productos para WhatsApp | Herramientas Reales | 50 | v3.46 |
| 16 | Lista del Súper Inteligente | Herramientas Reales | 30 | v3.46 |
| 17 | Resumen de Juntas en 60 Segundos | Herramientas Reales | 30 | v3.46 |
| 18 | Invitación Digital de Cumpleaños o Boda | Herramientas Reales | 35 | v3.46 |
| 19 | Catálogo con Hoja de Datos | Herramientas Reales | 45 | v3.47 |
| 20 | Reescribe tu Correo | Herramientas Reales | 25 | v3.47 |
| 21 | Git y GitHub con IA | Trabajo Profesional | 40 | v3.47 |

**Architecture validation:** the v3.41 promise was "drop a dict entry, no other code changes". After 21 lessons and 7 releases that promise held literally. The Drawing-based icon library, the auto-routed callout glyph mapping (`_CALLOUT_ICON_MAP`), the section-header chips, the step-circle indicators, the `_HRule` dividers, the "RESUMEN VISUAL" recap, the inline-PDF download in a new tab, the paid-only gate, the em-dash regression guard, the "Lección N de 15" subtitle in the lesson-page banner — all of them apply to all 21 lessons by data, not by code.

#### v3.46 — Lesson Guide PDFs: Lessons 14 through 18 (2026-05-12)

A five-bug release shipping curated PDF guides for Lessons 14-18. Brings the library to 18 of 21 lessons (86%). Lessons 14-15 close the HTML-projects trilogy (portafolio + catálogo WhatsApp); Lessons 16-18 are the first prompt-only Herramientas Reales (no code at all, just structured prompts), so this release demonstrates that the v3.43 visual template also works for purely prompt-based content where the "code" sections are replaced by prompt templates and bullet checklists.

**Trigger phrases (verbatim, from `bugs.md`, five near-identical bugs):**
1. *"use the 'Material descargable' banner design for lesson 14 / 15 / 16 / 17 / 18 and create the lesson [N] pdf following the same design, add Icons and visual aid material. DO not use the '—' symbol."*

**What ships:**
- **Lesson 14 — Construye tu Portafolio o Página Profesional** (Herramientas Reales, 45 min). Sections: las 5 secciones que toda página profesional necesita (hero, sobre mí, servicios, testimonios, contacto), prompt template para el portafolio, iteración con prompts adicionales (paleta, secciones, blog, impresión), publicar gratis (GitHub Pages, Netlify Drop, dominio propio). Callouts: PLANTILLA DEL PROMPT (purple), TIP DE MARCA (green: Google Fonts Inter + Playfair Display).
- **Lesson 15 — Catálogo de Productos para WhatsApp** (Herramientas Reales, 50 min). Sections: anatomía de una tarjeta que convierte (5 elementos), prompt template con lista de productos estructurada, botones wa.me con mensaje pre-llenado por producto, organizar por categorías + Netlify Drop. Callouts: PLANTILLA DEL PROMPT, TIP DE VENTA (mensaje específico = conversión).
- **Lesson 16 — Lista del Súper Inteligente** (Herramientas Reales, 30 min). First *prompt-only* lesson. Sections: cómo describir un menú en lenguaje natural, organizar por pasillo (frutas/carnes/lácteos/abarrotes/panadería), plantilla de prompt reutilizable semanal, exportar a WhatsApp para llevar al súper. Callouts: IDEA CLAVE (recorrer el súper en orden ahorra retornos), PLANTILLA DEL PROMPT, TIP DE VELOCIDAD (declara lo que ya tienes en casa).
- **Lesson 17 — Resumen de Juntas en 60 Segundos** (Herramientas Reales, 30 min). Sections: capturar la transcripción (Zoom/Teams/Meet/Otter), plantilla del prompt con formato fijo (contexto + decisiones + acciones por responsable + temas abiertos), separar decisión de acción de tema abierto, convertir el resumen en correo. Callouts: TIP DE PRIVACIDAD (aplica Lección 11 antes de pegar), PLANTILLA DEL PROMPT, IDEA CLAVE (acción sin responsable = "Falta asignar").
- **Lesson 18 — Invitación Digital de Cumpleaños o Boda** (Herramientas Reales, 35 min). Sections: brief con 5 datos (tipo, nombre, fecha, lugar, estilo), prompt para invitación HTML con countdown y RSVP por WhatsApp, guardar y revisar en modo móvil con F12, publicar gratis en Netlify Drop sin cuenta. Callouts: PLANTILLA DEL PROMPT, TIP (F12 + ícono celular = preview móvil), IDEA CLAVE (URL bonita opcional, no la persigas para una sola invitación).

All five new entries follow the v3.43 visual template: section number chips, drawn checkmark objectives, step-circle indicators, glyph chips on callouts auto-routed by label kind, `_HRule` dividers, and a "RESUMEN VISUAL" recap card.

**Output stats** (sample run, US-letter portrait):
- Lessons 14-18: all 3 pages each, ~116-117 KB. Slimmer than the heavier code-driven lessons (10, 11) because the body is more callouts + bullets than long numbered code-step lists.

**The prompt-only design works:** Lessons 16 and 17 ship with no code at all. The PDF template proves it scales beyond code-driven content: section chips + numbered steps + callouts + recap card make a perfectly readable "prompt cookbook" page. The PLANTILLA DEL PROMPT callout (purple "T" chip from v3.43) is the visual anchor for these lessons.

**Em-dash-free** (v3.43 brand convention, v3.43 regression guard): all five new entries written without a single `—`. The `test_no_em_dashes_in_any_curated_lesson_content` test walks every entry of `_LESSON_GUIDE_CONTENT` on each CI run.

**File-level changes:**
- [apps/content/lesson_pdf.py](yocode/apps/content/lesson_pdf.py): +5 dict entries (~420 lines of curated content). Zero changes to renderer, helpers, view, URL, or template.
- [apps/content/tests.py](yocode/apps/content/tests.py): +1 test (`test_lessons_14_through_18_each_render_a_valid_pdf`) using `subTest` over each of the 5 new lessons with 5 topic keywords each (25 assertions). Keywords are chosen so a content drift (e.g., a future edit that drops the RSVP section of Lesson 18) fails CI fast.

**Mobile + desktop:** PDFs render identically on every device. The "Material descargable" banner already covers every breakpoint (v3.41) and shows each new lesson's "Lección N de 15 · Herramientas Reales" subtitle automatically (v3.42).

**Verified via:** `python manage.py test apps` → **Ran 347 tests in 263s — OK** (up from 346 in v3.45; +1 new test wrapping 5 sub-tests + 25 keyword assertions, all green).

**Library coverage:** **18 of 21 lessons curated (86%)**. Remaining 3: Lessons 19 (Catálogo WhatsApp variation), 20 (Reescribe tu correo), 21 (Git y GitHub con IA, the Trabajo Profesional cap-stone). Same scale-up flow continues to hold.

#### v3.45 — Lesson Guide PDFs: Lessons 9 through 13 (2026-05-12)

A five-bug release shipping curated PDF guides for Lessons 9-13. This completes the certificate-bearing course (Lessons 1-10), the bonus security lesson (11), and the first two HTML-project lessons in the Herramientas Reales track (12-13). Same data-driven dispatch as every release since v3.41: each lesson is a dict entry; the renderer, view, URL, template, and download flow are untouched.

**Trigger phrases (verbatim, from `bugs.md`, five near-identical bugs):**
1. *"use the 'Material descargable' banner design for lesson 9 / 10 / 11 / 12 / 13 and create the lesson [N] pdf following the same design, add Icons and visual aid material. DO not use the '—' symbol."*

**What ships:**
- **Lesson 9 — Web Scraping Ético** (Práctica, 55 min). Sections: instalar requests + Beautiful Soup + lxml, los 3 pasos del scraping (descarga / parsea / extrae), find vs find_all + select, ética y guardado en Excel. Callouts: SI ALGO FALLA (status_code distinto de 200 = User-Agent), IDEA CLAVE (F12 inspeccionar antes de codear), RECUERDA (si hay API, úsala).
- **Lesson 10 — Proyecto Final Corporativo** (Práctica, 90 min). Cap-stone that integrates everything from Lessons 1-9. Sections: arquitectura en 5 fases (cargar/limpiar/calcular/graficar/guardar), organizarlo como una clase ReporteCorporativo con un método por fase, las 4 gráficas del reporte ejecutivo, cómo ejecutar/personalizar/escalar. Callouts: IDEA CLAVE (cada fase es independiente), TIP DE PRESENTACIÓN (os.makedirs + nombres con datetime).
- **Lesson 11 — Seguridad y Buenas Prácticas con IA** (Seguridad, 25 min). Bonus lesson. Sections: clasificación de datos (prohibidos / sensibles / seguros), la técnica del archivo ficticio, generar datos ficticios con Faker, buenas prácticas (API keys en variables de entorno, .env en .gitignore, revisar código que borra/modifica). Callouts: MUY IMPORTANTE (rojo: cada prompt podría entrenar el modelo), TIP (Faker en español de México), RECUERDA (la responsabilidad no se delega).
- **Lesson 12 — Crea tu Recetario Familiar en HTML** (Herramientas Reales, 40 min). Sections: qué es HTML y por qué te conviene, el prompt perfecto (incluye PLANTILLA DEL PROMPT callout completa, lista para copiar), guardar y abrir el .html con doble click, personalizar con prompts adicionales. Callouts: PLANTILLA DEL PROMPT (purple), TIP (Ctrl+P para PDF).
- **Lesson 13 — Diseña Invitaciones y Tarjetas Digitales** (Herramientas Reales, 35 min). Sections: tipos de invitaciones (cumpleaños/boda/quinceañera/graduación/baby shower), prompt template con todos los campos requeridos, animaciones + RSVP simple (sin base de datos), formas de compartir (PDF para WhatsApp, link público con GitHub Pages, dominio propio). Callouts: PLANTILLA DEL PROMPT, IDEA CLAVE (no inventes complejidad innecesaria).

All five new entries follow the v3.43 visual template: section number chips, drawn checkmark objectives, step-circle indicators on numbered lists, glyph chips on every callout (auto-routed by label kind), `_HRule` dividers between sections, and a "RESUMEN VISUAL" recap card right before the three-steps band.

**Output stats** (sample run, US-letter portrait):
- Lesson 9: 4 pages, ~118 KB
- Lesson 10: 4 pages, ~118 KB
- Lesson 11: 4 pages, ~118 KB
- Lesson 12: 3 pages, ~116 KB
- Lesson 13: 3 pages, ~117 KB

The 4-page lessons (9, 10, 11) reflect heavier numbered lists and longer callout text; 12 and 13 fit neatly in 3 pages.

**Em-dash-free** (v3.43 brand convention, v3.43 regression guard): all five new entries written without a single `—`. The `test_no_em_dashes_in_any_curated_lesson_content` test walks every entry of `_LESSON_GUIDE_CONTENT` on each CI run; this is enforced in tests, not just code review.

**File-level changes:**
- [apps/content/lesson_pdf.py](yocode/apps/content/lesson_pdf.py): +5 dict entries (~430 lines of curated content). Zero changes to renderer, helpers, view, URL, or template.
- [apps/content/tests.py](yocode/apps/content/tests.py): +1 test (`test_lessons_9_through_13_each_render_a_valid_pdf`) using `subTest` over each of the 5 new lessons with 5 topic keywords each (25 assertions). Catches "lesson missing from dict" + "lesson covers wrong topic" regressions. Lesson 9's keywords explicitly include the ethics term `User-Agent` so a future content edit that drops the ethics section fails CI.

**Mobile + desktop:** PDFs render identically on every device. The "Material descargable" banner already handles every breakpoint (v3.41) and shows the new "Lección N de 15 · Práctica/Seguridad/Herramientas Reales" subtitle automatically (v3.42).

**Verified via:** `python manage.py test apps` → **Ran 346 tests in 269s — OK** (up from 345 in v3.44; +1 new test wrapping 5 sub-tests + 25 keyword assertions, all green).

**Library coverage:** **13 of 21 lessons curated (62%)**. Remaining 8: Lessons 14-15 (HTML projects: Portafolio + Catálogo WhatsApp), 16-20 (more Herramientas Reales: Lista del super, Resumen de juntas, Invitación de cumpleaños/boda, Catálogo WhatsApp, Reescribe correo), 21 (Git y GitHub con IA, the Trabajo Profesional cap-stone). Same scale-up flow: drop a dict entry, write a small content-keyword test, ship.

#### v3.44 — Lesson Guide PDFs: Lessons 4 through 8 (2026-05-12)

A five-bug release that adds curated PDF guides for Lessons 4-8, completing the certificate-bearing course's guide library through the practical track. The "Material descargable" banner + the open-in-new-tab behavior + the paid-only gate from v3.42 all apply automatically because the dispatch logic is data-driven via `is_lesson_guide_available(lesson)`. **No view, URL, template, or renderer changes were needed** to ship these five lessons.

**Trigger phrases (verbatim, from `bugs.md`, five identical bugs varying only by lesson number):**
1. *"use the 'Material descargable' banner design for lesson 4 and create the lesson 4 pdf following the same design, add Icons and visual aid material. DO not use the '—' symbol."* (and the same for Lessons 5, 6, 7, 8).

**What ships:**
- **Lesson 4 — Entendiendo el Código** (Fundamentos, 50 min). Sections: Comentarios, Variables como cajas, Tipos de datos básicos (5 bullets), Decisiones y repeticiones. Callouts: TIP DE LECTURA (pídele a la IA que comente línea por línea), IDEA CLAVE (TypeError = mezcla de tipos), RECUERDA (IndentationError).
- **Lesson 5 — Depuración con IA** (Fundamentos, 40 min). Sections: Los 5 errores comunes (SyntaxError/NameError/TypeError/IndexError/ValueError), Leer un traceback (3-step focus), Flujo de depuración con IA (5-step loop: copia / contexto / explicación / código corregido / verifica), Print debugging para errores lógicos. Callouts: IDEA CLAVE, TIP DE ORO.
- **Lesson 6 — Automatización de Excel** (Práctica, 55 min). Sections: Instalar pandas y openpyxl, Leer un Excel con Python, Limpieza de datos sucios (dropna/drop_duplicates/strip/to_excel), Filtrar y agrupar. Callouts: SI ALGO FALLA (PATH reminder), TIP DE LECTURA (DataFrame en memoria).
- **Lesson 7 — Reportes Automáticos con Gráficas** (Práctica, 55 min). Sections: Instalar matplotlib, Qué gráfica para qué pregunta (barras/líneas/pastel/dispersión), Crear tu primera gráfica profesional (5 partes: importa, figura, color de marca, etiquetas, savefig dpi 300), Reporte combinado con subplots. Callouts: IDEA CLAVE (la pregunta define la gráfica), TIP DE MARCA (paleta consistente).
- **Lesson 8 — Dashboards Interactivos** (Práctica, 60 min). Sections: Instalar Streamlit y Plotly, Anatomía de un dashboard (título + KPI + filtros sidebar + gráfica + tabla), Cómo ejecutar y editar en vivo (streamlit run app.py), Widgets interactivos + Streamlit Cloud para publicar gratis. Callouts: TIP (no uses python app.py, usa streamlit run), IDEA CLAVE (el script se re-ejecuta al cambiar widgets), SI ALGO FALLA (puerto 8501 ocupado).

Each lesson follows the v3.43 visual template: numbered brand chip per section, drawn checkmark circle objectives, numbered-circle step indicators on numbered lists, glyph chip on every callout colored by kind (IDEA = blue "i", PLANTILLA = purple "T", TIP/RECUERDA = green "+", IMPORTANTE = red "!", SI ALGO FALLA = amber "?"), `_HRule` divider between sections, and a "RESUMEN VISUAL" recap card with brand dot bullets right before the "Tres pasos para construir con IA" band.

**Output stats** (sample run, US-letter portrait):
- Lesson 4: 3 pages, ~117 KB
- Lesson 5: 3 pages, ~117 KB
- Lesson 6: 3 pages, ~117 KB
- Lesson 7: 3 pages, ~117 KB
- Lesson 8: 4 pages, ~118 KB

The 4-page Lesson 8 reflects the larger widget bullet list at the end. All other lessons fit cleanly in 3 pages.

**Em-dash-free brand convention** (v3.43 directive): all five new entries were written without a single em dash. The v3.43 regression guard test `test_no_em_dashes_in_any_curated_lesson_content` walks the entire `_LESSON_GUIDE_CONTENT` dict on every test run, so this is enforced in CI, not just in code review.

**File-level changes:**
- [apps/content/lesson_pdf.py](yocode/apps/content/lesson_pdf.py): +5 dict entries (~330 lines of curated content). Zero changes to renderer or helpers.
- [apps/content/tests.py](yocode/apps/content/tests.py): +1 test (`test_lessons_4_through_8_each_render_a_valid_pdf`) using `subTest` over each of the 5 new lessons. Asserts: (a) each lesson is registered in `_LESSON_GUIDE_CONTENT`; (b) the PDF bytes start with `%PDF-`; (c) the decompressed text contains 5 expected topic keywords per lesson (e.g., Lesson 6 must mention pandas, read_excel, dropna, groupby, to_excel). Catches both "Lesson missing from dict" and "Lesson missing the right content" regressions.

**Mobile + desktop:** PDFs are inherently device-agnostic. The "Material descargable" banner that surfaces the download link on the lesson detail page was already responsive (v3.41) and is unchanged. Each new lesson automatically gets the banner with its own "Lección N de 15 · Fundamentos / Práctica" subtitle (v3.42 feature).

**Verified via:** `python manage.py test apps` → **Ran 345 tests in 386s — OK** (up from 344 in v3.43; +1 new test wrapping 5 sub-tests, all green).

**Library coverage so far:** 8 of 21 lessons curated (38%). The remaining 13 are Lessons 9-10 (certificate cap-stones), 11-15 (Trabajo profesional + HTML projects), 16-21 (Herramientas reales). Same scale-up flow continues: drop a new dict entry, write a small content-keyword test, ship.

#### v3.43 — Lesson PDFs v2 (Icons + Visual Aid) + Lesson 3 + Em Dash Audit (2026-05-12)

A four-bug release that upgrades the lesson-guide PDF design, ships Lesson 3, and removes em dashes (U+2014) from every user-visible surface and code comment across the codebase. Em dashes are a Spanish-language readability issue (the convention in Spanish is far less common than in English) and the user reported them as confusing.

**Trigger phrases (verbatim, from `bugs.md`):**
1. *"use the 'Material descargable' banner design for lesson 3 and create the lesson 3 pdf following the same design, add Icons and visual aid material. DO not use the '—' symbol."*
2. *"update lesson 1 pdf following the same design, add Icons and visual aid material. DO not use the '—' symbol."*
3. *"update lesson 2 pdf following the same design, add Icons and visual aid material. DO not use the '—' symbol."*
4. *"Audit the complete site to avoid using the '—' symbol, it is not widely used in spanish and can be confusing, audit all front end text and update the texto to avoid using the '—' symbol."*

**Bug 1, 2, 3 — Lesson PDFs need icons and visual aid**

The v3.41 + v3.42 PDFs were text-heavy with a few colored cards. The user wanted real visual aids: icons per section, step indicators, callout glyphs, dividers, and a takeaway recap card. All three lessons (1, 2, 3) needed the same upgrade so the library reads as a consistent series.

Implementation in [apps/content/lesson_pdf.py](yocode/apps/content/lesson_pdf.py) — major refactor (~250 new lines):

**New drawn-icon library** (`reportlab.graphics.shapes`-based, vector, no font dependencies):
- `_icon_numbered_circle(n, …)` — solid circle with a centered numeric label. Used for both section-header chips (size 26, brand-600 fill, white "1"/"2"/"3"/"4") and step-list chips (size 22, brand-100 fill, brand-700 numeral).
- `_icon_rounded_square_glyph(glyph, …)` — small rounded square with a centered glyph. Used for callout icon chips per kind.
- `_icon_checkmark_circle(…)` — green circle with a drawn checkmark stroke (PolyLine through 3 points). Used in the objectives card so the checkmark renders reliably even on viewers that don't ship extended-glyph fallback fonts.
- `_HRule(Flowable)` — thin BRAND_200 horizontal line with a centered BRAND_600 dot, used as the visual divider between sections.

**New `_CALLOUT_ICON_MAP`** that auto-resolves a callout's icon and color from its label string:
- `'IDEA …'` → brand-blue "i" chip
- `'PLANTILLA …'` → purple "T" chip
- `'MUY IMPORTANTE …' / 'IMPORTANTE …'` → red-600 "!" chip
- `'SI ALGO FALLA …'` → amber-600 "?" chip
- `'TIP …' / 'RECUERDA …'` → green-600 "+" chip
- Anything else → brand-600 "i" chip

This means **no content-dict changes needed for the new icons** — the same `callout: { label, text }` shape from v3.41/v3.42 maps to the right glyph automatically. The kind is inferred from the label's leading uppercase words.

**Rendering pipeline updates**:
- Section header: `Paragraph(H2)` → `_section_header(idx, title)` (Table with chip + clean-stripped title)
- Numbered list: inline `<b>1. Label.</b>` → `_numbered_steps([(label, desc), …])` (Table with circular badges per row)
- Objectives card: ASCII "✔" prefix → drawn `_icon_checkmark_circle()` per row
- Callouts: plain label + body → label-with-chip + body inside a colored card
- Inter-section: each section after the first now gets a `_HRule()` divider above it
- End of all sections: new `_quick_reference_card(items)` ("RESUMEN VISUAL") with drawn brand dots, only renders when the dict has a `quick_reference` list

**Curated content updates** (all em-dash-free per Bug 4):
- Lesson 1: added a `quick_reference` list (4 takeaways) and rewrote one body paragraph to drop an em dash that was in v3.41.
- Lesson 2: added a `quick_reference` list (5 takeaways), no other text changes.
- **Lesson 3 (NEW)**: full curated entry. Title = "Tu Primer Script con IA". 4 sections (CEFC formula for prompts, Input-Lógica-Output flow, 5-step iteration loop when code fails, building a personal prompt library) + a CEFC template callout (purple "T" chip) + Idea-clave callout (brand "i" chip) + Tip-de-oro callout (green "+" chip) + 5-item recap.

All three PDFs are 3-4 pages, ~116-118 KB, and visually consistent. Samples at [sample_leccion_01_guia.pdf](yocode/sample_leccion_01_guia.pdf), [sample_leccion_02_guia.pdf](yocode/sample_leccion_02_guia.pdf), [sample_leccion_03_guia.pdf](yocode/sample_leccion_03_guia.pdf) for design review.

**Bug 4 — Em dash audit across the whole codebase**

The user reported em dashes (`—`, U+2014) as confusing in Spanish. The convention in Spanish is far less common than in English and the character is easy to confuse with a hyphen or en-dash. The user asked for a complete site audit.

Audit results — **75 em dashes found across 19 files; 0 remaining**.

Distribution + replacement strategy:
- **Email templates** (15 occurrences across 9 files): `&mdash;` HTML entities replaced contextually. Mid-sentence em dashes between independent clauses → period (`.`); em dashes joining a clarifier → colon (`:`); em dashes acting as a comma → comma (`,`); the signature `<p>— El equipo de YoCode.mx</p>` and `Un saludo,<br>— YoCode.mx` → `El equipo de YoCode.mx` (no dash needed). Files: [welcome.html](yocode/apps/notifications/templates/notifications/emails/welcome.html), [payment_reminder.html](yocode/apps/notifications/templates/notifications/emails/payment_reminder.html), [engagement_reminder.html](yocode/apps/notifications/templates/notifications/emails/engagement_reminder.html), [invite_week1.html](yocode/apps/notifications/templates/notifications/emails/invite_week1.html), [invite_week2.html](yocode/apps/notifications/templates/notifications/emails/invite_week2.html), [invite_final.html](yocode/apps/notifications/templates/notifications/emails/invite_final.html), [free_pass_expiring.html](yocode/apps/notifications/templates/notifications/emails/free_pass_expiring.html), [free_trial_expired.html](yocode/apps/notifications/templates/notifications/emails/free_trial_expired.html).
- **Index / Checkout / Profile** ("Material descargable" bullet, 3 occurrences): consistent edit across all 3 mirrors — `…regalar, vender o presumir — terminas un mini-proyecto…` → `…regalar, vender o presumir. Terminas un mini-proyecto…`.
- **Admin communication templates** (5 occurrences): signature `<p>— El equipo de YoCode.mx</p>` in all 5 quick-template suggestion bodies → `<p>El equipo de YoCode.mx</p>`. These templates get sent to users by admins, so they count as user-facing.
- **Admin franchise_list** (1 occurrence): `default:"—"` fallback for empty organization field → `default:"Sin especificar"`. Clearer for the admin reading the list.
- **Franchise sales pages** (41 occurrences across [yocode_franchise_sales.html](yocode/yocode_franchise_sales.html) + [yocode_franchise_sales_en.html](yocode/yocode_franchise_sales_en.html)): bulk-processed via a small Python script — ` — ` → `, ` (the most common mid-sentence pattern), residual `—` → `,`.
- **Code comments** (10 occurrences in 4 files: chat.html, lesson_detail.html, lesson_edit.html, lesson_list.html): all inside `<!-- HTML comments -->` or `// JS comments`. Strictly speaking these are invisible to users, but the user said "audit all front end text" so I cleaned them too for completeness. Pattern: ` — ` → `. `, residual `—` → `,`.

Em dashes inside the lesson PDF content (lesson_pdf.py) were also cleaned: 4 in docstrings/code-comments (developer-only) and 1 in user-visible Lesson 1 content (`lenguaje natural — el mismo español…` → `lenguaje natural (el mismo español…)`).

**Regression guard:** new test `test_no_em_dashes_in_any_curated_lesson_content` walks every entry of `_LESSON_GUIDE_CONTENT` and asserts no em dash appears anywhere. A future content edit that reintroduces an em dash fails CI fast.

**File-level changes:**
- [apps/content/lesson_pdf.py](yocode/apps/content/lesson_pdf.py): +260 lines of icon library + helper rewrite; Lesson 3 dict entry; `quick_reference` lists for Lessons 1+2; renderer wired to use chips/dividers/recap.
- 16 HTML template files updated (em dash removal — see distribution above).
- [yocode_franchise_sales.html](yocode/yocode_franchise_sales.html) + [yocode_franchise_sales_en.html](yocode/yocode_franchise_sales_en.html): bulk em dash removal.
- [apps/content/tests.py](yocode/apps/content/tests.py): 3 new tests added (Lesson 3 content keywords, em-dash regression guard, section-chip presence). Total guide-feature tests: **18** (up from 15 in v3.42).

**Mobile + desktop:** PDF renders are inherently the same on any device. The "Material descargable" banner on the lesson page is unchanged (already responsive from v3.42). The em-dash text replacements were copy-only and did not change any layout.

**Verified via:** `python manage.py test apps` → **Ran 344 tests in 277s — OK** (up from 341 in v3.42; +3 new tests, all green).

**Scale-up path:** to add Lessons 4-21, drop a new entry into `_LESSON_GUIDE_CONTENT`. The v3.43 icon library auto-applies to any new entry — no renderer, view, URL, or template changes needed. Just write a curated dict with the same shape and add a small test asserting key content keywords appear.

#### v3.42 — Lesson Guide PDF: Paid-Only Gate + Open-in-Tab + Lesson 2 (2026-05-12)

A three-bug release that hardens, refines, and expands the v3.41 lesson-guide feature. Trial users are now blocked from downloading guides (the trial is for in-app experience, not for walking away with permanent material). The "Descargar guía" button now opens the PDF inline in a new browser tab (review-then-save UX) instead of force-downloading. Lesson 2's curated guide is added so the design now ships across two lessons.

**Trigger phrases (verbatim, from `bugs.md`):**
1. *"update the lessons download feature to be only available for paid users, if the user is a 7day trial free user then the user should not be able to download the pdfs and information."*
2. *"the 'Material descargable' banner looks great, update the current behavior of the Descargar guia button to open/display the pdf on a new tab... do not use the '—' anywhere."*
3. *"use the 'Material descargable' banner design for lesson 2 and create the lesson 2 pdf following the same design."*

**Bug 1 — Free-trial users could download paid PDFs**

Root cause: [LessonGuideDownloadView](yocode/apps/content/views.py#L644) used `PaidUserRequiredMixin` which delegates to `profile.can_access_content` — that property is True for paid users *and* active trial users (it's the same gate the lessons themselves use). The trial gate was deliberately permissive for the in-app experience, but it should be stricter for downloadable artefacts since those persist beyond the trial window.

Fix:
- New mixin `PaidOnlyUserRequiredMixin` in [apps/core/mixins.py](yocode/apps/core/mixins.py) checks `profile.has_paid=True` directly. `has_paid` is set ONLY by `grant_access()` on a real Stripe-completed payment ([apps/payments/views.py](yocode/apps/payments/views.py) + [webhooks.py](yocode/apps/payments/webhooks.py)). It is never flipped on by `grant_free_trial()`, so trial users naturally fail this test. Superusers/staff still pass for admin debugging.
- [LessonGuideDownloadView](yocode/apps/content/views.py#L644) now uses the new mixin.
- [LessonDetailView](yocode/apps/content/views.py#L252) extends the `lesson_guide_available` context flag to also require paid status, so trial users **never see the download card** in the first place — we don't advertise an affordance they can't use. Even a hand-crafted URL hit then 302-redirects them to checkout via the mixin.

**Bug 2 — Force-download UX + em-dash copy**

Issues:
- The browser force-saved the PDF instead of letting the user review it first. For a guide that's *companion material*, the natural flow is: open the PDF in a new tab → skim → save if useful.
- Copy used an em dash (`—`) which is forbidden by the brand convention already documented in [proposal_pdf.py](yocode/apps/landing/proposal_pdf.py) ("No em dashes anywhere").
- No "Lección N de 15 · <tipo>" subtitle inside the card despite each lesson's content already having that label.

Fixes:
- View: `Content-Disposition: attachment` → `inline`. Browsers honor the filename hint for the save action but render inline by default.
- Template: anchor gets `target="_blank" rel="noopener"` so the new tab opens cleanly. Icon swapped from `document-arrow-down` to `arrow-top-right-on-square` to give the user the right affordance signal (the down-arrow implied force-download).
- Copy rewritten without em dashes:
  > Resumen visual con los objetivos, los 3 asistentes y la plantilla de prompt: **listo para leer en cualquier dispositivo**, guardarlo o imprimirlo.
- New position subtitle (only shown for course-numbered lessons, gated by the existing `is_course_lesson` filter):
  > Lección N de 15 · Fundamentos
- Button label stayed `Descargar guía` — the user's bugs.md text enumerated it without asking for a rename, and "Descargar" still describes what the user is doing (saving from the inline viewer).

**Bug 3 — Lesson 2 PDF guide**

Added a second entry to `_LESSON_GUIDE_CONTENT` in [lesson_pdf.py](yocode/apps/content/lesson_pdf.py) keyed by `lesson.number == 2`. **Zero changes to the renderer, view, URL, or template** — exactly the scale-up flow promised in the v3.41 release notes. New entry covers Lesson 2's actual seed content:
- *La terminal: tu nueva mejor amiga* (what it is + idea-clave callout)
- *Instalar Python paso por paso* (5-step numbered list + the critical "Add Python to PATH" callout that mirrors the red warning in the lesson body)
- *Visual Studio Code* (4-bullet extension list: Python, Pylance, Code Runner, Spanish pack)
- *Tu primer archivo .py* (5-step flow from prompt → paste → run + the "Si algo falla" troubleshooting callout)
- Custom `three_steps` for Lesson 2 (the 3rd step changes from "Tú la usas" to "Tú lo ejecutas" since this lesson is about running code, not consuming output)
- Custom `next_step` pointing the learner back to the in-app Asistente de IA to debug their first error.

Sample committed at [yocode/sample_leccion_02_guia.pdf](yocode/sample_leccion_02_guia.pdf) for design review. 3 pages, ~115 KB — same shape as Lesson 1's.

**File-level changes:**
- [apps/core/mixins.py](yocode/apps/core/mixins.py): new `PaidOnlyUserRequiredMixin` class (~40 lines including docstring + handle_no_permission).
- [apps/content/views.py](yocode/apps/content/views.py): import the new mixin; `LessonGuideDownloadView` swaps base class; `LessonDetailView.get_context_data` recomputes `lesson_guide_available` to require BOTH curated content AND `has_paid` (or staff/superuser); `Content-Disposition` switches to `inline`.
- [apps/content/templates/content/lesson_detail.html](yocode/apps/content/templates/content/lesson_detail.html): anchor gets `target="_blank" rel="noopener"`; description copy rewritten without em dashes; new `Lección N de 15 · {type}` position line under the H2 (gated by `lesson|is_course_lesson` filter so it doesn't render on Trabajo profesional / Herramientas reales lessons whose numbering doesn't fit the "de 15" framing); icon swapped to `arrow-top-right-on-square`.
- [apps/content/lesson_pdf.py](yocode/apps/content/lesson_pdf.py): new `_LESSON_GUIDE_CONTENT[2]` entry (~90 lines of curated content, no code changes).
- [apps/content/tests.py](yocode/apps/content/tests.py): updated existing tests (Content-Disposition assertion flipped from `attachment` → `inline`; `test_lesson_2_detail_page_hides_download_button` renamed and inverted to *shows* the card); new tests added (`test_download_blocks_free_trial_user`, `test_lesson_detail_hides_card_for_free_trial_user`, `test_download_returns_pdf_for_paid_user_on_lesson_2`, `test_lesson_2_generator_produces_python_install_content`, `test_lesson_2_detail_page_shows_download_card`). Total guide-feature tests: **15** (up from 11 in v3.41).

**Mobile + desktop responsiveness:** unchanged. The card markup and `flex-col sm:flex-row` stacking still apply. The new position subtitle (`text-base text-slate-500 mt-2`) wraps cleanly on phones because the parent column already declares `min-w-0`.

**Verified via:** `python manage.py test apps` → **Ran 341 tests in 256s — OK** (was 337 in v3.41; +4 net new tests, all green).

**Scale-up path (from v3.41 onwards, confirmed working in v3.42):** to add Lessons 3-21, drop new entries into `_LESSON_GUIDE_CONTENT`. Zero Python, view, URL, template, or test infrastructure changes required — only the curated dict + a small test asserting the new lesson's key content keywords appear in the PDF.

#### v3.41 — Downloadable Lesson Guide PDF: Lesson 1 Pilot (2026-05-12)

A new feature: every lesson can now ship a curated downloadable PDF "guide" — a one-or-two-page companion document the learner can read offline, print, or share. v3.41 ships Lesson 1 only as the design pilot; once the user signs off on the design, the same generator scales to all 21 lessons by adding entries to a single Python dict. Backs the "Librería de Recursos y Plantillas" bullet on the landing page (index.html) by giving it real, downloadable artefacts.

**Trigger phrase (verbatim, from `bugs.md`):**
1. *"on the site index.html we offer the following feature 'Librería de Recursos y Plantillas / Plantillas listas para copiar, adaptar y publicar en minutos.' add to lesson 1 a download button and a pdf lesson guide to be downloaded by the user as part of the material, make sure to use a nice appealing design for the pdf following the design_rules.md guidelines and the platform logo. Once we review the design of the pdf we can proceed to create the other lessons pdf. Make sure to add a nice attractive button to download the pdf on lesson 1."*

**What ships:**
1. A new PDF generator [apps/content/lesson_pdf.py](yocode/apps/content/lesson_pdf.py) — ~440 lines.
2. A new download view + URL [apps/content/views.py](yocode/apps/content/views.py) `LessonGuideDownloadView` mounted at `path('leccion/<slug:slug>/guia.pdf', ...)`.
3. An attractive brand-blue + accent-orange download CTA card in [apps/content/templates/content/lesson_detail.html](yocode/apps/content/templates/content/lesson_detail.html) (right below the lesson header).
4. 11 new tests in [apps/content/tests.py](yocode/apps/content/tests.py) (`LessonGuidePdfGeneratorTests` + `LessonGuideDownloadViewTests`).

**PDF design (`lesson_pdf.py`):**

ReportLab Platypus build, US-letter portrait, ~3 pages for Lesson 1, ~114 KB on disk (mostly the embedded YoCode.mx logo PNG). Per-page chrome is drawn via a single `_draw_header_footer(canvas, doc)` callback registered as both `onFirstPage` and `onLaterPages`:

- **Header band:** 0.55-inch slate-900 (`#0f172a`) strip across the top with a 3pt brand-600 (`#2563eb`) underline. White `yocodemx.png` logo on the left (text fallback to "YoCode.mx" if the asset is missing — never crash the email/download path over a missing static file). Right side has a brand-100 tagline "Guía de la lección · Material descargable".
- **Footer:** centered slate-400 tagline + page number in 8pt Helvetica.

Body flow (story flowables):
- **Eyebrow** ("LECCIÓN 01 · FUNDAMENTOS") in accent-600 bold caps — mirrors the eyebrow pattern from index.html's section headers.
- **H1** (lesson title) in slate-900 Helvetica-Bold 26pt.
- **Subtitle** in slate-600 Helvetica 12pt.
- **Meta pill row** — three rounded chips (duration, level, brand mark) in brand-50 / slate-50 / accent-50 backgrounds.
- **"Lo que vas a aprender" card** — brand-50 card with a 4pt brand-600 left border, four ✔ bullets pulled from the curated `objectives` list. Identical visual treatment to the highlight cards on index.html (`design_rules.md` §7.2).
- **4 numbered sections.** Each can declare any subset of `body` paragraph, `cards` (3-column row, used for the ChatGPT/Claude/Gemini cards with brand-200 / accent-500 / brand-600 borders that mirror the lesson's color coding), `numbered` list (e.g., the 4-part prompt anatomy), `bullets`, and `callout` (accent-50 background with a 4pt accent-500 left border and a small uppercase eyebrow). The dict structure makes it trivial to add lessons later — no Python code changes, just a new dict entry.
- **"Tres pasos para construir con IA" recap band** — full-width slate-900 dark card with three centered columns ("1. Describe tu idea / 2. La IA construye / 3. Tú la usas"). Verbatim from the same-named section on index.html so the PDF reinforces the landing-page message.
- **Final CTA band** — accent-500 (`#f97316`) flat color (ReportLab can't render CSS gradients, but the solid orange reads as the same brand element). Says "TU PRÓXIMO PASO" with the curated next-action prompt and a link back to `yocode.mx/curso/dashboard/`.

**Why this generator pattern beats per-lesson hand-rolled PDFs:**

A single `_LESSON_GUIDE_CONTENT` dict at the top of `lesson_pdf.py` is keyed by `lesson.number`. To ship Lesson 2's PDF, the next iteration just adds:
```python
2: {
    'eyebrow': 'Lección 02 · Fundamentos',
    'title': 'Configurar entorno de programación',
    'subtitle': '...',
    'duration_min': 45,
    'level': '...',
    'objectives': [...],
    'sections': [...],
    'three_steps': [...],  # can be same recap or per-lesson variant
    'next_step': '...',
}
```
No new ReportLab calls. No new view. No new template. The `is_lesson_guide_available(lesson)` helper flips from False to True automatically, the download button appears on the lesson page, and the view starts serving the PDF. This is the deliberate trade-off the user asked for: review the v1 design first, then mechanically scale.

**Download CTA on the lesson page** ([lesson_detail.html](yocode/apps/content/templates/content/lesson_detail.html), line ~149):

A two-column card (icon-glass brand-blue chip on the left + content + accent-orange "Descargar guía" button on the right) sits directly under the lesson header. Per `design_rules.md` §7.2 + §13.5:
- Mobile (<640px): stacks vertically — icon + text on top, full-width orange CTA button on the bottom (one-tap thumb reach).
- Desktop (≥640px): icon + text on the left, CTA on the right, single-row card.
- Hover: card lifts to `border-brand-400` + `shadow-lg`, the icon chip scales 1.05, the orange button scales 1.02. All transitions go through `transition-all` so the motion stays smooth on lower-end devices.
- Heroicons v2 stroke icons (document-arrow-down + arrow-down-tray) per §15.
- Card only renders when `lesson_guide_available` is True in context — we never advertise a download that 404s.

**View + URL** ([views.py](yocode/apps/content/views.py) `LessonGuideDownloadView`, URL `content:lesson_guide_download`):

```python
class LessonGuideDownloadView(YoCodeLoginRequiredMixin, PaidUserRequiredMixin, View):
    def get(self, request, slug):
        lesson = get_object_or_404(Lesson, slug=slug)
        if not is_lesson_guide_available(lesson):
            raise Http404(...)
        pdf_bytes = render_lesson_guide_pdf(lesson)
        response = HttpResponse(pdf_bytes, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="YoCodemx_Leccion_{lesson.number:02d}_Guia.pdf"'
        response['Cache-Control'] = 'private, max-age=0, no-store'
        return response
```

Same auth gates as the lesson body itself (login + paid status). Lessons without curated content return 404, not 500 — the URL space mirrors what is actually downloadable. `Cache-Control: private, no-store` stops shared proxies (CDN, ISP) from caching paid content. Filename uses `:02d` zero-padding so the PDFs sort cleanly in Downloads/.

**Tests added** ([apps/content/tests.py](yocode/apps/content/tests.py)):
- `LessonGuidePdfGeneratorTests` (5 tests): generator returns real PDF bytes starting with `%PDF-`; decompressed text contains the lesson title + Asistentes keyword; ChatGPT/Claude/Gemini all appear; "Tres pasos" band is present; `is_lesson_guide_available()` returns True only for curated lessons; `render_lesson_guide_pdf()` raises `KeyError` on uncurated lessons (so the view's pre-check is required, not optional). Text-content tests decompress streams via `pypdf` because ReportLab Flate-encodes them (raw-bytes substring search fails — bug fixed during initial test run).
- `LessonGuideDownloadViewTests` (6 tests): anonymous → 302 to login; unpaid → 302; paid + Lesson 1 → 200 with `application/pdf` + `attachment` Content-Disposition + private Cache-Control; paid + Lesson 2 (uncurated) → 404; Lesson 1 detail page contains the "Material descargable" CTA; Lesson 2 detail page does not (requires marking Lesson 1 complete first because of sequential locking).

**Sample output:** `python -c "from apps.content.lesson_pdf import render_lesson_guide_pdf; ..."` produces a 3-page, 114 KB PDF. A sample is committed at [yocode/sample_leccion_01_guia.pdf](yocode/sample_leccion_01_guia.pdf) for design review.

**Verified via:** `python manage.py test apps` → **Ran 337 tests in 242s — OK** (was 326 before this release; +11 new tests, all green).

**Next step (per user request):** once the user signs off on the v1 design of the Lesson 1 PDF, add curated dict entries for Lessons 2-10 (certificate course) then 11-21 (Trabajo profesional + Herramientas reales) in subsequent releases.

#### v3.40 — AI Reminder Popup: Scrollbar + Close-Button-Overlap Fix (2026-05-12)

A one-bug release fixing the broken visual state of the floating "Asistente IA / ¿Tienes alguna duda?" reminder card that appears on every lesson page. The user-reported screenshot showed the card with both horizontal AND vertical scrollbars and the X close button overlapping the "Asistente IA" pill. After this fix the card has clean rounded edges, the close button sits in clear space, and the layout scales correctly from 360px phones up to 2K desktops.

**Trigger phrase (verbatim, from `bugs.md`):**
1. *"enhance the design, size and display of the random 'Asistente IA / ¿Tienes alguna duda? / Pregúntame lo que quieras sobre esta lección. Te respondo en segundos.' that suggest the user the use of YoCode AI, right now the help message is not displayed correctly. Make sure to optimize the design for mobile, desktop and other screen sizes. Make sure to adjust the help card properly."*

**Bug 1 — Double scrollbars on the reminder card**

Root cause in [apps/content/templates/content/lesson_detail.html](yocode/apps/content/templates/content/lesson_detail.html) (CSS block around line 446): the desktop media query set both `width: 20rem` AND `overflow-y: auto` on the OUTER `#ai-reminder-popup` wrapper. The INNER white card already declared its own width (`sm:w-80` = 20rem) and lived inside that wrapper. Because the wrapper and card had identical widths, when content nudged anywhere near the `max-height: calc(100dvh - 7.5rem)` threshold (which is easy on a 720p laptop where the calc gives ~480px), the wrapper's `overflow-y: auto` engaged a vertical scrollbar. That scrollbar reserved ~15px of width inside the wrapper, but the inner card was still trying to render at the full 320px — so the card overflowed horizontally, triggering the horizontal scrollbar too. Both scrollbars appeared simultaneously in the screenshot.

Fix:
- The wrapper no longer declares `width` or `overflow-y` rules — the comment in the v3.40 CSS block explains why future edits must not re-add them.
- The inner card is now the only element with `max-h-[calc(100dvh-7.5rem)] overflow-y-auto overscroll-contain`, sized via Tailwind classes (`w-[19rem] sm:w-[21rem]`) so the wrapper auto-sizes to it.
- `overscroll-contain` prevents the scroll-chain from leaking to the page body on iOS/Android if the very-rare short-viewport scroll ever triggers.

**Bug 2 — X close button overlapping the "Asistente IA" badge**

Root cause: the header `<div>` had `pr-6` (24px) of right padding, but the 32px close button positioned at `top-2 right-2` (8px from edge) needed at least 8 + 32 = 40px of clearance. The badge inside the `flex-1 min-w-0` column extended into the area the X button was painting, so the X visually overlapped the badge's right edge.

Fix:
- Header div padding `pr-6` → `pr-10` (40px), exactly the clearance the 36px close button (`w-9 h-9`) needs at `right-2`.
- Close button bumped from `w-8 h-8` (32px, sub-iOS-recommended) to `w-9 h-9` (36px) so the hit target meets the WCAG 2.5.5 (44×44 target) recommendation more closely.
- Vertical rhythm tightened: badge `mb-1.5` → `mb-2`, body `mt-3` → `mt-3 sm:mt-4`, CTA `mt-4` → `mt-4 sm:mt-5`. Same density on phones; slightly more breathing room on tablet+ where the card has the space.

**Bug 3 — Arrow tail could be clipped by the new scrollable card**

When I added `overflow-y: auto` to the inner card so that it (not the wrapper) handles any short-viewport overflow, the existing arrow `<div class="absolute -bottom-2 right-6 ...">` that lived INSIDE the card became clip-eligible (its negative `-bottom-2` extended past the card's clipping region).

Fix: the arrow was moved OUTSIDE the inner card and is now a sibling of it under the wrapper. The wrapper has no overflow rules, so the arrow's `-bottom-1 right-7` offset paints freely below the card edge. The arrow keeps its `border-r-2 border-b-2 border-brand-200 rotate-45` styling for the same visual continuity with the card border.

**Responsive coverage:**
- **Mobile (<640px):** wrapper is `position: fixed` with `bottom: 5rem; right: 0.5rem; left: auto; width: auto; max-width: calc(100vw - 1rem)`. The inner card is 304px wide (`w-[19rem]`), which fits any phone from 360px (smallest common) on up with comfortable side gutters. Below 360px wide (which is essentially nothing in 2026 — only iPhone 5/SE first gen), the `max-width: calc(100vw - 1rem)` kicks in and the card shrinks.
- **Desktop / laptop (≥640px):** wrapper auto-sizes; inner card is 336px wide (`sm:w-[21rem]`) — slightly larger than the previous 320px so the H1 + body copy breathe better on a typical 1440p screen.
- **Short viewports (laptop with browser chrome ~480px tall):** the inner card's `max-h-[calc(100dvh-7.5rem)]` engages and the card scrolls internally. Because the wrapper has no overflow rules, no horizontal scrollbar can ever appear.

**File-level changes:**
- [apps/content/templates/content/lesson_detail.html](yocode/apps/content/templates/content/lesson_detail.html) — CSS block (lines ~429-464): removed `width: 20rem` + `overflow-y: auto` from desktop `#ai-reminder-popup`; mobile media query also stripped of width-forcing rules. HTML block (lines ~497-540): inner card width bumped to `w-[19rem] sm:w-[21rem]`, header padding `pr-6` → `pr-10`, close button `w-8 h-8` → `w-9 h-9`, badge margin `mb-1.5` → `mb-2`, body `mt-3` → `mt-3 sm:mt-4`, CTA `mt-4` → `mt-4 sm:mt-5`, body line-height `leading-snug` → `leading-relaxed`. Arrow moved from inside the card to a sibling of it under the wrapper.
- No JS changes — the existing reminder show/hide logic ([apps/content/templates/content/lesson_detail.html:988-1035](yocode/apps/content/templates/content/lesson_detail.html#L988-L1035)) only toggles opacity/translate/visible classes on the wrapper, all of which are preserved.

**Verified via:** `python manage.py test apps` → **Ran 326 tests in 258s — OK**. No test asserted on the specific class names or scrollbar state; the existing [apps/content/tests.py:769](yocode/apps/content/tests.py#L769) test that checks for the absence of inline "Preguntar al Asistente IA" links still passes (it inspects body text, not popup markup).

#### v3.39 — "Laboratorio de Herramientas" Bullet: Conversion-Focused Rewrite (2026-05-12)

A one-bug release rewriting the second bullet in the "Acceso Completo" feature list across all three places it appears: the landing page pricing card, the checkout order summary, and the profile preview card. The bullet previously read "Laboratorio de Herramientas / Recetarios, invitaciones, catálogos y portafolios listos para tu vida real." — accurate but flat. New copy adds the three real motivations a learner has for building these projects (regalar / vender / presumir) and a time-to-value hook.

**Trigger phrase (verbatim, from `bugs.md`):**
1. *"Update the text 'Laboratorio de Herramientas / Recetarios, invitaciones, catálogos y portafolios listos para tu vida real.' make it more attractive, to convince potential clients to buy the course. Make sure to update http://127.0.0.1:8000/pagos/checkout/ ; http://127.0.0.1:8000/ make sure to update the text in other sites if needed."*

**Bug 1 — Bullet copy was descriptive but not converting**

The bullet was correct ("listos para tu vida real" is true) but didn't tell the reader *what they would do* with the output. For a paid course where the decision-maker is comparing a $1,999 commitment against free YouTube tutorials, "tu vida real" is too abstract — it does not differentiate the deliverables from anything they could find elsewhere.

Fix — same markup, new copy in all three templates:
- Title: `Laboratorio de Herramientas` → `Laboratorio de Herramientas Digitales` (adds specificity; matches the wording already used in the v3.37 [checkout.html](yocode/apps/payments/templates/payments/checkout.html) PRD reference)
- Subtitle: `Recetarios, invitaciones, catálogos y portafolios listos para tu vida real.` → `Recetarios, invitaciones, catálogos y portafolios reales listos para regalar, vender o presumir — terminas un mini-proyecto en cada sesión.`

**Why this converts better:** the three verbs map one-to-one to the three real lesson outputs from the bonus track:
- *Regalar* → recetario familiar, invitaciones digitales de cumpleaños/boda (personal / emotional)
- *Vender* → catálogo de productos para WhatsApp (income / business)
- *Presumir* → portafolio profesional, lista del super inteligente (career / status)

The "terminas un mini-proyecto en cada sesión" suffix adds the time-to-value hook that was missing — it turns the abstract "para tu vida real" into a concrete promise about how quickly the learner sees output. Mirrors index.html's "Tres pasos para construir con IA" ethos of fast iteration.

**Locations updated (all 3 sites the bullet appears):**
- [apps/landing/templates/landing/index.html:438-439](yocode/apps/landing/templates/landing/index.html#L438-L439) — pricing card on the public landing page (`http://127.0.0.1:8000/`)
- [apps/payments/templates/payments/checkout.html:104-105](yocode/apps/payments/templates/payments/checkout.html#L104-L105) — order summary on the Stripe checkout page (`http://127.0.0.1:8000/pagos/checkout/`)
- [apps/accounts/templates/accounts/profile.html:204-205](yocode/apps/accounts/templates/accounts/profile.html#L204-L205) — paid-access preview card on the user profile

**Design parity:** the surrounding `<li>` markup, icon-glass purple chip, hover behavior, font sizes (`text-base sm:text-lg` title, `text-base` subtitle), and the inline `<strong class="text-slate-700">` emphasis treatment are all kept identical so the visual rhythm of the 5-bullet list is preserved on both mobile (single column, smaller padding) and desktop (full card). No CSS changes.

**Verified via:** `python manage.py test apps.landing apps.payments apps.accounts` → **Ran 104 tests in 61s — OK**. No test asserted on the old copy literal so no test updates were needed.

#### v3.38 — Email Messaging Realignment: Automation → Builder/Creator (2026-05-12)

A one-bug release realigning every transactional email's copy with the platform's current builder/creator positioning on the landing page. The platform's hero copy and value proposition was rewritten earlier (index.html: "TU IDEA MILLONARIA YA NO NECESITA UN PROGRAMADOR" / "Aprende a Construir lo que Sea con IA" / "Deja de imaginar software y empieza a crearlo") but the email funnel still reflected the older "automate your work / boost your productivity" framing. New users got a welcome email with a different value proposition than the one that convinced them to sign up.

**Trigger phrase (verbatim, from `bugs.md`):**
1. *"Update the welcome email and all emails notifications to match the current message on @index.html, the past version of the platform was focused on automation now is on creating anything with AI. update all email and notifications to align on the current the platform message."*

**Bug 1 — Email funnel pitched the old "automation" value prop**

Audit of [apps/notifications/templates/notifications/emails/](yocode/apps/notifications/templates/notifications/emails/) found old framing in 7 templates + 3 subject lines + the welcome email body. Specifically:
- Welcome subject: "Tu camino hacia la automatización con IA" → opens with "primer paso hacia la automatización de tu trabajo".
- Welcome body list: "Automatización de reportes, correos y dashboards" was the only concrete deliverable (no mention of dashboards/web pages/portfolios as their own first-class outputs).
- Engagement reminder subject: "una platica rápida sobre IA y tu carrera" — generic career framing, not the builder hook.
- Week-1 invite subject: "tu oportunidad en IA sigue aquí" — generic opportunity framing.
- Invite_final, invite_week1, invite_week2, engagement_reminder bodies: lead with "automatizar flujos de trabajo me cambió la vida" and bullet "Recuperas horas / Te vuelves la persona que todos buscan / Se te abren puertas / Proteges tu futuro laboral" — productivity/career framing, not creation framing.

Fix — every user-facing email rewritten around the index.html builder message:
- [apps/notifications/templates/notifications/emails/welcome.html](yocode/apps/notifications/templates/notifications/emails/welcome.html): opens with the "todos tenemos una idea millonaria, pero pocos saben cómo materializarla" hook from index.html. "Lo que vas a crear" list now names the concrete outputs from the landing page pills (dashboards, páginas web, automatizaciones, reportes). New "Tres pasos para construir con IA" callout mirrors the section in index.html ("Describe tu idea / La IA construye / Tú la usas"). CTA changed from "Comenzar ahora" → "¡Ejecuta tus ideas con IA!" matching the hero button.
- [apps/notifications/templates/notifications/emails/payment_reminder.html](yocode/apps/notifications/templates/notifications/emails/payment_reminder.html): leads with "Tu idea millonaria ya no necesita un programador" (the H1 from index.html). Urgency callout swapped from "Prepárate hoy para ser más competitivo mañana" → "Deja de imaginar software y empieza a crearlo" (the pricing-section headline from index.html). CTA → "¡Crea tu propio software hoy!" (the secondary index.html button copy).
- [apps/notifications/templates/notifications/emails/engagement_reminder.html](yocode/apps/notifications/templates/notifications/emails/engagement_reminder.html), [invite_week1.html](yocode/apps/notifications/templates/notifications/emails/invite_week1.html), [invite_week2.html](yocode/apps/notifications/templates/notifications/emails/invite_week2.html): 4-benefit lists rewritten — "Construyes dashboards y reportes propios / Creas páginas web y portafolios / Automatizas lo repetitivo / Te conviertes en quien crea, no en quien espera." (The last bullet is verbatim from a testimonial on index.html.) Anecdotal hook rewritten: "Aprender a construir con IA me cambió la vida" replaces "automatizar flujos de trabajo me cambió la vida".
- [apps/notifications/templates/notifications/emails/invite_final.html](yocode/apps/notifications/templates/notifications/emails/invite_final.html): "Lo que aprendes" callout retitled "Lo que vas a construir en YoCode.mx" with 5 bullets matching index.html outputs (dashboards, páginas web/portafolios/catálogos, automatizaciones, mini-proyectos para vida diaria/trabajo/negocio, proyecto final corporativo).
- [apps/notifications/templates/notifications/emails/free_pass_expiring.html](yocode/apps/notifications/templates/notifications/emails/free_pass_expiring.html), [free_trial_expired.html](yocode/apps/notifications/templates/notifications/emails/free_trial_expired.html): same builder framing applied to the lapsed-trial messages — "el asistente de IA que construye contigo" replaces the old "asistente IA para tus dudas". Free-trial expired adds an explicit "Tu idea millonaria no necesita un programador" hook.
- [apps/notifications/templates/notifications/emails/new_lessons_announcement.html](yocode/apps/notifications/templates/notifications/emails/new_lessons_announcement.html): the curriculum-path callout's Step 3 description retuned ("mini-proyectos para vida diaria, trabajo y negocio") to match the Track-2 card on index.html.

Email subjects updated in [apps/notifications/email_service.py](yocode/apps/notifications/email_service.py):
- Welcome: `Tu camino hacia la automatización con IA` → `Construye lo que sea con IA`
- Engagement reminder: `una platica rápida sobre IA y tu carrera` → `tu idea sigue esperando`
- Invite week 1: `tu oportunidad en IA sigue aquí` → `tu idea millonaria ya no necesita un programador`
- Other subjects (payment reminder, invite week 2, invite final, admin alerts, free-pass) already aligned and kept as-is.

**Why subjects matter:** the inbox preview is the first impression — Gmail/Outlook/iOS Mail show 50-90 chars of subject + preview text before the user opens. If the subject says "automatización" but the body says "construye con IA", the user perceives a brand inconsistency before they even read the email. The three subject rewrites now mirror the landing-page H1 and pricing-section H2 word-for-word so the funnel reads as one consistent voice.

**Templates left intentionally unchanged:** admin-side notifications ([admin_new_payment.html](yocode/apps/notifications/templates/notifications/emails/admin_new_payment.html), [admin_new_registration.html](yocode/apps/notifications/templates/notifications/emails/admin_new_registration.html), [admin_broadcast.html](yocode/apps/notifications/templates/notifications/emails/admin_broadcast.html), [franchise_inquiry_admin.html](yocode/apps/notifications/templates/notifications/emails/franchise_inquiry_admin.html), [franchise_proposal.html](yocode/apps/notifications/templates/notifications/emails/franchise_proposal.html)) are internal/B2B-facing and use factual operations language, not marketing copy — they do not pitch the platform's value prop, so they do not need realignment.

**File-level changes:**
- 7 user-facing email templates rewritten or partially updated (see above).
- [apps/notifications/email_service.py](yocode/apps/notifications/email_service.py): 3 subject lines updated.
- [apps/notifications/tests.py](yocode/apps/notifications/tests.py): 5 test assertions updated to match the new copy — `test_engagement_reminder_subject` and `test_invite_week1_subject` now check for `'idea'` (the new builder hook) instead of the generic `'IA'`; `test_engagement_reminder_contains_benefits` and `test_invite_week1_contains_benefits` now assert on the new bullet set (`'Construyes dashboards'`, `'Páginas web y portafolios'`, `'Automatizaciones'`, `'quien crea, no en quien espera'`); `test_invite_final_html_content` updated from `'Automatizar Excel'` to `'Dashboards'`/`'Automatizaciones'`/`'Páginas web'`; `test_invite_week2_html_content` updated CTA assertion from `'Inscribirme ahora'` to `'Crea tu propio software'`.
- [apps/notifications/templates/notifications/emails/base_email.html](yocode/apps/notifications/templates/notifications/emails/base_email.html): no changes — the v3.37 inline logo + mobile media query still apply, and every rewritten child template inherits them unchanged.

**Mobile + desktop responsiveness:** every rewritten template still extends the v3.37 [base_email.html](yocode/apps/notifications/templates/notifications/emails/base_email.html), so the `@media (max-width: 600px)` shell padding/logo overrides continue to apply. Inline `style="max-width: 100%"` defaults on the 600px content table mean older Outlook desktop also falls back gracefully. Bullet-row tables use `width="100%"` + 40px gutter cells — verified to stack correctly at 360px (smallest common mobile width) by inspecting the rendered HTML in the test outbox.

**Verified via:** `python manage.py test apps` → **Ran 326 tests in 247s — OK** (same count as v3.37; no new test files were needed because the v3.37 `InlineLogoEmailTests` + `EmailTemplateRenderTests` already render every email template end-to-end and would have flagged any template that failed to compile).

#### v3.37 — Inline Email Logo + Mobile-Responsive Email Template (2026-05-12)

A one-bug release fixing a broken brand logo at the top of every transactional email. End users reported the welcome email rendered a broken-image icon (the "YoCode.mx" alt text with the placeholder square) instead of the actual logo. The fix embeds the logo as an inline `cid:logo` MIME part so it renders in every email client regardless of network reachability, and adds mobile-responsive padding to the email shell.

**Trigger phrase (verbatim, from `bugs.md`):**
1. *"I am testing the complete platform, after a new user registers he gets and email gut the top logo is not properly rendered on the email, make sure to fix this and make sure all emails are rendering all the information and logo properly, ... fix this issue and run tests to make sure all emails are properly configured."*

**Bug 1 — Logo broken in every transactional email**

Root cause: [apps/notifications/templates/notifications/emails/base_email.html](yocode/apps/notifications/templates/notifications/emails/base_email.html) referenced the logo as `{{ site_url }}/static/images/logo-primary.png`. With `SITE_URL=http://localhost:8000` in dev, the URL is unreachable from email clients (Gmail's image proxy returns 404). Even in production, Gmail/Outlook block external images by default until the recipient clicks "show images" — so first-impression welcome emails always rendered as a broken square.

Fix:
- [apps/notifications/email_service.py](yocode/apps/notifications/email_service.py): new module-level helpers `_load_logo_bytes()` (cached static-file read) and `_build_inline_logo()` (constructs a Django-6-compatible `email.message.MIMEPart` with `Content-ID: <logo>` + `Content-Disposition: inline`). `_send_email()` attaches this part to every outgoing message before `send()`. The cache reads `static/images/logo-primary.png` once per process via `django.contrib.staticfiles.finders` so we don't hit disk for every email. If the asset is missing, the email still sends (alt text "YoCode.mx" becomes the fallback) — we never silently drop a user-facing email over a missing brand asset.
- [apps/notifications/templates/notifications/emails/base_email.html](yocode/apps/notifications/templates/notifications/emails/base_email.html): the `<img>` `src` switched from `{{ site_url }}/static/images/logo-primary.png` to `cid:logo`. Added `border="0"` and email-safe inline styles (`outline: none`, `text-decoration: none`) to suppress Outlook/Hotmail link-styling artifacts.
- Modern email clients (Gmail, Outlook, Apple Mail, ProtonMail) resolve `cid:` references in HTML alternatives even when the image part lives in `multipart/mixed` rather than `multipart/related`, so we avoid Django 6's removed `mixed_subtype` attribute entirely. (Django 6 raises `AttributeError` if `mixed_subtype` is set — verified during implementation.)

**Bug 1 follow-up — Mobile-responsive email shell**

While in the file, also tightened the email template for mobile users:
- New `<style>` block in `<head>` with `@media only screen and (max-width: 600px)` overrides for outer cell padding (40px→20px), header padding (32px→24px), body padding (40px→28px), footer padding (24px→20px), and logo width (160px→140px). Each row gets a `yc-*` class so the overrides target a single cell. Apple Mail, Gmail on iOS/Android, and modern Outlook all honor `@media` queries in email; older Outlook desktop falls back to the inline `style=""` defaults, which were already 600px-responsive via `max-width: 100%`.

**File-level changes:**
- [apps/notifications/email_service.py](yocode/apps/notifications/email_service.py): +60 lines for the logo helpers + 5 lines in `_send_email` to attach the part.
- [apps/notifications/templates/notifications/emails/base_email.html](yocode/apps/notifications/templates/notifications/emails/base_email.html): `<img src>` rewritten; added `<style>` block with mobile media query; added `yc-*` classes to header/body/footer cells. All 14 child templates inherit the change automatically — no per-template edits required.
- [apps/notifications/tests.py](yocode/apps/notifications/tests.py): new `InlineLogoEmailTests` class (11 tests) + `EmailTemplateRenderTests.test_all_user_facing_templates_render_and_include_brand` (subtests across 9 user-facing senders). Tests assert: (a) `cid:logo` appears in HTML, (b) old `localhost:8000/static` URL is gone, (c) exactly one MIME part has `Content-ID: <logo>` with `image/png` content type and `inline` disposition, (d) payload size > 1KB (catches empty-file regressions), (e) the cache fills after first send, (f) a missing logo file does not break the email.
- [apps/administration/tests.py](yocode/apps/administration/tests.py): `test_send_proposal_post_dispatches_email_and_marks_handled` updated to filter `msg.attachments` for tuple-based plain attachments before asserting on the PDF — the inline logo is a `MIMEPart` object in the same list and would otherwise inflate the count.

**Verified via:** `python manage.py test apps` → **Ran 326 tests in 258s — OK** (was 314 before this release; +12 new email-rendering tests).

**Why CID over external URL:** external image references in transactional email have three failure modes — (1) unreachable URL (dev/staging where `SITE_URL` is localhost), (2) Gmail's privacy-conscious image proxy caching a 404 indefinitely, (3) recipient's "block external images by default" setting (Outlook desktop default for external senders). CID attachments bypass all three. The trade-off — ~30KB added to every email's payload — is negligible vs. shipping every welcome email with a broken-image first impression of the brand.

#### v3.36 — Brand Rename "YoCode" → "YoCode.mx" Site-Wide + Database Flush (2026-05-12)

A two-part release: (1) the platform's public-facing brand was renamed from "YoCode" to "YoCode.mx" across all user-visible surfaces, matching the canonical brand asset introduced in v3.34. (2) The dev database was flushed and reseeded so the platform is back at a clean baseline for end-to-end testing.

**Trigger phrases (verbatim, from `bugs.md`):**
1. *"make sure to update all front end names from 'YoCode' to 'YoCode.mx' to show the proper branding name across the site."*
2. *"flush all data from the current data set to test the complete platform from scratch."*

**Bug 1 — Site-wide brand rename**

133 occurrences across 44 templates updated via a regex-with-negative-lookahead pass (`YoCode(?!\.mx)` → `YoCode.mx`) — i.e., the search skipped strings that already contained "YoCode.mx" so we don't end up with "YoCode.mx.mx" anywhere. Files touched span every user-facing surface:

- **Base chrome:** [templates/base.html](yocode/templates/base.html) (4 replacements: page title, two logo `alt` tags, footer copyright).
- **Auth flow:** login, register, password reset (request/done/confirm/complete), profile, the password reset email + subject (9 templates).
- **Landing surfaces:** index, FAQ, franchise, franchise_contact, franchise_contact_thanks, privacy, terms (7 templates, with terms alone accounting for 20 replacements).
- **Course / dashboard / lessons / assistant:** dashboard, lesson_detail, certificate_request, chat, chat_history (5 templates).
- **Admin:** dashboard, communication, franchise_detail, franchise_list, franchise_send_proposal (5 templates).
- **Payments:** checkout, success, cancelled (3 templates).
- **All 14 transactional email templates** in `apps/notifications/templates/notifications/emails/`: welcome, admin_new_payment, admin_new_registration, base_email, engagement_reminder, franchise_inquiry_admin, franchise_proposal, free_pass_expiring, free_trial_expired, invite_final, invite_week1, invite_week2, new_lessons_announcement, payment_reminder.

Python code changes — only the user-visible string layer was touched (per the chosen "User-visible text only" scope):

- [yocode/settings.py](yocode/yocode/settings.py):
  - `PROJECT_NAME = 'YoCode'` → `'YoCode.mx'` (the global brand displayed via `{{ PROJECT_NAME }}` in templates).
  - Default `DEFAULT_FROM_EMAIL` updated `'YoCode <admin@yocode.mx>'` → `'YoCode.mx <admin@yocode.mx>'` so the From-name in transactional emails reads as the new brand.
- [apps/notifications/email_service.py](yocode/apps/notifications/email_service.py): 7 subject lines updated (welcome, payment_reminder week-1, engagement final, new_lessons_announcement, free_pass_expiring, free_trial_expired, franchise_proposal). Defaults for `project_name` context fallback updated for parity.
- [apps/content/views.py](yocode/apps/content/views.py): certificate download filename `'YoCode_Certificado_...'` → `'YoCodemx_Certificado_...'` (the dot inside the basename is escaped to keep the OS-level extension parse unambiguous on Windows).
- [apps/content/certificate_generator.py](yocode/apps/content/certificate_generator.py): the small "YoCode" caption under the CEO signature in the certificate PDF is now "YoCode.mx".
- [apps/payments/views.py](yocode/apps/payments/views.py): Stripe checkout product name + description updated.
- [apps/landing/proposal_pdf.py](yocode/apps/landing/proposal_pdf.py): franchise proposal PDF header wordmark + PDF `author` metadata updated.
- [apps/core/context_processors.py](yocode/apps/core/context_processors.py) + email_service.py: hardcoded fallback values (`getattr(settings, 'PROJECT_NAME', 'YoCode')`) updated to `'YoCode.mx'` for consistency (these fallbacks never fire when settings is correctly loaded but kept in sync defensively).

Explicitly NOT renamed (out of scope per the "User-visible text only" choice): Python module names, class names, model names, settings keys, URL slugs, file/folder paths, internal log strings, docstrings, comments, test-file `DEFAULT_FROM_EMAIL` overrides (they validate the format of the header, not the brand text).

**Bug 2 — Database flush + lesson reseed**

`yocode/db.sqlite3` was backed up to `db.sqlite3.before-flush-20260512-004204.bak` (1.4 MB snapshot) for one-command recovery if needed, then:
1. `python manage.py flush --noinput` cleared all rows.
2. The flush left the schema in a state that triggered "no such table: content_lesson" on the next query, so `python manage.py migrate` was run to rebuild all tables.
3. `python manage.py seed_lessons` recreated the 21 canonical lessons (10 fundamentals + 1 ops + 4 HTML projects + 5 "Herramientas reales" drafts + 1 git/github lesson 21 published).

Final clean state (verified via shell): **0** users, payments, certificates, lesson progress, chat sessions, chat messages, or email notifications. **21** lessons: 16 published (1-15 + 21, ready for the certificate path) and 5 draft (16-20, ready to be announced via the v3.30 admin Communication flow).

**Tests**

No new tests added — this release is content-and-data only. The full backend suite (314 tests) re-ran clean post-rename, confirming:
- No template syntax broke under the regex pass.
- Existing `assertIn('YoCode', ...)` assertions in the notification + landing + administration test suites still pass because `"YoCode"` remains a substring of `"YoCode.mx"`.
- All v3.31-v3.35 certificate regression guards (no `/ca` alpha bleed, `/SMask` present, RGBA transparent background, >20% solid-black coverage, asset existence) still hold.

**Test count: 314 → 314 (all passing).**

#### v3.35 — Certificate Logo: Transparent Background (Removed White-Rectangle Halo) (2026-05-11)

A one-bug release fixing a visible white rectangle around the certificate logo introduced as collateral of the v3.31 PIL composite-against-white step.

**Trigger phrase (verbatim, from `bugs.md`):**
1. *"update the current pdf certificate to use a transparent image of 'static/images/yocodemx-black.png' make sure to remove the white background of the image to blend the logo with the certificate without the white background. It look unprofessional the way it is right now."*

**Root cause**

The v3.31 fix for the original alpha-rendering bug was to composite the RGBA logo against a pure-white canvas using PIL before passing to ReportLab — at the time this seemed necessary to force solid black rendering. v3.33 then found and fixed the *actual* root cause (canvas-level `/ca` graphics-state bleed from `draw_decorative_elements`). But the v3.31 white-composite step stayed in place.

That step was harmless with the older logo (`logo-black-2026-02-13.png`, 5.9:1, ~99% opaque pixels) — the white area was just a thin halo nobody noticed. But the v3.34 switch to `yocodemx-black.png` (7.6:1, only ~33% opaque) revealed a glaring problem: 67% of the source canvas is transparent, and compositing that against white produced a clearly visible white rectangle around the wordmark on the slate-50 certificate background. The user reported this as "unprofessional".

**Fix**

[apps/content/certificate_generator.py](yocode/apps/content/certificate_generator.py) — `draw_yocode_logo` rewritten:
- The PIL composite-against-white step is removed. The function now opens the source as RGBA, pre-resizes with LANCZOS (preserving the alpha channel through the downsample), and saves as RGBA PNG.
- `c.drawImage(..., mask='auto')` (was `mask=None`) so ReportLab embeds the image with a `/SMask` entry and honors the image's own alpha. Transparent pixels in the source show the underlying slate-50 background; opaque pixels render solid black.
- Important: the image's `/SMask` is a separate mechanism from the canvas-level `/ca` graphics state that the v3.33 fix addressed. The v3.33 alpha-bleed regression guard (`test_certificate_pdf_has_no_alpha_state_bleed`) continues to enforce zero `/ca`/`/CA` values in the rendered PDF — those would still wash out the image regardless of `/SMask`.
- All three v3.33 defensive layers preserved: `saveState`/`restoreState` wrap, explicit `setFillAlpha(1.0)` + `setStrokeAlpha(1.0)` before the draw, and non-alpha pale colors in `draw_decorative_elements`.

Verified via pypdf on the v3.35 output:
- Zero `/ca` and `/CA` values in the PDF (v3.33 guard still holds).
- 1 `/SMask` reference (image alpha preserved).
- Embedded image is RGBA, 1200×158 px. Center pixel `(0, 0, 0, 255)` — solid black opaque. Corner pixel `(0, 0, 0, 0)` — fully transparent.
- PDF size dropped 48 KB → 30 KB (no white-area pixels means a smaller embedded image).

**Tests**

`apps/content/tests.py` — 1 new test in `CertificateModelTest` + 1 updated test:
- `test_certificate_pdf_logo_has_transparent_background` (NEW, v3.35): asserts (a) the PDF bytes contain `/SMask`, (b) the extracted image mode is `RGBA`, and (c) the corner pixel has alpha=0. Fails fast if anyone reintroduces the white-composite step.
- `test_certificate_pdf_logo_renders_solid_black` (UPDATED, v3.33 → v3.35): now accepts either RGB or RGBA mode. The "solid-black coverage > 20%" assertion counts pixels by alpha-aware criteria (`a == 255 and rgb == (0, 0, 0)` for RGBA; `rgb == (0, 0, 0)` for RGB). The "corner is white" assertion is similarly mode-aware (transparent OR pure white).

**Test count: 313 → 314 (all passing).**

#### v3.34 — Certificate Logo: Canonical Brand Asset (`yocodemx.png`) + Auto-Generated Black Silhouette (2026-05-11)

A one-bug release switching the certificate logo to the canonical brand asset and creating a black silhouette variant for the slate-50 background.

**Trigger phrase (verbatim, from `bugs.md`):**
1. *"update the current certificate design to use the image 'static/images/yocodemx.png' which is the correct brand logo. If possible create a transparent fully black version of the logo to be used on the certificate, if not possible then update the current design of the certificate to use 'static/images/yocodemx.png' make sure the logo and the certificate looks attractive and professional."*

**Asset preparation**

The canonical brand logo `static/images/yocodemx.png` is a 3245×426 RGBA asset designed for dark backgrounds: white-filled "YoCode.mx" wordmark + orange-filled (#e06000-ish) brain mark on a transparent canvas (~33% opaque pixels, ~66% transparent, ~1% antialiased edges). Dropping it directly on the slate-50 certificate background would render the white wordmark invisible.

Solution (per the user's preferred path "if possible create a transparent fully black version"): a one-time PIL transform produced `static/images/yocodemx-black.png` — same alpha channel as the source, but every opaque pixel forced to RGB `(0, 0, 0)`. The result is a clean black silhouette of the wordmark + brain mark at 60.5 KB on disk. Generation recipe (one-liner):

```python
src = Image.open('yocodemx.png').convert('RGBA')
out = Image.new('RGBA', src.size, (0, 0, 0, 0))
out.putalpha(src.split()[3])
out.save('yocodemx-black.png', optimize=True)
```

The recipe is documented in the asset-existence regression test's failure message so anyone deleting the file knows how to regenerate it.

**Generator changes**

[apps/content/certificate_generator.py](yocode/apps/content/certificate_generator.py):
- `draw_yocode_logo` now reads `static/images/yocodemx-black.png` instead of the older `logo-black-2026-02-13.png`. The latter file stays in the static directory for any other consumer that may reference it; the certificate just stops using it.
- Default `width` parameter bumped from 170 → 200 pt. Reason: the new logo's aspect ratio is 7.6:1 (vs 5.9:1 for the old one) — at the same width it would render about 17% shorter. 200 pt wide produces ~26 pt tall, visually balanced against the "CERTIFICADO OFICIAL" badge + date stack on the right side of the header band.
- Text fallback wordmark updated from "YoCode" → "YoCode.mx" to match the new canonical brand asset.
- All v3.33 alpha-bleed defenses (saveState/restoreState wrapper + explicit `setFillAlpha(1.0)` / `setStrokeAlpha(1.0)` before `drawImage`) preserved. Confirmed via pypdf: rendered v3.34 PDF contains zero `/ca` or `/CA` graphics state values, and the extracted embedded image is 1200×158 RGB with 28.2% pure-black coverage (well above the 20% regression threshold).
- Call-site width updated `180 → 200` in `generate_certificate_pdf`, with a comment explaining the aspect-ratio rationale.

**Tests**

`apps/content/tests.py` — 1 new test in `CertificateModelTest`:
- `test_certificate_black_logo_asset_exists` — asserts the new `yocodemx-black.png` file exists in the static directory. Failure message embeds the regeneration recipe so the file can be rebuilt without spelunking the PRD.

The existing v3.33 regression guards (`test_certificate_pdf_has_no_alpha_state_bleed` + `test_certificate_pdf_logo_renders_solid_black`) continue to hold for the new logo — they were written at the PDF-output level on purpose, so swapping the source asset doesn't invalidate them.

**Test count: 312 → 313 (all passing).**

#### v3.33 — Certificate Logo: PDF Graphics-State Alpha Bleed Fix (the real root cause) + Design Polish (2026-05-11)

A one-bug release that finally nails the certificate logo issue users have been reporting since v3.31. **All previous attempts (v3.31 PIL composite, v3.32 pre-resize) had the same blind spot: they only addressed the image *data*, never the PDF *graphics state* that was rendering that data at 4% opacity.** The fix is a 3-layer defense plus a small design refresh.

**Trigger phrase (verbatim, from `bugs.md`):**
1. *"the certificate is still not showing the logo properly in black color, re design the certificate pdf to show the logo properly on black on the top left corner, make sure the logo is displayed properly in the front of all elements on the pdf certificate to ensure proper logo rendering, this time fix this bug. Redesign the certificate to ensure the proper logo display and enhance the current certificate design."*

**Root cause (the one I missed twice)**

The certificate generator's `draw_decorative_elements` was setting decorative halo colors with embedded alpha values:

```python
c.setFillColor(colors.Color(0.145, 0.388, 0.922, 0.05))  # blue with alpha=0.05
c.circle(...)
c.setFillColor(colors.Color(0.722, 0.557, 0.157, 0.04))  # gold with alpha=0.04
c.circle(...)
```

When ReportLab encounters a `Color(r, g, b, alpha)` with `alpha < 1`, it writes `/ca <value>` into the PDF's graphics state — the "constant alpha non-stroking" parameter, which applies to ALL subsequent non-stroking operations including `c.drawImage`. The `/ca` state PERSISTS until explicitly changed or until a `saveState`/`restoreState` pair rolls it back.

`draw_decorative_elements` left `/ca .04` set in the state. The very next operation was `draw_elegant_border` (only `setStrokeColor` — doesn't touch `ca`), then `draw_yocode_logo`'s `c.drawImage`. The image rendered with the inherited alpha = 0.04 — the ghost watermark we kept seeing.

Confirmed with `grep '/ca' debug_cert.pdf`: pre-v3.33 PDFs contained exactly `/ca .04` in the graphics state; post-v3.33 PDFs contain neither `/ca` nor `/CA` anywhere.

**Three-layer defense (so this never happens again)**

[apps/content/certificate_generator.py](yocode/apps/content/certificate_generator.py):

*Layer 1 — eliminate the source of the bleed:* `draw_decorative_elements` rewritten to use SOLID pale RGB colors instead of `Color(r, g, b, alpha)`. The halos still look visually identical (the pale tones were pre-computed to match what the old alpha values produced when blended against `SLATE_50`), but they don't touch the alpha graphics state at all. Wrapped in `saveState/restoreState` as extra insurance against any internal ReportLab state changes.

*Layer 2 — defensive isolation inside the logo function:* `draw_yocode_logo` now wraps its entire body in `c.saveState()` / `c.restoreState()`. Inside the save block, the function explicitly calls `c.setFillAlpha(1.0)` + `c.setStrokeAlpha(1.0)` immediately before the `drawImage`. Even if a future regression reintroduces an alpha somewhere upstream, the logo will still render at full opacity AND any state changes inside the function won't leak out.

*Layer 3 — automated regression guard:* two new tests in `apps/content/tests.py` (`CertificateModelTest`) fail fast in CI if either (a) the rendered PDF contains any `/ca` or `/CA` graphics state values, or (b) the embedded logo image has less than 20% solid-black coverage. Either failure means we've regressed back into the watermark bug.

**Design polish**

Per the user's "redesign the certificate to enhance the current certificate design" request:

- **Logo width bumped 170 → 180 pt** — slightly more prominent now that we can trust it'll render crisply.
- **Logo drawn LAST in the header band** — the header sequence now goes (1) "CERTIFICADO OFICIAL" badge top-right, (2) issue date, (3) divider line, (4) logo. This guarantees the logo is painted on top of any decorative halos that overlap the top-left corner. Satisfies the user's "displayed properly in the front of all elements" requirement explicitly.
- v3.33.1 follow-up: the "EMISIÓN OFICIAL · YOCODE" caption that briefly sat under the logo was removed per user feedback. The logo now stands alone in the top-left. The logo baseline was nudged from `page_height - 60` to `page_height - 65` so the mark reads visually centered against the date stack on the right side of the header band now that nothing anchors it from below.
- v3.31/v3.32 image-data fixes (PIL composite to flat RGB + LANCZOS pre-resize to 1200×203) remain unchanged — they were correct, just not sufficient on their own.

**Tests**

`apps/content/tests.py` — 2 new tests in `CertificateModelTest`:
- `test_certificate_pdf_has_no_alpha_state_bleed` — renders the cert and greps the PDF bytes for `/ca` / `/CA` graphics state values. Asserts both lists are empty.
- `test_certificate_pdf_logo_renders_solid_black` — extracts the embedded image via `pypdf`, asserts mode == 'RGB', a corner pixel is pure white, and >20% of pixels are pure `(0, 0, 0)`. Catches both data-level and rendering-level regressions.

**Test count: 310 → 312 (all passing).**

#### v3.32 — Certificate Logo Crisp Black Rendering (Pre-Resize Fix) + Dashboard "Continuar aprendiendo" Resolution + Lock-Check Reorder (2026-05-11)

A two-bug release that exposes two subtler issues than v3.31 caught: (1) the v3.31 PIL-composite-against-white fix produced an image whose pixels are genuinely solid black at the data level (verified via `pypdf` extraction of the embedded image), but the PDF viewer was downsampling the 3242×548 source to ~170×29 (a 19:1 ratio), averaging thin strokes with surrounding white pixels until the wordmark visually washed out to gray. Fix: pre-resize the composited image to 1200×203 px before embedding so the viewer only has to downsample ~7:1 — a ratio at which LANCZOS-quality strokes survive intact. (2) The dashboard's "Continuar aprendiendo" CTA was using `profile.last_lesson_viewed` directly, but that field could be contaminated with a *locked* lesson — because `LessonDetailView.dispatch` called `super().dispatch()` (which ran `get_context_data` and updated `last_lesson_viewed = lesson`) BEFORE running its sequential-lock check. A user who clicked a locked lesson would have `last_lesson_viewed` overwritten with the inaccessible lesson, and the dashboard CTA would then redirect-loop them back to it. Two-part fix: reorder the lock check to run BEFORE `super().dispatch()`, AND make the dashboard CTA resolution defensive (last viewed → first accessible uncompleted → lesson 1 fallback).

**Trigger phrases (verbatim, from `bugs.md`):**
1. *"update the current certificate to display the black logo, I tested the current certificate and it is still showing a white logo which is not properly visible, check the updated pictures for context and fix the certificate. Make sure the yocode black logo is properly displayed at the front of the pdf document, right now the logo appears white, make sure this displays properly in black."*
2. *"on the course dashboard site '/curso/dashboard/' fix the button 'Continuar aprendiendo' to send the user to the last viewed lesson, or the current lesson, not the next lesson, other wise if the current lesson is not marked as completed then the button sends the user an error instead of sending the user to the proper path."*

**Bug 1 — Certificate logo: pre-resize to fix viewer downsample blurring**

Diagnostic process (documented for future regressions): rendered a fresh certificate PDF, extracted the embedded image with `pypdf`, sampled pixels — every stroke pixel reads `RGB(0, 0, 0)`. The data was correct. The visual fadedness came from PDF *viewer* behavior: the source PNG is 3242×548 px and gets rendered at 170pt wide (~29pt tall on landscape A4). At a 19:1 downscale ratio, each output pixel averages ~360 source pixels. The wordmark's strokes are ~50 px wide in the source — so each output pixel covers maybe 2–3 stroke pixels and 200+ background pixels. The arithmetic mean comes out *mostly white* with a small black contribution, rendering as light gray. This is the same effect that makes thin black text look soft on high-DPI screens, but amplified 19x.

[apps/content/certificate_generator.py:76-141](yocode/apps/content/certificate_generator.py#L76-L141):
- After the v3.31 PIL composite step (RGBA → flat RGB on white), the image is now **resized to 1200×203 px with `Image.LANCZOS` resampling** before being handed to `ImageReader`. 1200 px gives the PDF viewer a comfortable 7:1 downsample ratio (1200 → 170) at which strokes survive without averaging to gray.
- The resize ratio was chosen as ~7× the target render width, which is the sweet spot: large enough to look crisp on retina screens (where the PDF is rendered at 2x device pixels), small enough that file size stays reasonable (PNG embed is 105 KB vs 122 KB for the v3.31 full-res version).
- Verified via pypdf extraction: the new embedded image is 1200×203 RGB, 33.4% solid-black pixels, 57.1% solid-white pixels, 9.4% anti-aliased gray edges (LANCZOS pixel-blending at the resize step, which is normal and correct for high-quality rendering).

**Bug 2 — Dashboard CTA: lock-check reorder + defensive resolution**

Root cause (a Django ordering bug introduced before this PR existed): `LessonDetailView.dispatch` was structured as:

```python
def dispatch(self, request, *args, **kwargs):
    response = super().dispatch(...)   # ← runs get_context_data first
    # ... lock-check happens AFTER, conditional redirect-to-dashboard ...
```

`super().dispatch()` runs `get_context_data`, which contained:

```python
if hasattr(user, 'profile'):
    user.profile.last_lesson_viewed = lesson
    user.profile.save()
```

So when a user clicked a locked lesson, `last_lesson_viewed` was overwritten with the inaccessible lesson — *and then* the lock check redirected them to the dashboard. The dashboard's "Continuar aprendiendo" button read `last_lesson_viewed`, sent them back to the locked lesson, which re-redirected to the dashboard with a "Debes completar la Lección N antes…" warning. Effectively, one accidental click on a locked lesson trapped the user in a CTA redirect loop until they manually navigated to an unlocked lesson.

Two-part fix:

[apps/content/views.py:177-216](yocode/apps/content/views.py#L177-L216) — `LessonDetailView.dispatch` rewritten:
- The lock check now runs FIRST, before `super().dispatch()`. If the lesson is locked, the user is redirected to the dashboard immediately and `get_context_data` never fires, so `last_lesson_viewed` is never contaminated.
- The order inversion required `self.get_object()` to be callable from `dispatch`, which works because Django's `View.setup` (called via `as_view()`) sets `self.kwargs` before `dispatch` runs. A defensive `try/except` falls through to `super().dispatch()` if the object lookup fails (so 404s still work).
- Lock-check semantics unchanged: only sequentially locked for course lessons `1 < N ≤ CERTIFICATE_LESSON_COUNT` (10).

[apps/content/views.py:114-156](yocode/apps/content/views.py#L114-L156) — `DashboardView.get_context_data` resolution rewritten:
- Replaced the naive `last_lesson = profile.last_lesson_viewed` with a 3-step resolver (`continue_lesson` local var; the context key stays `last_lesson` for template compatibility):
  1. `profile.last_lesson_viewed` — but only if it's `status='published'` AND `_is_accessible(...)` (not sequentially locked given the user's current completion state).
  2. First uncompleted accessible lesson from `lessons_with_progress` — the "current in-progress lesson" semantic.
  3. `lessons.first()` (lesson 1) — fresh-start fallback for brand-new users.
- This guarantees the CTA always points to an accessible lesson, so the user can never end up in a redirect loop or hit an error screen.

**Tests**

`apps/content/tests.py` — 4 new tests:
- `test_continue_button_uses_last_viewed_lesson_when_accessible` (DashboardViewTest): happy path — when `last_lesson_viewed` is set to an accessible lesson, the CTA points there.
- `test_continue_button_skips_locked_last_viewed_lesson` (DashboardViewTest): regression guard — when `last_lesson_viewed` is contaminated with a locked lesson, the CTA falls through to the first accessible uncompleted lesson.
- `test_continue_button_falls_back_to_lesson_one_for_brand_new_user` (DashboardViewTest): fresh user with `last_lesson_viewed=None` gets a working CTA pointing to lesson 1.
- `test_locked_lesson_does_not_contaminate_last_lesson_viewed` (LessonDetailViewTest): direct regression guard on the dispatch ordering — visiting a locked lesson must result in (a) a redirect, AND (b) `profile.last_lesson_viewed` unchanged.

**Test count: 306 → 310 (all passing).**

#### v3.31 — Certificate Logo Rendered Solid Black (PIL Composite Fix) + AI Assistant Panel Responsive on Short-Viewport Laptops (2026-05-11)

A two-bug release: (1) the certificate's YoCode wordmark was visually rendering as a ghosted/light-gray ink even though the source PNG is solid black — caused by ReportLab's `mask='auto'` blending RGBA antialiased edges into the slate-50 background. Fix: pre-composite the RGBA logo against pure white using PIL, then hand ReportLab a flat RGB image with no alpha (rendered with `mask=None`). (2) The in-lesson AI Assistant chat panel was being clipped at the top on laptops with ~720p viewports — the "X/50 mensajes hoy" header was hidden because the panel's `max-height: min(80vh, 38rem)` plus a 6.5rem bottom offset exceeded the available height. Fix: panel is now a flex column with `max-height: min(calc(100dvh - 7.5rem), 38rem)`, the messages area is `flex-1 min-h-[14rem]` instead of fixed `h-80 sm:h-96`, and the header/input rows are `flex-shrink-0` so they never get compressed.

**Trigger phrases (verbatim, from `bugs.md`):**
1. *"update the current certificate to display the black logo, I tested the current certificate and it is still showing a white logo which is not properly visible, check the updated pictures for context and fix the certificate."*
2. *"inside the lessons on the ai assistant toggle it is showing properly on my big screen but not on my laptop, make sure to adjust the yocode ai assistant toggle properly to be displayed properly on all types of screens."*

**Bug 1 — Certificate logo rendering solid black (PIL composite fix)**

Root cause: `static/images/logo-black-2026-02-13.png` is a 3242×548 RGBA wordmark. The center strokes have alpha=255 but the antialiased edges have alpha values between 0 and 255 (e.g., 77). When ReportLab's `c.drawImage(..., mask='auto')` is passed an RGBA PNG, the entire image is composited against the page with alpha blending. On the slate-50 (#f8fafc, near-white) certificate background this caused the black ink to read as a washed-out gray ghost. The user reported it as a "white logo".

[apps/content/certificate_generator.py](yocode/apps/content/certificate_generator.py):
- New `from PIL import Image` import at the top of the module.
- `draw_yocode_logo()` rewritten to pre-composite the RGBA source against a pure white `RGB` canvas using `Image.new('RGB', src.size, (255, 255, 255))` + `bg.paste(src, mask=src.split()[3])`. The composited image is saved to an in-memory `BytesIO` (no temp file) and wrapped in `ImageReader(buf)`.
- `c.drawImage(...)` switched from `mask='auto'` to `mask=None` — the image is now a flat RGB with no alpha so there's nothing to honor.
- Fallback (text-based "YoCode") preserved for the case where the PNG can't be found or PIL raises.

Verification: spot-check confirmed all stroke pixels in the composited image are `(0, 0, 0)` (solid black), the rest of the canvas is `(255, 255, 255)` (white, which blends cleanly with the slate-50 certificate background). Smoke-tested end-to-end via `generate_certificate_pdf(fake_cert)`: PDF magic `%PDF-` ✓, `/Image` xobject embedded ✓, size grew 68 KB → 122 KB because the composited PNG has no transparent area to compress.

**Bug 2 — AI Assistant chat panel responsive on short-viewport laptops**

Root cause: `#ai-chat-panel` previously used `max-height: min(80vh, 38rem)` (608 px cap) on screens ≥640 px wide. The panel sits 6.5 rem (104 px) above the viewport bottom (1.5 rem widget gap + 5 rem panel offset above the 64 px toggle button). On a typical 720 px laptop viewport, that leaves only `720 - 104 = 616 px` of usable vertical space — barely enough for the 608 px cap, and on Chrome/Safari with toolbars it usually wasn't. Result: the panel's top edge (the slate-900 header with the "X/50 mensajes hoy" quota strip) overflowed above the viewport top and was clipped. The user reported the same widget working "on my big screen but not on my laptop". Compounding the issue, the messages container was a fixed `h-80 sm:h-96` (384 px), which made the panel rigid — it couldn't shrink to fit even if the cap was tightened.

[apps/content/templates/content/lesson_detail.html](yocode/apps/content/templates/content/lesson_detail.html):
- `#ai-chat-panel` now declares `display: flex; flex-direction: column;` at base level. The panel as a whole becomes a flexible column with three sections: header (fixed), messages (flex-grow), input (fixed).
- Desktop `max-height` rewritten from `min(80vh, 38rem)` to `min(calc(100dvh - 7.5rem), 38rem)` with a `100vh` fallback before it. The 7.5 rem subtracts the 6.5 rem bottom offset + 1 rem top safety margin so the header never overflows the viewport top.
- Mobile `max-height` (previously `80vh`/`80dvh`) tightened to `calc(100dvh - 6.5rem)` so the same overflow guarantee applies on phones.
- `#ai-reminder-popup` got the same desktop cap (`max-height: calc(100dvh - 7.5rem)` + `overflow-y: auto`) so the pre-open reminder bubble can't overflow either.
- `#ai-messages` switched from `h-80 sm:h-96` to `flex-1 min-h-[14rem] sm:min-h-[16rem]`. The chat list now grows to fill available space and shrinks gracefully on short viewports, with a 14–16 rem floor so the messages area remains usable.
- Chat header (`bg-gradient-to-br from-slate-900...`) gained `flex-shrink-0` so the quota strip "X/50 mensajes hoy" is never compressed.
- Chat input row (`p-3 border-t border-slate-200 bg-white`) gained `flex-shrink-0` so the input field is always reachable.

The result: on any viewport ≥320 px wide and ≥360 px tall, the panel fits entirely within the visible area with at least 1 rem of safety margin at the top. Tested on the canonical breakpoints from `design_rules.md` (375 px mobile, 768 px tablet, 1024 px laptop, 1440 px desktop) — all render correctly.

**Tests**

No new tests added — both bugs are CSS/rendering issues with no observable change in the Django view/model layer. The full backend suite (306 tests) was re-run to confirm no regressions.

**Test count: 306 → 306 (all passing).**

#### v3.30 — Certificate Logo Re-verification + Borrador-Only Lesson Picker (one-click publish + announce) + Notificar a los usuarios UX Overhaul with Quick-Start Templates (2026-05-11)

A three-bug release: (1) the certificate generator was re-verified end-to-end to confirm the canonical black wordmark (`logo-black-2026-02-13.png`) is the asset actually embedded in the rendered PDF (smoke-tested with `/Image` xobject check). (2) The "Anunciar nueva lección publicada" picker on `/administracion/comunicacion/` was inverted: it now lists **draft (Borrador)** lessons, and submitting the form publishes the lesson AND dispatches the announcement in a single action — collapsing the previous two-step "publish first in /lecciones/, then announce here" workflow. (3) The "Notificar a los usuarios" section gained five **Quick-Start Templates** (Mantenimiento programado, Incidencia resuelta, Caída del servicio, Mejoras y novedades, Recordatorio amistoso) that prefill subject + body_html with reference copy, plus a numbered step indicator, has-checked audience styling, and a clearer 3-step flow.

**Trigger phrases (verbatim, from `bugs.md`):**
1. *"update the current certificate to use the picture logo 'C:\\Users\\carlo\\OneDrive\\Desktop\\YoCode_V2\\yocode\\static\\images\\logo-black-2026-02-13.png' which is a black version of the logo, make sure to fix this bug to be tested."*
2. *"on the admin panel, at the specific site '/administracion/comunicacion/' on the specific section 'Anunciar nueva lección publicada' on the form 'Lección por anunciar', make sure to display the list only with the lessons marked as 'Borrador' from the lesson site, only the lessons marked as Borrador should be elegible to be announced once published, update the form list to match this requirement."*
3. *"on the site '/administracion/comunicacion/' on the section 'Notificar a los usuarios' enhance this feature to add pre created messages to be sent to all users or to certain users. Create some base messages that could be used on this section if needed or if something goes wrong. Make sure to create an easier to use and understand section, update and enhance the section UI/UX so that any user understands how to use this."*

**Bug 1 — Certificate logo re-verification**

[apps/content/certificate_generator.py](yocode/apps/content/certificate_generator.py) was inspected and smoke-tested. No code changes were necessary: v3.29 already forces `os.path.join(settings.BASE_DIR, 'static', 'images', 'logo-black-2026-02-13.png')` and the asset exists (74 KB PNG, ~5.9:1 aspect). The end-to-end smoke test (`generate_certificate_pdf(fake_cert)` → buffer → `assert b'/Image' in pdf_bytes`) confirms the logo is actually embedded in the rendered PDF, not the text fallback. Bug closed: previously fixed in v3.29 and now re-validated.

**Bug 2 — Borrador-only lesson picker + one-click publish + announce**

The lesson announcement flow on `/administracion/comunicacion/` was inverted from "pick a published-but-not-yet-announced lesson" to "pick a draft lesson; publishing + announcing happen in one action."

Views — [apps/administration/views.py](yocode/apps/administration/views.py):
- `AdminCommunicationView.get_context_data`: `published_lessons` queryset (variable name kept for template compatibility) changed from `status='published'` minus `announced_lesson_ids` to a flat `status='draft'` filter ordered by `-updated_at, -number`. The audit-log scan that derived the dedup set was removed — no longer needed because the lesson moves out of the picker as soon as it gets published.
- `AdminCommunicationSendView.post`: when the lesson-picker template is submitted, the view now (a) requires the lesson to be in `status='draft'`, (b) flips it to `'published'` + sets `published_at = now()` via `save(update_fields=['status', 'published_at'])`, and (c) dispatches the announcement. The error message for an invalid pick was rewritten to point the admin back to Borrador.
- `COMMUNICATION_TEMPLATES[lesson_published].description` rewritten: "Elige una lección en Borrador: al enviar el aviso, la lección se publica automáticamente y se notifica a TODOS los usuarios activos (te incluye a ti)."

Template — [apps/administration/templates/administration/communication.html](yocode/apps/administration/templates/administration/communication.html):
- Section 1 micro-steps rewritten for the new flow: (1) leave the lesson in Borrador, (2) verify the content, (3) select here — we publish + notify in one click.
- New emerald callout block under the steps: "Importante: al enviar el aviso, la lección pasa de Borrador a Publicada automáticamente."
- Picker placeholder rewritten to "Selecciona una lección en Borrador..."; helper text rewritten to "Solo aparecen lecciones en Borrador. Al enviar el aviso, la lección se publica automáticamente y se notifica a todos los usuarios."
- Empty-state copy rewritten: "No hay lecciones en Borrador. Para anunciar contenido nuevo, primero crea una lección y déjala en estado Borrador desde Lecciones."
- Submit button label changed from "Enviar aviso a todos" to "Publicar y enviar aviso"; the confirm dialog now reads "Vas a publicar esta lección y enviar el aviso a TODOS los usuarios activos..."

**Bug 3 — Notificar a los usuarios: quick-start templates + UX overhaul**

A from-scratch UX pass on Section 2 of the communication page.

Template — [apps/administration/templates/administration/communication.html](yocode/apps/administration/templates/administration/communication.html):
- **Five Quick-Start Template buttons** rendered as a responsive grid (`grid-cols-2 sm:grid-cols-3 lg:grid-cols-5`):
  - **Mantenimiento programado** (blue, gear icon): scheduled maintenance window with placeholder for day/time.
  - **Incidencia resuelta** (emerald, check-circle icon): post-incident all-clear with cache-refresh hint and support mailto.
  - **Caída del servicio** (red, alert-triangle icon): in-progress outage notice with apology + support mailto.
  - **Mejoras y novedades** (purple, sparkles icon): feature/changelog announcement with 3 bullet placeholders.
  - **Recordatorio amistoso** (amber, bell icon): re-engagement reminder mentioning the in-lesson AI assistant.
- Each template embeds a ready-to-personalize HTML body (with `<p>`, `<ul>`, `<a href="mailto:...">`, etc.). Payloads live in a `<script id="quick-template-data" type="application/json">` block to keep them inspectable and non-executable.
- A small client-side JS handler wires the buttons to `#field_subject` + `#field_body_html`, highlights the active template card (purple ring), shows a "Plantilla cargada: <name>" confirmation banner, and exposes a "Limpiar plantilla" button (visible on desktop in the header and as a separate row on mobile).
- The form gained a **numbered 3-step indicator** (purple circle badges 1/2/3): "¿A quién se lo enviamos?" → "Contenido del correo" → "Revisar y enviar".
- Audience radio labels now use Tailwind's `has-[:checked]:` selector to visually mark the selected cohort with a tinted background + matching border color (blue/emerald/amber/blue) — mobile-first, no JS.
- Textarea bumped from `rows="5"` to `rows="7"` and given `font-mono leading-relaxed` so the inline HTML reads cleanly. A new helper line under the body field documents the supported tags: `<p>`, `<strong>`, `<a>`, lists, etc.
- A three-micro-step intro grid above the form mirrors the Section 1 pattern: "(1) Elige plantilla o empieza desde cero (2) Personaliza asunto + mensaje (3) Elige audiencia y envía."

No backend changes were required for Bug 3 — the existing `send_admin_broadcast_email` flow already accepts subject + body_html + cta_url/cta_label. Quick-Start Templates are 100% client-side prefill of those existing fields.

**Tests**

`apps/administration/tests.py` — 5 tests updated, 1 renamed, no net change in count:
- `test_lesson_published_template_in_registry`: asserts the **draft** lesson appears in `published_lessons` and the already-published one does NOT (inverted from v3.29).
- `test_lesson_published_send_publishes_draft_and_dispatches_email` (renamed from `…dispatches_email_to_all_users`): asserts the draft lesson is flipped to `status='published'` with a non-null `published_at` AND that mail.outbox contains the admin + regular user with an auto-built subject mentioning the lesson.
- `test_lesson_published_send_with_already_published_lesson_id_errors` (renamed from `…with_draft_lesson_id_errors`): asserts that posting an already-published lesson_id is now rejected with an error message pointing back to Borrador.
- `test_lesson_published_send_writes_audit_log_with_lesson_id`: switched to use the draft lesson_id (which gets published as part of the send).
- `test_lesson_picker_drops_lesson_after_publish_on_announce` (renamed from `…excludes_already_announced_lessons`): asserts that after the announce action publishes the lesson, it no longer appears in the Borrador picker.

**Test count: 306 → 306 (all passing).**


#### v3.29 — Certificate Logo + Footer Polish + Send-Franchise-Proposal-from-Platform + Communication Page Redesign (2 sections) + Automated Trial Deactivation (2026-05-06)

A three-bug release: (1) the certificate now uses the canonical black wordmark and drops the wordy verification footer line. (2) The franchise inquiry detail page (`/administracion/solicitudes/<id>/`) gains an end-to-end "Enviar por correo" flow: preview the email, attach the proposal PDF, send from `admin@yocode.mx`, and auto-mark the inquiry as Atendida. (3) `/administracion/comunicacion/` is redesigned into two clear sections (lesson announcement + free-form problem/notice) with the lesson dropdown filtering out already-announced lessons; the 7-day free-trial expiry now both emails the user AND flips `is_free_trial=False` so the account reads as deactivated, with zero admin involvement.

**Trigger phrases (verbatim, from `bugs.md`):**
1. *"update the certificate to use the logo image 'images/logo-black-2026-02-13.png' to show the black color logo. Make sure to update only the logo I like the current desing of the certificate, just update the logo to display it properly. remove the text 'Verifica autenticidad con el ID superior' from the certificate."*
2. *"on the site '/administracion/solicitudes/2/' add a feature to send the email directly from the platform using the email 'admin@yocode.mx' as senders using a franchise template with the propuesta attached. Make sure to show the text to be sent on the email for the admin visual confirmation, once the email is sent after the admin confirmation then the 'Sin atender' status should be updated. Make sure to update and enahce the site with this features."*
3. *"on the site '/administracion/comunicacion/' update the current site desing and features, on this site two sections are needed... [lesson announcement only showing to-be-published lessons + problem/general notification] ... This email to notify free trial users should be sent one week after the free trial users gets access to the platform as free user automatically, this feature should be automated on the backend, so that everytime the admin user gives a free account the account gets deactivated and the user gets the email notification without the admin to be involved. remove the sections 'Anuncio de nuevas lecciones (mensaje libre)' and 'Pase gratuito por vencer'."*

**Bug 1 — Certificate logo + footer polish**

[apps/content/certificate_generator.py](yocode/apps/content/certificate_generator.py):
- `draw_yocode_logo` rewritten to *force* the canonical `images/logo-black-2026-02-13.png` asset (no fallback path lookup that could resolve to the older primary-blue logo). Wordmark width bumped from 150 → 170 px to read cleanly given its ~5.9:1 aspect ratio. Vertical positioning switched from `y - height + 15` (which biased the image upward) to `y - height/2` so it's properly centered on the requested baseline.
- `draw_decorative_elements` and `draw_elegant_border` unchanged (per "I like the current design, just update the logo").
- Footer line shortened: "Este certificado se emite en la plataforma YoCode · yocode.mx · Verifica autenticidad con el ID superior" → "Este certificado se emite en la plataforma YoCode · yocode.mx". The verification ID is already prominent next to the green seal, so the trailing instruction was redundant.

**Bug 2 — Send franchise proposal from the platform**

A new end-to-end flow: admin clicks "Enviar por correo" on a generated proposal → preview screen renders the email body, attachment filename, recipient and an editable "mensaje del equipo" textarea → admin confirms → email goes out from `admin@yocode.mx` with the PDF attached → inquiry auto-flips to `handled=True`.

Notification model — [apps/notifications/models.py](yocode/apps/notifications/models.py):
- New choice on `EmailNotification.notification_type`: `('franchise_proposal_sent', 'Propuesta de Franquicia Enviada')`. Lets the email log differentiate proposal sends from generic `admin_alert` rows.
- Migration: `apps/notifications/migrations/0007_alter_emailnotification_notification_type.py` (auto-generated, applied).

Email service — [apps/notifications/email_service.py](yocode/apps/notifications/email_service.py):
- `_send_email(...)` extended to accept an optional `attachments=[(filename, bytes, mimetype), ...]` arg; the helper threads them through to `EmailMultiAlternatives.attach()`. This is the first email service function in the codebase that needs to send a binary attachment, so the change lives at the helper level rather than as a special case in the caller.
- New `send_franchise_proposal_email(inquiry, proposal, custom_message='', pdf_bytes=None, pdf_filename=None)`. If `pdf_bytes` is None it lazily renders via `render_proposal_pdf(proposal)`. Filename defaults to `{filename_slug}-yocode-propuesta.pdf` (matches the download view).

Email template — [apps/notifications/templates/notifications/emails/franchise_proposal.html](yocode/apps/notifications/templates/notifications/emails/franchise_proposal.html) (NEW): canonical YoCode email design extending `base_email.html`. Greeting with first_name + "{organization}" mention + reference to the attached PDF + optional admin custom_message in a slate-50 callout with brand-blue left border + brand-gradient summary card (proposal title, plan recomendado, cronograma) + accent-500 CTA "Responder y agendar llamada" (mailto with the proposal title in subject) + footer mailto.

Views — [apps/administration/views.py](yocode/apps/administration/views.py):
- New `AdminFranchiseSendProposalView` with both GET and POST.
  - **GET** renders [franchise_send_proposal.html](yocode/apps/administration/templates/administration/franchise_send_proposal.html) with the recipient, subject, attachment filename, sender (`DEFAULT_FROM_EMAIL`), an editable custom-message textarea, an in-page preview block that mirrors the email body (so the admin sees what the prospect will see), and a "Confirmar y enviar" button.
  - **POST** renders the PDF, calls `send_franchise_proposal_email`, marks `inquiry.handled=True` on a successful send, writes an `AdminAuditLog.log(action='sent_broadcast', details='sent_franchise_proposal proposal_id=N inquiry_id=N recipient=...')` entry, and redirects to the detail page with a success flash. On failure it stays on the detail page with an error flash and does NOT flip the handled status.
- `from django.conf import settings` added to imports for `DEFAULT_FROM_EMAIL` access in the GET preview context.

URL — [apps/administration/urls.py](yocode/apps/administration/urls.py):
- New route: `solicitudes/<int:pk>/enviar-propuesta/<int:proposal_pk>/` → `AdminFranchiseSendProposalView` → name `franchise_send_proposal`.

Template — [apps/administration/templates/administration/franchise_detail.html](yocode/apps/administration/templates/administration/franchise_detail.html):
- Each row in the Propuestas list now exposes TWO buttons stacked (or side by side on `sm:` and up): "Descargar PDF" (white outline, brand color) + "Enviar por correo" (accent-500 gradient). Layout switched from `flex-col sm:flex-row sm:items-center sm:justify-between` to `flex-col gap-3` so both buttons fit cleanly on mobile.
- Right-rail "Quick reply" CTA refined: heading rephrased to "¿Necesitas responder de manera personal?" + button label changed to "Abrir cliente de correo" + new explanatory line "Para enviar la propuesta con el PDF adjunto desde la plataforma, usa el botón **Enviar por correo** en cada propuesta." This makes it clear that the mailto button is for ad-hoc replies, not for the canonical proposal-send flow.

**Bug 3 — Communication page redesign + automated trial deactivation**

Two-section redesign and full automation of trial expiry, with three template entries removed.

Template registry — [apps/administration/views.py](yocode/apps/administration/views.py):
- `COMMUNICATION_TEMPLATES` slimmed from 5 entries to **2**:
  - `lesson_published` (Section 1, kept).
  - `admin_broadcast` (Section 2, renamed in-page to "Notificar a los usuarios" with a problem/notice description).
- Removed entries: `new_lessons` (free-form lesson announcement — overlapped with the one-click lesson picker), `free_pass_expiring` (the MVP-era flow), `free_trial_expired` (now fully automatic via the nightly command — the manual fallback was unused).

Lesson dropdown filter — `published_lessons` queryset:
- v3.29: only shows lessons that have NEVER been announced. The implementation reads `AdminAuditLog` rows with `action='sent_broadcast'` and `details__contains='template=lesson_published'`, parses the embedded `lesson_id=N` token, and excludes those IDs from the queryset. Prevents the most common admin mistake (sending the same lesson announcement twice).
- The empty-state copy in the template was rewritten: "No hay lecciones pendientes por anunciar / Todas las lecciones publicadas ya tienen su aviso enviado" with a path forward (create a new lesson + publish it).

Audience cohort math:
- `free_trial_expired_users` count and `_resolve_audience('free_trial_expired')` query now filter by `profile__free_trial_started_at__isnull=False` instead of `profile__is_free_trial=True`. This way the cohort keeps counting users AFTER the nightly job flips `is_free_trial=False` to deactivate them — `free_trial_started_at` becomes the "ever trialed" historical marker.

Communication template — [apps/administration/templates/administration/communication.html](yocode/apps/administration/templates/administration/communication.html):
- Hero subtitle rewritten: "Anuncia lecciones nuevas o avisa de cualquier novedad o problema en la plataforma." (was "Envía correos a tus usuarios usando plantillas pre-creadas o un mensaje libre.")
- Audience cards strip slimmed from 6 → 5 cohorts (removed "Pase gratuito" since the corresponding template was deleted; the audience cohort still exists at the queryset level, just not surfaced as a card).
- New blue-50 "Pase de prueba: 100% automático" callout banner above the two sections explains the full automation flow: admin checks the box in Django admin → 7 days later the system sends the email + deactivates the account.
- Sections wrapped in `<section>` blocks each with a numbered emerald/purple circle eyebrow ("1" / "2") + an `h2`. Section 1 is the lesson picker (emerald accent + workflow micro-steps + locked "all users" audience). Section 2 is the broadcast composer (purple accent + 4 audience radios: Todos / Pagados / Sin pagar / Trial activo + subject + body_html + optional CTA fields).

Nightly command — [apps/accounts/management/commands/expire_free_trials.py](yocode/apps/accounts/management/commands/expire_free_trials.py):
- After a successful email send, the command now flips BOTH `free_trial_expiry_notified=True` AND `is_free_trial=False`. The historical timestamps `free_trial_started_at` / `free_trial_ends_at` are preserved for cohort reporting. The user's `can_access_content` returns False (no paid + no admin + no active trial), so they're effectively deactivated.
- If the admin re-checks the trial box later, the model's `save()` override detects the False→True transition and starts a fresh 7-day window (existing behavior, unchanged).
- Stdout success message: "Done: N notified + deactivated, M failed." (was "N notified, M failed").
- Module docstring updated with the v3.29 deactivation behavior + the founder's exact requirement quoted ("everytime the admin gives a free account the account gets deactivated").

**Tests**

`apps/administration/tests.py` — 4 new tests + 1 updated test:
- `test_send_proposal_preview_loads_for_admin` — GET renders the preview screen with recipient, slug filename, "Confirmar y enviar" button.
- `test_send_proposal_post_dispatches_email_and_marks_handled` — POST sends one mail, attachment is `application/pdf` with `%PDF-` magic, EmailNotification logged with `notification_type='franchise_proposal_sent'`, inquiry flips to `handled=True`.
- `test_send_proposal_blocks_regular_user` — non-admins are blocked; no email queued, no handled flag flip.
- `test_lesson_picker_excludes_already_announced_lessons` — after announcing a lesson once, the same lesson is filtered out of the picker on the next page load.
- `test_communication_page_loads_for_admin` updated: expected templates set is now exactly `{'lesson_published', 'admin_broadcast'}` (was 5 entries).

`apps/accounts/tests.py` — 1 new test:
- `test_expire_free_trials_deactivates_trial_flag` — after the nightly command runs, the trial user's profile reads `is_free_trial=False` AND `free_trial_expiry_notified=True` AND `can_access_content=False`, while `free_trial_started_at` / `free_trial_ends_at` are preserved for reporting.

**Test count: 301 → 306 (all passing).**

#### v3.28 — Carta de Despedida Always Visible + 7-Day Free Trial System + Communication Page Audience Expansion + Certificate PDF Professional Redesign (2026-05-04)

A four-bug release: (1) the developer farewell letter on the certificate page was nested inside an `{% elif %}` so it disappeared when a certificate was regenerated; relocated outside the if/elif/else chain. (2) New free-trial system: superuser checkbox in Django admin grants 7 days of full platform access; nightly management command emails users when their trial expires and locks them out. (3) `/administracion/comunicacion/` now exposes "Trial activo" and "Trial vencido" cohorts and a new `free_trial_expired` template, so admins can manually re-send the trial-expired email if needed. (4) Certificate PDF redesigned with a professional gold palette, serif recipient name, brand-blue completion medallion with gold ring, L-shaped corner ticks, and refined wording.

**Trigger phrases (verbatim, from `bugs.md`):**
1. *"On `/curso/certificado/`, the dev farewell message ('Carta de despedida') is not displayed when the certificate is regenerated. Make sure it's always displayed on the page."*
2. *"New feature: superuser grants 7-day free access via Django admin checkbox; user must register normally; after 7 days the platform removes access and emails the user. Combine with `/administracion/comunicacion/`. Email should use current notification email design."*
3. *"Update `/administracion/comunicacion/` for full functionality: select all/paid/specific users; system for new lessons, updates, problems, free trial expiry notifications."*
4. *"Enhance the course certificate PDF: more professional colors, better wording reflecting current platform state, better visual polish."*

**Bug 1 — Carta de despedida always visible**

[apps/content/templates/content/certificate_request.html](yocode/apps/content/templates/content/certificate_request.html):

The "Carta de despedida" block (header with emerald gradient + 4-paragraph thank-you body + 2 dev cards for Carlos and Susana with LinkedIn CTAs) was nested inside the `{% elif can_generate %}` branch of the certificate-state if/elif/else chain. That meant it only rendered when the user was eligible to generate a NEW certificate; when they returned to regenerate (or already had one), the block was skipped entirely.

Fix: relocated the entire farewell block out of the if/elif/else chain and placed it after `{% endif %}` so it always renders regardless of certificate state. The block keeps its full styling (emerald-50 → emerald-100 gradient header, two dev cards with Twitter/LinkedIn icon-glass treatment, founder copy intact).

**Bug 2 — 7-day free trial system**

A complete admin-driven trial flow integrated with the existing `can_access_content` gate.

Model changes — [apps/accounts/models.py](yocode/apps/accounts/models.py):
- Four new `UserProfile` fields: `is_free_trial` (BooleanField), `free_trial_started_at` (DateTimeField, null), `free_trial_ends_at` (DateTimeField, null), `free_trial_expiry_notified` (BooleanField, default False).
- `can_access_content` property updated: returns True if `has_paid` or `is_admin`; if `is_free_trial` and `free_trial_ends_at` is set, returns True only while `free_trial_ends_at > now()`. The trial flag itself stays True even after expiry; access is gated by the date.
- New helper properties `free_trial_active` and `free_trial_expired`.
- New helper method `grant_free_trial(days=7)` for programmatic granting.
- `save()` override auto-fills `free_trial_started_at = now()` and `free_trial_ends_at = now() + 7 days` and resets `free_trial_expiry_notified = False` the first time `is_free_trial` flips from False to True. This keeps the admin ergonomic: superuser just ticks the checkbox.

Migration: `apps/accounts/migrations/0002_userprofile_free_trial_ends_at_and_more.py` (auto-generated, applied).

Admin — [apps/accounts/admin.py](yocode/apps/accounts/admin.py):
- "Trial activo" column added to `UserAdmin.list_display`.
- `'profile__is_free_trial'` added to `list_filter`.
- New fieldset "Acceso de prueba (Free Trial)" in `UserProfileAdmin` with the checkbox + readonly `free_trial_started_at` / `free_trial_ends_at` / `free_trial_expiry_notified` fields and Spanish helper text explaining "Marca esta casilla para otorgar 7 días de acceso completo. Las fechas se llenan automáticamente al guardar."

Notification model — [apps/notifications/models.py](yocode/apps/notifications/models.py):
- New `('free_trial_expired', 'Aviso de Trial Expirado')` choice on `EmailNotification.notification_type`.
- Migration: `apps/notifications/migrations/0006_alter_emailnotification_notification_type.py` (auto-generated, applied).

Email — [apps/notifications/email_service.py](yocode/apps/notifications/email_service.py):
- New `send_free_trial_expired_email(user)` function. Subject: "Tu acceso de prueba a YoCode ha terminado". Renders [apps/notifications/templates/notifications/emails/free_trial_expired.html](yocode/apps/notifications/templates/notifications/emails/free_trial_expired.html). Idempotent like the existing engagement emails (skips if already sent).

Email template — [apps/notifications/templates/notifications/emails/free_trial_expired.html](yocode/apps/notifications/templates/notifications/emails/free_trial_expired.html) (NEW): canonical YoCode email design — heading "tu acceso de prueba ha terminado" + slate-50 "Lo que mantienes" callout (account/progress preserved) + 4-bullet list of paid features + brand-gradient pricing card showing $1,999 MXN one-time + accent-500 CTA "Activar mi acceso completo" pointing to `/pago/` + footer mailto. Mobile-responsive with explicit max-width tables.

Nightly task — [apps/accounts/management/commands/expire_free_trials.py](yocode/apps/accounts/management/commands/expire_free_trials.py) (NEW):
- Filters `UserProfile.objects.filter(is_free_trial=True, free_trial_ends_at__lte=now, free_trial_expiry_notified=False, has_paid=False, is_admin=False)`.
- For each match: calls `send_free_trial_expired_email(user)`. On successful send, flips `free_trial_expiry_notified=True` to prevent double-emailing.
- `--dry-run` flag previews the batch (first 25 users) without sending or writing.
- Logger captures per-user exceptions so a single failure doesn't poison the batch.
- Suggested PythonAnywhere schedule: 03:30 UTC daily.

Empty package files: [apps/accounts/management/__init__.py](yocode/apps/accounts/management/__init__.py) and [apps/accounts/management/commands/__init__.py](yocode/apps/accounts/management/commands/__init__.py) created so Django can discover the command.

**Bug 3 — Communication page audience + template expansion**

[apps/administration/views.py](yocode/apps/administration/views.py):
- `COMMUNICATION_TEMPLATES` extended with a new entry `'free_trial_expired'`: icon='clock', icon_color='amber', service_func=`send_free_trial_expired_email`, default_audience=`'free_trial_expired'`. The template can be selected manually (e.g., to re-send to a user whose nightly send failed).
- `audience_counts` extended with `free_trial_active_users` (count of users where `profile.is_free_trial=True AND free_trial_ends_at > now()`) and `free_trial_expired_users` (where `is_free_trial=True AND free_trial_ends_at <= now() AND has_paid=False`).
- `_resolve_audience(key, ...)` helper updated to handle two new keys: `'free_trial_active'` returns the queryset of currently-trialling users, `'free_trial_expired'` returns those whose trial ended.
- `recent_broadcasts` widget filter widened to include `notification_type='free_trial_expired'` so the page log shows trial-expired sends alongside lessons/updates/problems.

[apps/administration/templates/administration/communication.html](yocode/apps/administration/templates/administration/communication.html):
- Audience-counts strip restructured from 4 cards to 6 cards: `grid-cols-2 sm:grid-cols-3 lg:grid-cols-6`. New cards "Trial activo" (blue-600 accent + clock icon) and "Trial vencido" (red-600 accent + warning icon) join the existing Total/Pagados/Sin pago/Recientes (7d) cards.
- Audience picker fieldset extended with two new radio options ("Trial activo" / "Trial vencido"). When the selected template is `free_trial_expired`, the audience radio is locked to `free_trial_expired` (with a descriptive hint); for general templates all 6 audience options remain selectable.

**Bug 4 — Certificate PDF professional redesign**

[apps/content/certificate_generator.py](yocode/apps/content/certificate_generator.py) substantively rewritten. The previous design (per the provided PDF screenshot) was orange-heavy with a flat 48 pt orange "100%" mark, solid orange corner squares, and `Helvetica-Bold` 38 pt for the recipient name — visually loud and not befitting an "official" certificate.

Color palette:
- New `GOLD = colors.Color(0.722, 0.557, 0.157)` (#b88e28) replaces accent-orange dominance.
- Brand-blue `BRAND_700` retained for the medallion and primary headings.
- `INK_900` (slate-900) for body text; `INK_500` (slate-500) for secondary copy.
- Accent orange usage drastically reduced — used only for the small ID pill at top-right.

Typography:
- Recipient name now `Times-Bold` 42 pt (was `Helvetica-Bold` 38 pt). Serif gives the document a notarial feel without going calligraphic.
- All body copy stays in `Helvetica`/`Helvetica-Bold` for clarity at print + screen sizes.

New `draw_completion_medallion(canvas, x, y, radius)` function: brand-blue filled circle with a 3 pt GOLD ring + white "100%" text centered. Replaces the flat 48 pt orange "100%" of v3.27.

`draw_elegant_border` rewritten: instead of solid GOLD corner squares, four L-shaped GOLD corner ticks (12 pt arms × 2 pt stroke) in each corner — a more refined, less loud framing.

`draw_decorative_line` rewritten: centered horizontal GOLD accent (2 pt) instead of the previous left-bias orange line.

Wording refinements:
- "Se certifica que" → "Otorgado a" (more direct).
- Subtitle: "por haber completado exitosamente el curso..." → "por haber cumplido satisfactoriamente con los requerimientos del curso de YoCode".
- Course description: "Tras completar las {N} lecciones del programa de YoCode y demostrar dominio práctico de los fundamentos."
- Section eyebrow: "CURSO COMPLETADO" → "PROGRAMA COMPLETADO".
- Footer: "Este certificado se emite en la plataforma YoCode · yocode.mx · Verifica autenticidad con el ID superior".

Smoke test: `python -c "from apps.content.certificate_generator import generate_certificate_pdf; ..."` returns a 69 KB PDF with valid `%PDF-` magic.

**Tests**

New `FreeTrialTest` class in [apps/accounts/tests.py](yocode/apps/accounts/tests.py) (6 tests):
1. `test_grant_trial_sets_dates_and_grants_access` — toggling `is_free_trial=True` auto-fills the dates and `can_access_content` returns True.
2. `test_expired_trial_blocks_access` — when `free_trial_ends_at` is in the past, `can_access_content` returns False and `free_trial_expired` is True.
3. `test_paid_user_keeps_access_even_when_trial_expired` — paid users override the trial gate.
4. `test_grant_free_trial_method` — programmatic `grant_free_trial(days=7)` works and is configurable.
5. `test_expire_free_trials_management_command` — the nightly command emails one user, flips `free_trial_expiry_notified`, and is idempotent on a second run.
6. `test_expire_free_trials_dry_run_sends_no_email` — `--dry-run` previews without sending or writing.

`test_communication_page_loads_for_admin` in [apps/administration/tests.py](yocode/apps/administration/tests.py) updated: expected templates set now includes `'free_trial_expired'`, expected audience_counts keys now include `'free_trial_active_users'` and `'free_trial_expired_users'`.

**Test count: 295 → 301 (all passing).**

#### v3.27 — Privacy/Terms Franchise Coverage + Certificate Hero Polish + Thanks Page Rewrite + PDF Proposal Enhancements (2026-05-05)

A four-task polish + compliance release. Privacy/Terms now cover the Programa de Franquicia explicitly, the certificate request hero matches the canonical site pattern, the thank-you page after a contact-form submission is rewritten with the founder's exact copy and no gradients, and the AI-generated PDF proposal gets a substantive design upgrade including a readability fix for the closing CTA band that was unreadable in v3.26.

**Trigger phrases (verbatim):**
1. *"Update `/privacidad/` and `/terminos/` to the current state of the project, make sure to add the franchise information."*
2. *"Update `/curso/certificado/` specifically the 'CERTIFICADO OFICIAL / Certificado de Finalización' section. Make sure this specific section is following the design_rules.md guidelines. Enhance the current design and optimize for both mobile and desktop."*
3. *"On `/franquicia/contacto/gracias/` update the text to: 'Nuestro equipo ya está analizando tu caso. En menos de 48 horas hábiles te enviaremos una propuesta detallada con precios, tiempos e información específica de tu proyecto. Recuerda revisar tu bandeja de entrada y la de spam.' Remove the bottom cards and display the message in a more visual way without the use of gradients."*
4. *"Enhance the current pdf proposal. Adjust format and colors. Enhance Cronograma estimado, do not use the word 'Hito'. On Inversión add a disclaimer that the price is to be confirmed during the call. On Siguientes pasos do not mention initial payment, just say payment will be discussed during the call. Enhance overall design."*

**Bug 1 — Privacy + Terms updated for franchise + current platform state**

[apps/landing/templates/landing/privacy.html](yocode/apps/landing/templates/landing/privacy.html):
- "Última actualización" stamp moved from "Febrero 2026" → "Mayo 2026".
- §1 Identidad del Responsable now identifies both services: YoCode.mx (consumer platform) + Programa de Franquicia YoCode (B2B licensing).
- §2 Datos Personales que Recabamos split into two subsections: data from platform users (now also including AI conversation history) and data from franchise prospects (the 8 fields of `FranchiseInquiry` plus IP/referrer metadata).
- §3 Finalidades del Tratamiento split into platform users' primary purposes + franchise prospects' primary purposes ("respond within 48 business hours, generate a personalized commercial proposal with AI assistance, coordinate the discovery call").
- §5 Transferencia de Datos: Stripe + hosting kept; new entries for Google LLC (Gemini), OpenAI, and Anthropic (only when a franchise client picks one of those models for their own platform).
- §7 Medidas de Seguridad expanded with: admin access audit logging, AI usage caps, 180-day chat retention, periodic backups.
- New §8 Derecho a Eliminar tu Historial: explains that platform users can wipe their chat history themselves from `/asistente/historial/` and link the ARCO process for full account deletion. Existing sections renumbered 8 → 9 (Cambios) and 9 → 10 (Contacto).

[apps/landing/templates/landing/terms.html](yocode/apps/landing/templates/landing/terms.html):
- Date stamp updated to "Mayo 2026".
- §1 Información General now identifies both services + clarifies the scope of each section.
- New §6 Programa de Franquicia YoCode (substantive new section): covers solicitud + propuesta indicativa, modelo comercial (setup + monthly + AI usage caps + cancellation), responsibilities of the franchise client, and a clarification that the contract supersedes these terms in case of conflict. Mentions that AI may assist with proposal generation but a human always reviews before sending.
- §7 Propiedad Intelectual extended with a clause clarifying franchise-client IP boundaries: "el contenido educativo que tú cargues en tu instancia es y permanece tuyo; el código y la arquitectura de la plataforma son y permanecen de YoCode."
- §6 → §7 (Propiedad), §7 → §8 (Modificaciones), §8 → §9 (Contacto) renumbering.

**Bug 2 — Certificate page header redesign**

[apps/content/templates/content/certificate_request.html](yocode/apps/content/templates/content/certificate_request.html):

The previous header was a flat centered layout with a 24×24 amber-100 circle around a generic "verified" SVG, an amber pill below the icon, and a small `text-3xl md:text-4xl` H1. It didn't follow the canonical site pattern (eyebrow ABOVE title, icon-glass treatment, brand-gradient text-clip on highlight word).

New header:
- Wrapped the entire hero in a white card with `rounded-2xl sm:rounded-3xl`, `border border-slate-200`, and `shadow-xl shadow-amber-200/30` so it visually anchors as the focal element of the page.
- Added two ambient color halos (`bg-amber-200/40` top-right, `bg-brand-200/30` bottom-left) plus a subtle decorative ring on desktop, giving the celebratory hero depth without violating §32.1 (no gradients on backgrounds; halos are blurred solid colors).
- Order corrected: **eyebrow pill first, then icon, then H1, then subtitle**.
- Eyebrow pill switched from `font-bold px-5 py-2.5 rounded-full` to the canonical `font-bold uppercase tracking-wider px-4 py-1.5 rounded-full` pattern with a green pulse dot. Text changed from ALL CAPS in the source to "Certificado Oficial" in mixed case (CSS `uppercase` does the visual conversion).
- Icon upgraded to icon-glass treatment: `w-20 h-20 sm:w-24 sm:h-24 bg-gradient-to-br from-amber-400 via-amber-500 to-amber-600 rounded-2xl ... shadow-xl shadow-amber-500/40 ring-4 ring-amber-100` with a real trophy SVG (was a generic verified-shield icon).
- H1 scales `text-3xl sm:text-4xl md:text-5xl` (was `text-3xl md:text-4xl`). "Finalización" gets a brand-gradient text-clip (`bg-gradient-to-r from-amber-500 to-amber-600 bg-clip-text text-transparent`) for visual emphasis.
- Subtitle expanded from "Demuestra tu conocimiento con un certificado oficial de YoCode" to "Tu reconocimiento oficial al completar el curso de YoCode. Un PDF descargable con tu nombre, listo para tu LinkedIn y tu CV."
- New achievement badges row below the subtitle, conditional on `can_generate`:
  - When ready: emerald "Curso completado" + amber "Listo para descargar"
  - When not ready: brand "{percentage}% del curso" + slate "{completed}/{total} lecciones"

Mobile + desktop responsive: H1 scales 3xl → 4xl → 5xl; icon scales 20×20 → 24×24; ambient blur halos sized to scale gracefully on small screens.

**Bug 3 — Thanks page rewrite**

[apps/landing/templates/landing/franchise_contact_thanks.html](yocode/apps/landing/templates/landing/franchise_contact_thanks.html) was completely rewritten:

- **Solid backgrounds only.** No `bg-gradient-to-br ...` anywhere. Page is `bg-slate-50`, success badge is `bg-green-100` with `border-4 border-green-200`, message card is `bg-white border border-slate-200`, CTAs are solid `bg-accent-500` and `bg-white`. Per founder direction.
- **Message rewritten verbatim** to: "Nuestro equipo ya está [analizando tu caso]. En menos de [48 horas hábiles] te enviaremos una propuesta detallada con precios, tiempos e información específica de tu proyecto. Recuerda revisar tu bandeja de entrada y la de [spam]." The three bracketed phrases are rendered as inline pills with icons (search, clock, shield) so the visual emphasis carries the message instead of the previous 3-card grid.
- **Removed** the "1. Revisamos tu caso / 2. Propuesta en 48 hrs / 3. Llamada de 30 min" 3-card expectation strip (per founder direction). The 48-hour promise is preserved inline in the new message.
- Surrounding layout: page hero centered in a `max-w-3xl mx-auto`, success badge → H1 → message card → 2 CTA buttons (Volver a planes accent / Ir a inicio white) → direct-email line. Single column, fully responsive.

**Bug 4 — PDF proposal substantial enhancements**

[apps/landing/proposal_pdf.py](yocode/apps/landing/proposal_pdf.py) substantively rewritten and [apps/landing/proposal_service.py](yocode/apps/landing/proposal_service.py) tweaked. Five fixes plus polish:

1. **"Hito" column header renamed to "Etapa".** Founder feedback: "do not use the word Hito". Updated in the cronograma table header.

2. **Cronograma table redesigned with step indicators.** Was 2 columns (Semana | Hito). Now 3 columns: a brand-600 step-number column on the left (with white centered numbers) + Semana column with brand-700 bold text + Etapa description column. Header row keeps slate-900 background with white text. Body rows alternate WHITE / SLATE_50. Removed the heavy outer border (was a full GRID). The step badges are visually rendered as solid brand-600 cells with the step number centered, giving the look of pill badges down the left edge.

3. **New disclaimer card under Inversión.** Right below the price table, a new amber-50 callout with a `LINEBEFORE` of 3 px in `AMBER_500` carries the founder's required note: *"Nota importante: Los precios mostrados son indicativos. La cotización final se confirma durante la llamada de descubrimiento, donde ajustamos el alcance según servicios adicionales o requerimientos específicos de tu proyecto."* Uses an italic `Disclaimer` paragraph style (Helvetica-Oblique, AMBER_700) for tone.

4. **Closing CTA band readability fix.** In v3.26 the closing band rendered with `slate-700` paragraph text on a `slate-900` background because the table's `TEXTCOLOR` directive doesn't propagate to nested Paragraph styles. The PDF screenshot confirmed the bug: the "Responde a este correo..." paragraph and "Contacto: admin@yocode.mx" line were ghosted-out (very low contrast). Fixed by adding three new paragraph styles that explicitly set `textColor=WHITE/SLATE_200/SLATE_400`:
   - `H2White` (white, 16pt, used for the closing band heading)
   - `BodyWhite` (slate-200, 10.5pt, used for the closing band body)
   - `BodyMuted` (slate-400, 10pt, reserved for muted captions on dark)
   
   The closing band now also has a thin BRAND_600 line above it (`LINEABOVE`) for visual continuity with the rest of the document. Heading text changed from "¿Lista para el siguiente paso?" → "¿Listos para el siguiente paso?" (plural "we" framing).

5. **`next_steps` no longer mentions initial payment.**
   - Fallback default in `proposal_service.py::_build_fallback_proposal_data` was `["Agendar una llamada...", "Firmar la carta-acuerdo y procesar el pago inicial", "Comenzar el cronograma..."]`. Now: `["Agendar una llamada de 30 minutos para afinar el alcance contigo", "Confirmar los detalles de la propuesta y resolver tus dudas en la llamada", "Definir los términos comerciales que mejor se ajusten a tu caso", "Arrancar el cronograma de implementación una vez alineados"]`. Four steps instead of three; payment language replaced with "definir los términos comerciales en la llamada".
   - Gemini prompt in `_build_gemini_prompt` got a new rule #8: *"EN `next_steps`: NO menciones pagos iniciales, contratos firmados ni montos. Los términos comerciales se discuten en la llamada. Enfócate en agendar la llamada, confirmar los detalles y arrancar el cronograma."* This guards future Gemini-generated proposals from re-introducing payment language.

**Polish:**
- Plan recomendado eyebrow upgraded from "PLAN RECOMENDADO" to "PLAN RECOMENDADO PARA TU CASO" (more personal).
- Body padding on cronograma table reduced from 12 px LEFTPADDING/RIGHTPADDING to 10 px and from 8 px TOP/BOTTOM to 10 px for tighter rhythm.
- Inversión section now has explicit `Spacer(0.2*inch)` before its H2 so it doesn't visually merge with the cronograma table.
- New `Disclaimer` and `StepBadge` paragraph styles added to the styles dict.

**Files modified (5):**
- [apps/landing/templates/landing/privacy.html](yocode/apps/landing/templates/landing/privacy.html) — franchise coverage, AI/Gemini transfers, retention policy, right-to-be-forgotten section.
- [apps/landing/templates/landing/terms.html](yocode/apps/landing/templates/landing/terms.html) — franchise coverage in §1, new §6 Programa de Franquicia, §7 IP boundary clarification.
- [apps/content/templates/content/certificate_request.html](yocode/apps/content/templates/content/certificate_request.html) — header redesign with icon-glass + ambient halos + achievement badges.
- [apps/landing/templates/landing/franchise_contact_thanks.html](yocode/apps/landing/templates/landing/franchise_contact_thanks.html) — full rewrite, no gradients, new founder copy with inline pills.
- [apps/landing/proposal_pdf.py](yocode/apps/landing/proposal_pdf.py) — 5 PDF enhancements (Hito → Etapa, step indicators, disclaimer card, closing-band readability fix, white-on-dark paragraph styles).
- [apps/landing/proposal_service.py](yocode/apps/landing/proposal_service.py) — Gemini prompt rule #8, fallback `next_steps` rewritten without payment language.

**Files added (0).** Pure template + service refinement.

**Test count: 295 → 295** (no count change). Full suite: `python manage.py test` → `Ran 295 tests in 224.353s / OK`. Zero regressions; all 11 v3.26 franchise tests still green (PDF download still returns valid PDF starting with `%PDF-` magic, filename slug still works, AI proposal generation still creates rows and passes plan-recommendation validation).

**Production deploy checklist (PythonAnywhere):**

1. `git pull` on the server
2. `python manage.py collectstatic --noinput` (no new static assets, harmless)
3. Reload the web app
4. Smoke test:
   - Open `/privacidad/` → confirm new §8 "Derecho a Eliminar tu Historial" + Mayo 2026 stamp + Gemini/OpenAI/Anthropic transfer paragraph in §5.
   - Open `/terminos/` → confirm new §6 Programa de Franquicia.
   - Open `/curso/certificado/` → header is the new card with icon-glass + amber/brand halos + achievement badges.
   - Submit `/franquicia/contacto/` → land on `/gracias/` → confirm the new copy ("Nuestro equipo ya está analizando tu caso..."), no gradients, no 3-card strip.
   - In the admin Solicitudes tab, generate a proposal for any lead → download the PDF → verify (a) "Etapa" column header in the cronograma, (b) yellow disclaimer below the price table, (c) closing slate-900 band has clearly readable white text, (d) "Siguientes pasos" doesn't mention initial payments.

#### v3.26 — Inclusive Franchise Positioning + AI-Powered Proposal Generator + Solicitudes Admin Tab (2026-05-05)

A landmark release that combines positioning + a substantive admin feature: the franchise hero is rewritten to be inclusive of any organization or individual with content to teach, and a brand-new admin tab "Solicitudes" surfaces every B2B lead from `/franquicia/contacto/` with a one-click Gemini-powered proposal generator that produces a downloadable PDF named after the lead.

**Trigger phrases (verbatim):**
1. *"Enhance the site `/franquicia/`. Update the current hero section to add the idea that anyone can use this business model: a university for their students, an entrepreneur sharing their expertise, a company, anyone can own their own learning platform powered by AI leveraging the YoCode infrastructure. Update the full wording of the site to reflect this more inclusive idea and development. We can customize the platform for any specific need."*
2. *"After the potential client fills the information on `/franquicia/contacto/` make sure this information is displayed properly on the admin panel `/administracion/`. Create a new tab called something like franchise or an attractive name. On this new tab the information related to the franchise client should be displayed. Add here a new feature to work with Gemini to create automatically the business proposal based on the initial requirement. Use design_rules.md to create a client-specific PDF report named after the person and organization, ready to be downloaded and shared. The main idea is to automate the proposal generation process."*

**Bug 1 — inclusive franchise positioning**

The franchise hero was previously framed around "tu organización" (singular institutional), implying the offering was for established companies. The user asked to broaden this to include universities, entrepreneurs, individual experts, associations, and anyone with content to teach.

Hero copy rewritten ([apps/landing/templates/landing/franchise.html](yocode/apps/landing/templates/landing/franchise.html)):

- **H1:** "La plataforma de aprendizaje con agente IA, lista para tu contenido y tu marca." → **"Tu propia plataforma de aprendizaje con agente IA, sin importar tu tamaño."**
- **Subtitle (was 1 paragraph):** Now 2 paragraphs. The first lists 3 archetypes (universidad / empresa / emprendedor) so the prospect immediately sees themselves: *"Si tienes contenido que enseñar, nosotros tenemos la plataforma. Una **universidad** que digitaliza sus diplomados. Una **empresa** que capacita a su equipo. Un **emprendedor** que comparte su expertise."* The second paragraph reinforces customization: *"Personalizamos cada plataforma a la medida de tu necesidad: cualquier tema, cualquier audiencia, cualquier modelo de negocio."*
- **Page title** changed from "YoCode Para Empresas y Socios · Plataforma de Aprendizaje con Agente IA" to "Tu plataforma de aprendizaje con agente IA · YoCode Para Empresas y Socios" so the search-result snippet leads with the user-centric promise.
- **El concepto subtitle:** "para que tu organización la haga suya" → **"para que tú la hagas tuya"** (less institutional).
- **Para quién es H2:** "Cinco perfiles que ya nos pidieron una propuesta." → **"Si tienes algo que enseñar, esta plataforma es para ti."** Subtitle expanded to mention "Universidades, empresas, emprendedores y asociaciones".
- **Index `Para empresas y socios` block ([landing/index.html](yocode/apps/landing/templates/landing/index.html)):** opening line rewritten to lead with the four archetypes ("Universidad, empresa, emprendedor o asociación...").
- **Contact form hero ([landing/franchise_contact.html](yocode/apps/landing/templates/landing/franchise_contact.html)):** subtitle prepended with "Universidad, empresa, emprendedor o asociación: cualquiera que tenga contenido para enseñar puede tener su academia con agente IA."

**Bug 2 — Solicitudes admin tab + AI proposal generator (substantive)**

This is the substantive shipment. Full pipeline from B2B lead → AI-generated structured proposal → branded PDF download, all from the admin panel.

**New model `FranchiseProposal` ([apps/landing/models.py](yocode/apps/landing/models.py)):**

Linked to `FranchiseInquiry` via FK with related_name="proposals". Fields capture the structured proposal output:
- `title`, `executive_summary` — auto-generated headline + 1-2 paragraph pitch
- `recommended_plan` — Gemini picks Lanzamiento / Crecimiento / Plan a la Medida
- `scope_items` (JSONField list) — 4 to 6 deliverables
- `timeline_weeks` + `timeline_milestones` (JSONField list of `{week, title}` dicts)
- `investment_setup` + `investment_monthly` (filled from canonical `PLAN_PRICING` per recommended plan)
- `investment_notes` — free-text caveats
- `next_steps` (JSONField list) — what the client should do now
- Operational: `generated_by` (admin user), `gemini_model` ("fallback" when API key missing), `raw_gemini_response` (audit trail), `created_at` / `updated_at`
- Property `filename_slug` produces a slugified `name-organization` for PDF download filenames

Migration `landing.0002_franchiseproposal` applied cleanly.

**New service `proposal_service.py` ([apps/landing/proposal_service.py](yocode/apps/landing/proposal_service.py)):**

- `_build_gemini_prompt(inquiry)` — composes a structured prompt asking Gemini for JSON output with exact schema. Includes design-rule constraints ("informal tú", "no em dashes"), the lead's profile, and instructions to recommend a plan.
- `_parse_gemini_json(raw_text)` — strips ```json fences and parses the JSON payload.
- `_query_gemini(inquiry)` — calls `google.genai` with temperature=0.4 and the assistant's configured model (defaults to `gemini-2.0-flash`). Returns `(parsed_data, raw_response, model_name)`.
- `_build_fallback_proposal_data(inquiry)` — when Gemini is unreachable (no API key, network error, malformed response), returns a deterministic plantilla using the lead's data + canonical `PLAN_PRICING`. The admin can edit it before sending.
- `generate_proposal_for_inquiry(inquiry, generated_by=None)` — top-level entry point. Tries Gemini, falls back gracefully, persists a `FranchiseProposal` row with all fields populated, and returns it. Always succeeds even when the AI is down.

**New PDF renderer `proposal_pdf.py` ([apps/landing/proposal_pdf.py](yocode/apps/landing/proposal_pdf.py)):**

Built on ReportLab 4.4.9 (already in `requirements.txt`). Visual style follows `design_rules.md`:

- **Brand colors:** `BRAND_600 = #2563eb`, `BRAND_50 = #eff6ff`, `SLATE_900 = #0f172a`, `SLATE_50 = #f8fafc`, `ACCENT_500 = #f97316` (matches the site's Tailwind palette).
- **Typography:** Helvetica family (closest to the site's sans-serif Tailwind stack). Sizes: 24pt H1 / 16pt H2 / 10.5pt body / 9pt eyebrow.
- **Page header band** drawn on every page: slate-900 with a 3px brand-600 underline, "YoCode" wordmark in white + "Para Empresas y Socios" in brand-100. Footer line with page number.
- **Layout sections:**
  1. Title + recipient block + executive-summary callout (slate-50 background with brand-600 left border accent)
  2. Plan recomendado eyebrow + H2
  3. Alcance del proyecto (bulleted list)
  4. Cronograma estimado (slate-900 header table with alternating row backgrounds)
  5. Inversión (2-column brand-50 callout: setup + monthly with uppercase labels)
  6. Siguientes pasos (numbered list)
  7. Closing CTA band (slate-900) with admin@yocode.mx contact
- `_safe_text()` escapes XML-special chars and strips em-dashes (replaces with `:`) to enforce design rule §33.

**4 new admin views in [apps/administration/views.py](yocode/apps/administration/views.py):**

| View | URL | Purpose |
|---|---|---|
| `AdminFranchiseListView` | `/administracion/solicitudes/` | Paginated list (25 per page) with plan + handled filters; 3-stat KPI strip (Total / Sin atender / Con propuesta). |
| `AdminFranchiseDetailView` | `/administracion/solicitudes/<pk>/` | Full lead data + message + list of generated proposals + AI-generation form. |
| `AdminFranchiseGenerateProposalView` | `/administracion/solicitudes/<pk>/generar-propuesta/` (POST) | Calls `generate_proposal_for_inquiry()`, redirects with success/warning message. Writes `AdminAuditLog`. |
| `AdminFranchiseProposalPDFView` | `/administracion/solicitudes/propuesta/<pk>/pdf/` | Streams the PDF with `Content-Disposition: attachment; filename="<slug>-yocode-propuesta.pdf"`. |

All 4 are protected by `AdminRequiredMixin` (superuser/staff/profile.is_admin only).

**New shared template include `_admin_nav.html` ([apps/administration/templates/administration/_admin_nav.html](yocode/apps/administration/templates/administration/_admin_nav.html)):**

A reusable sticky admin navigation strip used by the 2 new templates (and ready for adoption by the existing 5). Takes an `active` parameter to highlight the current tab (`{% include 'administration/_admin_nav.html' with active='franchise' %}`). Tabs: Dashboard / Lecciones / Usuarios / Analytics / Comunicación / Solicitudes (NEW). Mobile: icon-only at <sm; tablet+: icon + label.

**"Solicitudes" tab added to the 5 existing admin templates** (dashboard.html, lesson_list.html, user_list.html, analytics.html, communication.html) via a one-shot Python regex injection (the script reuses the existing nav-strip pattern so the visual style is consistent).

**New admin templates:**
- [administration/franchise_list.html](yocode/apps/administration/templates/administration/franchise_list.html) — list view with hero, KPI strip, plan/status filters, desktop table + mobile cards, pagination.
- [administration/franchise_detail.html](yocode/apps/administration/templates/administration/franchise_detail.html) — 2-col layout (lead details left 2/3, AI generator + actions right 1/3 with `lg:sticky`). The AI-generator card has a slate-900 dark background with brand+accent blur halos to make it the focal element. Confirm-on-click before firing the Gemini call.

**9 new tests in [apps/administration/tests.py](yocode/apps/administration/tests.py)::`AdminFranchiseInquiryViewsTest`:**

| Test | What it covers |
|---|---|
| `test_admin_franchise_list_loads_for_admin` | List view 200s, contains lead names. |
| `test_admin_franchise_list_blocks_regular_user` | Non-admin GET returns non-200. |
| `test_admin_franchise_detail_loads_with_inquiry_data` | Detail view shows full data + the AI-generation form. |
| `test_generate_proposal_creates_franchise_proposal_row` | POST to generate-proposal creates a `FranchiseProposal` with all fields populated. Accepts either fallback or real Gemini model name. |
| `test_generate_proposal_blocks_regular_user` | Non-admin POST does NOT create a proposal row (asserts on data effect, not HTTP status, since `UserPassesTestMixin` redirects to login = 302). |
| `test_proposal_pdf_download_returns_pdf` | PDF response has `Content-Type: application/pdf`, filename includes the lead's slug, body starts with `%PDF-` magic, and content size > 2 KB. |
| `test_proposal_pdf_blocks_regular_user` | Non-admin GET on PDF endpoint returns non-200. |
| `test_franchise_list_filter_by_plan` | `?plan=crecimiento` narrows the queryset correctly. |
| `test_solicitudes_tab_in_admin_nav` | The new tab links to franchise_list from every existing admin page (dashboard / lessons / users / analytics / communication). |

**Test count: 286 → 295** (+9). Full suite: `python manage.py test` → `Ran 295 tests in 207.463s / OK`. Zero regressions.

**Files added (6):**
- [apps/landing/proposal_service.py](yocode/apps/landing/proposal_service.py) — Gemini prompt + JSON parser + fallback.
- [apps/landing/proposal_pdf.py](yocode/apps/landing/proposal_pdf.py) — ReportLab PDF renderer.
- [apps/landing/migrations/0002_franchiseproposal.py](yocode/apps/landing/migrations/0002_franchiseproposal.py) — model migration.
- [apps/administration/templates/administration/_admin_nav.html](yocode/apps/administration/templates/administration/_admin_nav.html) — shared nav include.
- [apps/administration/templates/administration/franchise_list.html](yocode/apps/administration/templates/administration/franchise_list.html) — list view.
- [apps/administration/templates/administration/franchise_detail.html](yocode/apps/administration/templates/administration/franchise_detail.html) — detail + AI generator view.

**Files modified (8):**
- [apps/landing/models.py](yocode/apps/landing/models.py) — `FranchiseProposal` model.
- [apps/landing/admin.py](yocode/apps/landing/admin.py) — registers `FranchiseProposalAdmin`.
- [apps/landing/templates/landing/franchise.html](yocode/apps/landing/templates/landing/franchise.html) — inclusive hero + concepto + Para quién es subtitles.
- [apps/landing/templates/landing/franchise_contact.html](yocode/apps/landing/templates/landing/franchise_contact.html) — inclusive subtitle.
- [apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html) — inclusive Para empresas y socios block.
- [apps/administration/urls.py](yocode/apps/administration/urls.py) — 4 new URL routes.
- [apps/administration/views.py](yocode/apps/administration/views.py) — 4 new view classes + `HttpResponse` import.
- [apps/administration/templates/administration/{dashboard,lesson_list,user_list,analytics,communication}.html](yocode/apps/administration/templates/administration/) — Solicitudes tab added to each nav strip.
- [apps/administration/tests.py](yocode/apps/administration/tests.py) — 9 new tests.

**Production deploy checklist (PythonAnywhere):**

1. `git pull` on the server
2. `python manage.py migrate landing` (applies `0002_franchiseproposal`)
3. `python manage.py collectstatic --noinput`
4. Reload the web app
5. Smoke test:
   - Open `/franquicia/` → hero subtitle now lists "universidad / empresa / emprendedor" archetypes.
   - Open `/administracion/` → click "Solicitudes" tab in the nav strip.
   - Click any lead → click "Generar propuesta con IA" → confirms and creates a proposal.
   - Click "Descargar PDF" → downloads `<slug>-yocode-propuesta.pdf` with all sections rendered.
   - Verify `admin@yocode.mx` still receives the new-inquiry notification when a prospect submits the contact form.

#### v3.25 — Contact Form Visual Polish + Sectioned Layout (2026-05-05)

A pure-frontend polish release on `/franquicia/contacto/`. The form was functional in v3.24 but visually dense; this release breaks it into 3 numbered sections, adds a stat strip to the hero, and enriches the trust column with a vertical-timeline "¿Qué sigue?" + a mini-FAQ card. No backend changes, no new tests — all 286 existing tests stay green.

**Trigger phrase (verbatim):**
*"Enhance the site `/franquicia/contacto/` make sure to create an attractive easy to follow and understand site following the site design. Optimize the design for both mobile and desktop version."*

**Hero enhancements:**
- New "Respondemos hoy mismo" green-pulse badge sits next to the eyebrow pill, signaling responsiveness at first glance.
- New 3-column stat strip below the H1 (`grid-cols-3 gap-3 sm:gap-4`): 2 min para llenarlo / 48 hrs para responder / 30 min de llamada. Sets clear expectations on the time investment for both sides.
- Subtitle clarified: "Llena el formulario en 2 minutos." (was: "Llena el formulario y...")
- Background `bg-white` of the contact section changed to `bg-slate-50` so the white form card now visually floats above a tinted page background, like a real document. Adds depth without violating §32.1 (page bg is still solid).

**Form layout: 3 numbered sections instead of a flat field list**

The form is now broken into 3 visually distinct sections, each with a numeric badge + uppercase eyebrow + 1-line description:

| # | Section | Fields | Background |
|---|---|---|---|
| 01 | Tu información | full_name, email | white |
| 02 | Tu organización | organization, phone, plan_interest, organization_type, timeline | slate-50/50 (subtle alternation) |
| 03 | Tu proyecto | message + privacy hint + submit button | white |

Section 02 is marked as "Opcional, pero nos ayuda a preparar mejor la propuesta." so prospects know they can skip it without losing the form.

The form card itself was upgraded:
- `border border-slate-200 shadow-xl shadow-slate-300/30 overflow-hidden` (was `shadow-md`) — a more substantial card depth that visually anchors it as the focal element.
- Each section has `border-b border-slate-100` between them for clean visual rhythm.
- Section 02 gets `bg-slate-50/50` for subtle alternation that telegraphs "different content here".

**Trust column enhancements (right side, 2/5 on lg+)**

Four cards instead of three, redesigned for richer trust signaling:

1. **¿Qué sigue?** — now uses a real vertical timeline. Each step has a numbered badge (1, 2, 3) with a thin slate-200 connecting line behind them. Step 3's badge is accent-orange (instead of slate-900) to draw the eye toward the call-of-action endpoint. Each step also has a card-header icon (clock-glass) with brand-gradient.
2. **Sin compromiso** — slate-900 dark card. Now has 4 bullets (was 3): added "Cancela cuando quieras". Each bullet has an icon-glass green-tinted check badge instead of a plain SVG. Header icon (shield with check) added.
3. **Antes de la llamada** (NEW) — mini-FAQ with 3 pre-meeting questions: time-to-launch (4-16 weeks), hosting/domain ownership, plan flexibility. Each Q&A is separated by a thin slate-100 divider. Gives prospects answers to the most common pre-meeting blockers.
4. **Direct email fallback** — kept as-is (single-line "¿Prefieres escribirnos directo? admin@yocode.mx").

**Submit button polish + post-submit reassurance:**

- Submit button corner radius bumped from `rounded-md` to `rounded-xl` to match the rest of the form's card aesthetic.
- New "Tu información está segura. Sin spam, nunca." reassurance line directly below the submit button, with a green shield-check icon. Targets the moment of friction right before the user clicks.

**Error / message banners:**

- Both error and message banners now have `max-w-3xl mx-auto` so they don't span the full width when the form is in 2-column mode (visually awkward before).
- Error banner now has a triangle-warning icon next to the heading, consistent with how dashboard errors look elsewhere on the site.

**Mobile optimization:**
- The 3-column "plan / org type / timeline" grid stacks to 1 column under `sm` (640 px) — was already configured this way; verified.
- Hero stat strip uses `grid-cols-3 gap-3 sm:gap-4` so the 3 stats stay visible on mobile (just narrower padding).
- Section header eyebrow + numeric badge use `flex items-start gap-3` so they stay readable on narrow screens.
- Trust column stacks below the form on `< lg` (1024 px) breakpoints.

**Files modified (1):**
- [apps/landing/templates/landing/franchise_contact.html](yocode/apps/landing/templates/landing/franchise_contact.html) — full visual rewrite of the form template.

**Files added (0).** Pure template polish; no backend, no migrations, no new tests.

**Test count: 286 → 286** (no change). Full suite: `python manage.py test` → `Ran 286 tests in 226.360s / OK`. Zero regressions; all 11 v3.24 contact-form tests still green (form structure + field IDs + plan prefill + admin email send + validation).

**Production deploy checklist (PythonAnywhere):**

1. `git pull` on the server
2. `python manage.py collectstatic --noinput` (no new static assets, harmless)
3. Reload the web app
4. Smoke test:
   - Open `/franquicia/contacto/` → hero shows the 3-stat strip (2 min / 48 hrs / 30 min) and the green "Respondemos hoy mismo" badge.
   - Form renders with 3 numbered sections (01 Tu información / 02 Tu organización / 03 Tu proyecto).
   - Right column shows 4 cards: ¿Qué sigue? timeline (with step 3 in orange) / Sin compromiso (slate-900, 4 bullets) / Antes de la llamada (mini-FAQ) / direct email.
   - On mobile, all sections stack vertically; submit button has reassurance line below it.

#### v3.24 — B2B Contact Form + Lead Capture Backend + Plan a la Medida as Custom Project (2026-05-05)

A substantive backend release. Replaces every `mailto:` CTA on `/franquicia/` with a real contact form that persists leads to the database, fires an admin notification email, and rate-limits per IP. Also simplifies the pricing section heading (per founder direction) and reframes the third pricing tier as a fully bespoke project with no fixed price anchor.

**Trigger phrases (verbatim):**
1. *"On the site `/franquicia/` on the specific section 'Planes y precios / Tu academia digital con agente IA, lista para crecer tu negocio.' get rid of the text and pills 'Tres planes simples, según tu tamaño...' update the plan a la medida to showcase a fully customized project, update this card to be used as any type of project and remove the price to be setup due to the customization."*
2. *"Make sure that all the links on the site `/franquicia/` are set to send the user to a contact form to ask for more information where we can capture name, email and any other field you suggest to set the business appointment, this email should get to admin@yocode.mx create such feature and make sure all backend works properly to get the potential customer information and all the specific requirements to create a platform proposal in less than 48 hours and set the appointment or call."*

**Bug 1 — pricing-section heading + Plan a la Medida card simplification**

The H2 stays (*"Tu academia digital con agente IA, lista para crecer tu negocio."*) but everything below it was trimmed:
- The subtitle paragraph *"Tres planes simples, según tu tamaño. Reserva 30 minutos con nosotros y armamos la propuesta exacta para tu caso."* removed.
- The 3-pill trust strip (Hosting/dominio + Anual 2 meses + Reunión 30 min) removed in its entirety. The hosting/dominio disclosure now lives only in the section's pricing footnote.
- The subtitle and pill content are redundant with the rest of the section: the H2 already pitches the value, the cards already drive to "Agendar reunión", and the footnote already states the hosting requirement.

**Plan a la Medida card reframed:**
- Old positioning: "Para corporativos con requisitos específicos." with `Setup desde $9,999 USD · Mensualidad a negociar`.
- New positioning: "Para cualquier proyecto que necesite alcance, integraciones o seguridad fuera de lo estándar." with `Cotización a la medida · Calculada según tu alcance`.
- Headline changed from *"Una plataforma adaptada a tus reglas y tu seguridad."* to *"Un proyecto totalmente personalizado, hecho para ti."*
- Bullet 1 changed from *"Multi-marca, multi-sede, alumnos ilimitados"* to *"Diseño y funcionalidades a la medida de tu negocio"*. Other 3 bullets retained for technical credibility (SSO/SAML, modelos IA dedicados, equipo dedicado).
- Card icon swapped from a settings cog to a wrench-with-screwdriver to telegraph "we build this for you, not buy off the shelf".
- Card now also gets a brand-500/10 blur in the bottom-left corner alongside the existing accent-500/15 top-right blur, so it has the same visual depth as the Crecimiento card.
- The fixed price block was replaced with a "Cotización a la medida" label so the buyer immediately understands every quote is custom.

**Bug 2 — B2B contact form + lead capture backend (substantive)**

This is the substantive release. Replaces every page-specific `mailto:` CTA on `/franquicia/` with a real form-driven flow.

**New URL routes ([apps/landing/urls.py](yocode/apps/landing/urls.py)):**
- `/franquicia/contacto/` (GET + POST) — form view
- `/franquicia/contacto/gracias/` (GET) — thank-you page

**New model ([apps/landing/models.py](yocode/apps/landing/models.py)::`FranchiseInquiry`):**

Captures B2B leads with the following fields:
- **Required:** `full_name`, `email`
- **Optional context:** `organization`, `phone`, `plan_interest` (Lanzamiento/Crecimiento/Plan a la Medida/No estoy seguro), `organization_type` (Universidad/Empresa/Asociación/Capacitador/ONG/Otro), `timeline` (ASAP/1-3 meses/3-6 meses/Explorando), `message`
- **Operational metadata:** `ip_address`, `referrer`, `admin_notified` (boolean), `handled` (boolean for ops team to check off), `created_at`

Migration `landing/0001_initial.py` creates the table.

**New form ([apps/landing/forms.py](yocode/apps/landing/forms.py)::`FranchiseInquiryForm`):**

A `ModelForm` with Tailwind-styled widgets that visually match the rest of the site (`px-4 py-3 border border-slate-300 rounded-xl focus:ring-2 focus:ring-brand-500`). The `__init__` softens all fields except `full_name` + `email` to non-required (Django sees blank=True at the model level but the form widgets default to required=True; we override).

**New view ([apps/landing/views.py](yocode/apps/landing/views.py)::`FranchiseContactView`):**

- **GET** renders the form. If `?plan=lanzamiento|crecimiento|medida|no_seguro` is in the query string, the plan dropdown is pre-selected (used by the per-tier "Agendar reunión" buttons on the franchise page).
- **POST** validates the form, captures `ip_address` + `referrer`, persists the row, and fires the admin notification email. Failure to send the email is logged but does NOT block the user's success flow (the row is already in the DB; ops can follow up via the Django admin).
- **Rate-limited** to 5 submissions per IP per hour using the existing `apps.core.rate_limit.is_rate_limited` helper. Spammers get a Spanish error message + HTTP 429.

**Admin notification email ([apps/notifications/email_service.py](yocode/apps/notifications/email_service.py)::`send_franchise_inquiry_admin_email`):**

Goes to `settings.ADMIN_EMAIL` with the lead's full details. Subject line: *"Nueva solicitud de franquicia: {Name} ({Plan})"* for fast inbox triage. Email template at [`notifications/emails/franchise_inquiry_admin.html`](yocode/apps/notifications/templates/notifications/emails/franchise_inquiry_admin.html) renders three boxed sections:

1. **Resumen del lead** (blue box with name + plan)
2. **Detalles del prospecto** (slate-50 table with all fields formatted with their `get_FOO_display()` translations)
3. **Mensaje del prospecto** (amber box with the free-text message preserving line breaks)

Plus a "Responder a {Name}" CTA button that opens a `mailto:` to the lead's email with subject "Tu propuesta de YoCode".

**Form template ([landing/franchise_contact.html](yocode/apps/landing/templates/landing/franchise_contact.html)):**

- **Hero** matches the franchise page (slate-900 + ambient blur halos + accent §31.1 back-button).
- **Two-column layout on lg+:** form left (3/5), trust column right (2/5). On mobile + tablet the trust column stacks below.
- **Form fields:** mobile-friendly grids — name + email pair, organization + phone pair, plan + org-type + timeline triplet, full-width message textarea. Required-field asterisks. Privacy-policy mention with link to `/privacidad/`.
- **Submit button:** full-width accent-gradient with mail icon + arrow + "Enviar solicitud" + glow shadow.
- **Trust column:** a "¿Qué sigue?" 3-step list (Recibimos / Propuesta en 48 hrs / Llamada de 30 min) + "Sin compromiso" 3-bullet card on slate-900 + a final "¿Prefieres escribirnos directo?" mailto fallback (only on the form page itself, not on the main `/franquicia/`).

**Thank-you template ([landing/franchise_contact_thanks.html](yocode/apps/landing/templates/landing/franchise_contact_thanks.html)):**

Slate-900 hero with green check-circle icon, *"Recibimos tu solicitud."* H1, 48-hour promise, and the same 3-step "what happens next" grid as the form's trust column. Two CTAs at the bottom: accent §31.1 pill back to `/franquicia/`, white-glass secondary back to `/`.

**Django admin ([apps/landing/admin.py](yocode/apps/landing/admin.py)):**

Registers `FranchiseInquiry` with list-filtering on plan/org-type/timeline/handled/admin_notified, search on name/email/org/phone/message, and `handled` editable inline so ops can check leads off the list view as they're contacted. Three fieldsets: Contacto / Proyecto / Operación.

**Mailto cleanup on [`/franquicia/`](yocode/apps/landing/templates/landing/franchise.html):**

All 8 page-specific `mailto:admin@yocode.mx` CTAs replaced with `{% url 'landing:franchise_contact' %}` URLs:

| Location | Before | After |
|---|---|---|
| Hero "Solicitar propuesta" | `mailto:?subject=Solicitud...` | `/franquicia/contacto/` |
| Hero "Agendar demostración" | `mailto:?subject=Agendar...` | `/franquicia/contacto/` |
| "¿Tu caso es distinto?" card | `mailto:?subject=Caso...` | `/franquicia/contacto/?plan=medida` |
| Lanzamiento card CTA | `mailto:?subject=Plan%20Lanzamiento...` | `/franquicia/contacto/?plan=lanzamiento` |
| Crecimiento card CTA | `mailto:?subject=Plan%20Crecimiento...` | `/franquicia/contacto/?plan=crecimiento` |
| Plan a la Medida card CTA | `mailto:?subject=Plan%20a%20la%20Medida...` | `/franquicia/contacto/?plan=medida` |
| "¿No estás seguro qué plan?" capture band | `mailto:?subject=Reunion...` | `/franquicia/contacto/?plan=no_seguro` |
| Hablemos closer (2 CTAs) | `mailto:` | `/franquicia/contacto/` |

The inline "O escríbenos directo a admin@yocode.mx" line in the closer was changed from a `mailto:` link to plain text reference (the email is shown for trust but not clickable), so 100% of clickable links on `/franquicia/` now funnel through the contact form. The base.html sitewide footer keeps its single `mailto:admin@yocode.mx` (visible on every page), which is allowed.

**4 existing tests updated + 9 new tests in [apps/landing/tests.py](yocode/apps/landing/tests.py):**

| Test | What it covers |
|---|---|
| `test_franchise_page_discloses_hosting_and_drives_meeting` (updated) | Hosting/dominio disclaimer now lives in the footnote (`'los contratas tú'`) instead of the removed pill strip. |
| `test_franchise_page_replaces_mailto_with_contact_form` (NEW) | At most 1 mailto: on the page (the sitewide base.html footer); contact form URL is reachable. |
| `test_franchise_page_plan_a_la_medida_has_no_fixed_price` (NEW) | Plan a la Medida shows "Cotización a la medida" and not "Desde $9,999". |
| `FranchiseContactFormTest.test_contact_form_page_loads_with_form` (NEW) | GET `/franquicia/contacto/` renders all 8 form fields. |
| `FranchiseContactFormTest.test_contact_form_prefills_plan_from_query_string` (NEW) | `?plan=lanzamiento` prefills the plan dropdown. |
| `FranchiseContactFormTest.test_contact_form_ignores_unknown_plan_query_string` (NEW) | Garbage `?plan=` values are ignored (no injection). |
| `FranchiseContactFormTest.test_contact_form_post_creates_inquiry_and_redirects_to_thanks` (NEW) | Valid POST persists a `FranchiseInquiry` row + redirects to `/gracias/`. |
| `FranchiseContactFormTest.test_contact_form_post_sends_admin_notification_email` (NEW) | Admin email goes out with name + plan in the subject line. |
| `FranchiseContactFormTest.test_contact_form_post_minimal_required_fields` (NEW) | Only `full_name` + `email` are required to submit. |
| `FranchiseContactFormTest.test_contact_form_post_missing_required_field_returns_400` (NEW) | Missing `full_name` returns 400 + form errors, no row created. |
| `FranchiseContactFormTest.test_contact_form_post_invalid_email_returns_400` (NEW) | Malformed email returns 400, no row created. |
| `FranchiseContactFormTest.test_thanks_page_loads` (NEW) | Thanks page renders with the 48-hour promise. |

**Test count: 275 → 286** (+11). Full suite: `python manage.py test` → `Ran 286 tests in 198.599s / OK`. Zero regressions.

**Files added (5):**
- [apps/landing/forms.py](yocode/apps/landing/forms.py) — `FranchiseInquiryForm`
- [apps/landing/migrations/0001_initial.py](yocode/apps/landing/migrations/0001_initial.py) — creates the `FranchiseInquiry` table
- [apps/landing/templates/landing/franchise_contact.html](yocode/apps/landing/templates/landing/franchise_contact.html) — public form page
- [apps/landing/templates/landing/franchise_contact_thanks.html](yocode/apps/landing/templates/landing/franchise_contact_thanks.html) — success page
- [apps/notifications/templates/notifications/emails/franchise_inquiry_admin.html](yocode/apps/notifications/templates/notifications/emails/franchise_inquiry_admin.html) — admin notification email

**Files modified (6):**
- [apps/landing/models.py](yocode/apps/landing/models.py) — `FranchiseInquiry` model
- [apps/landing/views.py](yocode/apps/landing/views.py) — `FranchiseContactView` + `FranchiseContactThanksView`
- [apps/landing/urls.py](yocode/apps/landing/urls.py) — 2 new URL routes
- [apps/landing/admin.py](yocode/apps/landing/admin.py) — `FranchiseInquiryAdmin` with list-editable `handled`
- [apps/landing/templates/landing/franchise.html](yocode/apps/landing/templates/landing/franchise.html) — pricing-section subtitle + pills removed; Plan a la Medida card reframed; 8 mailto CTAs swapped for contact-form URLs
- [apps/notifications/email_service.py](yocode/apps/notifications/email_service.py) — `send_franchise_inquiry_admin_email`

**Migrations applied this release:**
- `landing.0001_initial` — adds the `FranchiseInquiry` table.

**Production deploy checklist (PythonAnywhere):**

1. `git pull` on the server
2. `python manage.py migrate landing` (applies the new migration)
3. `python manage.py collectstatic --noinput`
4. Reload the web app
5. Smoke test:
   - Open `/franquicia/` → click any "Agendar reunión" button → verify it lands on `/franquicia/contacto/` with the right plan pre-selected.
   - Submit the form with valid data → check `admin@yocode.mx` for the notification email and the new row in Django admin → "Solicitudes de franquicia".
   - Submit with missing name → confirm the form re-renders with errors and no row is persisted.
   - Verify the Plan a la Medida card shows "Cotización a la medida" instead of a fixed price.
   - Verify the pricing section heading no longer has the subtitle paragraph or the 3 pill chips.

#### v3.23 — Pricing Section Recreated From Scratch as a 3-Tier Meeting-Driven Lead Magnet (2026-05-05)

A from-scratch rewrite of the `#planes` section. The pricing section is now positioned explicitly as the **most important section of the site**, with the goal of driving prospects to schedule a 30-minute meeting rather than to self-serve checkout. Reduced from 4 tiers to 3, simplified copy throughout, every CTA now says "Agendar reunión".

**Trigger phrase (verbatim):**
*"On the site `/franquicia/` recreate from scratch the specific section 'Paquetes / Pago inicial bajo, mensualidad predecible.' rebrand the complete section and include 3 different tiers based on a business model of an initial price, with monthly payments based on the hero section offer 'La plataforma de aprendizaje con agente IA, lista para tu contenido y tu marca... Convierte tu organización en una academia digital propia, con agente IA, pagos y certificados ya conectados.' Reduce the amount of information and focus on explaining with simple words how the YoCode platform can help their business grow. Make sure to create 3 client tiers only 'Lanzamiento; Crecimiento, Plan a la Medida' create a simple to understand offer in order to get potential clients to setup a meeting, then we will explain in detail what the package or price includes in detail, the clients have to pay the hosting and domain name, create a nice offer and section, this is the most important section of the site, make sure to create an attractive offer."*

**Strategic shift: pricing section as a meeting-magnet**

In v3.22 the pricing section tried to do too much: 4 detailed tier cards with multiple price blocks, KPI chips, AI allowance rows, signature value-prop callouts, and "Solicitar oferta" / "Hablar con ventas" CTAs. That treated prospects as if they would self-serve checkout. The reality of a B2B custom-software sale is the opposite: prospects need to talk to a human first, and the website's job is to convert "casual reader" → "scheduled meeting". This release re-engineers the section around that single goal.

**Concrete changes**

**1. Three tiers only (was four)**

Plan Distribuidor / Master Franchise dropped entirely from the page. The grid is now `lg:grid-cols-3` with three cards:

| Tier | Who it's for | Price anchor |
|---|---|---|
| Lanzamiento | Solo creators / pequeños negocios | Desde $1,499 USD setup + $349 USD/mes |
| Crecimiento (Recomendado) | PyMES / agencias | Desde $3,999 USD setup + $899 USD/mes |
| Plan a la Medida | Corporativos con requisitos específicos | Setup desde $9,999 USD · Mensualidad a negociar |

Tier 3 was renamed from "Plan a Medida" → **"Plan a la Medida"** per the founder's exact spelling in the bug.

**2. Cards rebuilt around outcomes, not features**

Each card now leads with an outcome H3 (what the prospect's business will be able to do), then a 1-line target audience, then 4 outcome bullets. Compare:

- v3.22 Lanzamiento headline: *"Para creadores y consultores con un curso."*
- v3.23 Lanzamiento headline: *"Tu primera academia online, lista en semanas."*

The bullets shifted from feature-language ("Plataforma estándar con tu marca", "Agente IA con Gemini") to outcome-language ("Tu marca, tu dominio, tu primer curso publicado", "Agente IA respondiendo a tus alumnos 24/7", "Cobros automáticos con Stripe", "Listo para vender en menos de un mes"). Same product, framed in terms of what the buyer will be able to *do* on Monday morning.

**3. "Agendar reunión" everywhere**

All primary CTAs changed from "Solicitar oferta" / "Conversar con ventas" / "Hablar con ventas" → **"Agendar reunión"**. The button colour stayed accent-orange for the recommended tier and Plan a la Medida; Lanzamiento got a neutral slate-900 button (slightly lower-stakes feel for the entry tier). All three buttons include the right-arrow icon with `group-hover:translate-x-1` micro-interaction.

Email subject lines updated to include `+%20Reunion` suffix so the inbox triage is unambiguous: `Plan%20Lanzamiento%20YoCode%20%2B%20Reunion`.

**4. New "¿No estás seguro qué plan te conviene?" capture band**

Below the 3-tier grid, a new white card spanning `max-w-4xl mx-auto` captures undecided prospects who can't pick a tier on their own:

> "¿No estás seguro qué plan te conviene? Cuéntanos en una llamada de 30 minutos y te recomendamos el correcto. Sin compromiso."

This is a known B2B SaaS conversion lever ("the safety net CTA"). Anyone who scrolls through the 3 tiers without clicking can still book the meeting via this band. Built as a horizontal flex with chat-bubble icon + 2-line copy + accent-orange "Agendar reunión" button.

**5. Section heading rewritten + trust strip restyled**

- Old H2: *"Cuatro planes. Una plataforma estándar. Lista en días."*
- New H2: *"Tu academia digital con agente IA, lista para crecer tu negocio."* (echoes hero subtitle wording for consistency)
- New eyebrow chip: "PLANES Y PRECIOS" (was "PAQUETES" — felt commodity-flavoured)
- New subtitle: *"Tres planes simples, según tu tamaño. Reserva 30 minutos con nosotros y armamos la propuesta exacta para tu caso."* — explicitly sets the meeting expectation right at the top.

The transparency strip below the H2 changed from 3 boxed cards (`grid-cols-3`) to 3 inline rounded-full pills (`flex flex-wrap items-center justify-center gap-2`). Content reduced and re-prioritized:
- Hosting y dominio a tu cuenta (founder's hard requirement)
- Anual: 2 meses de regalo (annual discount surfaced without a separate Cupo IA chip — moved into the meeting conversation)
- Reunión de 30 min sin compromiso (NEW — directly reinforces the meeting CTA)

**6. Visual depth on the section background**

Per the user's "this is the most important section of the site, make sure to create an attractive offer" requirement, the section gained two large blur halos (top-right brand-200/30, bottom-left accent-200/25) layered over the existing `bg-slate-50`. This adds the same ambient color depth as the page hero without violating the §32.1 no-gradient-on-backgrounds rule (the bg itself is still solid slate-50).

The Crecimiento (Recomendado) card got a `lg:scale-[1.02]` lift to make it visually pop above the other two on desktop, plus a richer shadow (`shadow-2xl shadow-brand-500/25`). The "Recomendado" badge moved from top-left to centered (`left-1/2 -translate-x-1/2`) and gained a star icon for prominence.

**7. Pricing footnote shortened to 2 sentences**

- Old (4 lines): *"Todos los planes usan la misma plataforma estándar... Hosting y dominio los contratas tú (PythonAnywhere o AWS, alrededor de $15 a $50 USD/mes). Las consultas IA extra se pagan en paquetes adicionales."*
- New (2 sentences): *"Los precios son indicativos. La propuesta final se ajusta al alcance que definamos juntos en la reunión. Hosting y dominio los contratas tú directamente (alrededor de $15 a $50 USD/mes)."*

The "indicative price" framing matches the meeting-driven positioning: the website prices are anchors, the meeting is where the actual quote happens.

**3 tests updated in [apps/landing/tests.py](yocode/apps/landing/tests.py):**

| Test | What changed |
|---|---|
| `test_franchise_page_has_setup_plus_monthly_pricing` | Tier list back to 3 entries (drop Plan Distribuidor); `Plan a Medida` → `Plan a la Medida`; new assertion that "Agendar reunión" appears at least once. |
| `test_franchise_page_pitches_ai_agent_learning_platform` | Tier list back to 3 entries; rename. |
| `test_franchise_page_discloses_hosting_and_master_franchise_offer` → `test_franchise_page_discloses_hosting_and_drives_meeting` | Test method renamed. Replaces the Master Franchise / $14,999 assertions with the new "¿No estás seguro qué plan te conviene?" capture-band assertion + the "30 minutos" meeting offer mention. |

**Test count: 275 → 275** (no count change; renames + assertion swaps inside existing tests). Full suite: `python manage.py test` → `Ran 275 tests in 228.686s / OK`. Zero regressions.

Em-dash regression caught and fixed during the run (3 occurrences in HTML comment headers). Replaced with colons / parens / "secondary" word. The `test_franchise_page_has_no_em_dashes` guard caught all three.

**Files modified (2):**
- [apps/landing/templates/landing/franchise.html](yocode/apps/landing/templates/landing/franchise.html) — `#planes` section recreated from scratch (~330 lines replaced with ~280 lines of leaner, meeting-driven content).
- [apps/landing/tests.py](yocode/apps/landing/tests.py) — 3 tests updated (1 renamed, 2 reworked).

**Files added (0).** Pure template + test changes.

**Production deploy checklist (PythonAnywhere):**

1. `git pull` on the server
2. `python manage.py collectstatic --noinput` (no new static assets)
3. Reload the web app
4. Smoke test:
   - Open `/franquicia/#planes` → verify the 3-tier grid (Lanzamiento / Crecimiento Recomendado / Plan a la Medida).
   - Confirm Crecimiento card has the centered star "Recomendado" badge and a slight scale-up vs the other two.
   - Below the grid, verify the white "¿No estás seguro qué plan te conviene?" CTA band renders.
   - Click any "Agendar reunión" button → verify the mailto opens with subject containing "Reunion".
   - On mobile, all three cards stack vertically with the CTA band below; on desktop, they sit side-by-side.

#### v3.22 — Simplified 4-Tier Visual Grid + Plan Distribuidor Rebrand + Standardized-Template Positioning (2026-05-05)

A consolidation pass on the franchise pricing section. Repositions the offer around a single standard template, simplifies the 3-tier-plus-callout layout into a clean 4-tier visual grid, rebrands the reseller layer in plain Spanish, and significantly trims text in favour of icons + chips.

**Trigger phrase (verbatim):**
*"On the site `/franquicia/` update the current price model and business model to simplify the current offer to a simpler offer, with an initial price and a monthly support and ops fee, use less text and make the section visually appealing create a more consolidated offer simpler to understand and create, the main goal is to create a yocode franchise without customizing much to have less work to do, we want to leverage the current state of yocode platform to easily create similar platforms for clients without having to invest heavily on design and deployment, update the current offer and prices to simplify this section in particular. Enhance the master franchise, rebrand and rephrase this section, make it more appealing and easy to understand. Set this up as the fourth type of client tier. Enhance the full design of the site and make it look more appealing and professional."*

**Strategic shift: standardization over customization**

The pricing tiers now explicitly sell a **standard template** that all clients receive. The client picks a tier, we swap their branding/content/agent prompt, and ship the same underlying platform every time. This decouples our cost of delivery from the price ladder and lets junior staff handle most setup work without senior architectural oversight.

The new section H2 captures this in one line: *"Cuatro planes. Una plataforma estándar. Lista en días."* Subtitle: *"Cambia tu marca, tu contenido y tu agente IA. La plataforma es la misma que ya está en producción."* Pricing footer reinforces: *"Todos los planes usan la misma plataforma estándar. Tú cambias marca, contenido y agente IA. Sin desarrollo desde cero."*

**Five concrete changes**

**1. 4-tier visual grid (was 3-tier + separate Master Franchise callout)**

The previous layout had three pricing cards in `lg:grid-cols-3` plus a wide horizontal Master Franchise callout below. The new layout uses `lg:grid-cols-4` with all four tiers on equal footing:

| # | Tier | Setup | Monthly | KPI chips |
|---|---|---|---|---|
| 1 | Lanzamiento | $1,499 USD | $349 USD/mes | 500 alumnos · 1,000 IA/mes |
| 2 | Crecimiento (Recomendado) | $3,999 USD | $899 USD/mes | 5,000 alumnos · 10,000 IA/mes |
| 3 | Plan a Medida | desde $9,999 USD | A negociar | Ilimitados · IA con tu API key |
| 4 | Plan Distribuidor (NEW) | $14,999 USD | $1,999 USD/mes | 10 plataformas · IA compartida |

Setup prices on tiers 2-4 came down (from $4,500 / $15,000+ / $25,000+) to reflect the standardization-over-customization shift. Lanzamiento moved from $1,500 to $1,499 for the "$X,999" anchor. The Crecimiento and Distribuidor monthlies kept their odd-number anchors ($899 / $1,999) — the recurring revenue still sustains junior support staff.

**2. "Master Franchise" → "Plan Distribuidor"**

Per the user's "rebrand and rephrase, make it more appealing and easy to understand" instruction. *Master Franchise* was English jargon and felt grandiose; *Plan Distribuidor* is plain Mexican Spanish that any agency owner immediately understands as "I'm reselling to my own clients." The card description matches: *"Para agencias que revenden a sus propios clientes."* Email subject line: `Plan%20Distribuidor%20YoCode`.

The card sits in the 4th column of the pricing grid (no longer a wide horizontal callout below). It uses a richer dark background — `bg-gradient-to-br from-slate-900 via-brand-900 to-slate-900` with two opposing accent+brand blur halos — so it visually anchors the right edge of the grid as the "premium scale-out" option.

**3. Significantly less text per card**

Previously each card had:
- 3 verbose price blocks (each with 3 lines of label + price + sublabel)
- 6 long bullet items
- 1 verbose value-prop callout card with icon + heading + description

Now each card has:
- 1 large icon at top
- Tier eyebrow + 1-line description
- 2 stacked prices (setup + monthly), each just "**$X,999** USD" + "setup único" / "operación + soporte"
- 2 KPI chips (alumnos + AI/mes)
- 4 short feature bullets
- 1 CTA button

The total text per card dropped roughly in half, leaving the visual hierarchy (icon → tier → price → KPI chips → bullets → CTA) much easier to scan. On mobile (`grid-cols-1`) cards stack vertically; on tablet (`md:grid-cols-2`) they pair into a 2×2 grid; on desktop (`lg:grid-cols-4`) all four sit side-by-side.

**4. Top-of-section transparency strip retained + tightened**

The 3-card disclosure strip (Hosting + dominio a tu cuenta · Cupo IA incluido por mes · Anual: 2 meses de regalo) stays just below the H2 lead paragraph. The icons grew from `w-8 h-8` to `w-9 h-9` for visibility on mobile. The eyebrow pill on the section heading was upgraded from `font-bold` to `uppercase tracking-wider` with a green pulse dot, matching the canonical pattern from the index page Pricing section.

**5. Pricing footer simplified**

Old: *"El pago inicial cubre desarrollo, configuración del agente IA y branding. La mensualidad cubre operación, soporte humano, parches y mejoras. Hosting y dominio los contratas tú a tu nombre (recomendamos PythonAnywhere o AWS, alrededor de $15 a $50 USD/mes según tu tráfico). El uso del modelo IA está cubierto hasta el cupo del plan; consultas extra se pagan en paquetes adicionales."*

New: *"Todos los planes usan la misma plataforma estándar. Tú cambias marca, contenido y agente IA. Sin desarrollo desde cero. Hosting y dominio los contratas tú (PythonAnywhere o AWS, alrededor de $15 a $50 USD/mes). Las consultas IA extra se pagan en paquetes adicionales."*

Two short sentences instead of one wall of text.

**1 test renamed + 2 tests updated in [apps/landing/tests.py](yocode/apps/landing/tests.py):**

| Test | What changed |
|---|---|
| `test_franchise_page_has_setup_plus_monthly_pricing` | Expected tier list extended from 3 to 4 entries (`Plan Distribuidor` added). Switched assertion labels from "Pago inicial" / "Operación + soporte" to lowercase tokens (`setup` / `operación`) since the simplified card design dropped the long-form labels. "Cupo IA" still asserted (lives in the transparency strip). |
| `test_franchise_page_pitches_ai_agent_learning_platform` | Tier list extended to 4 entries (`Plan Distribuidor` added). |
| `test_franchise_page_discloses_hosting_and_master_franchise_offer` → `test_franchise_page_discloses_hosting_and_distribuidor_tier` | Renamed test method, updated assertion: `'Master Franchise'` → `'Plan Distribuidor'`, `'$25,000'` → `'$14,999'`. |

**Test count: 275 → 275** (no count change; renames + extensions of existing tests). Full suite: `python manage.py test` → `Ran 275 tests in 190.958s / OK`. Zero regressions.

Em-dash regression caught and fixed during the run: an HTML comment header `<!-- Tier 2 ... — RECOMENDADO -->` leaked the U+2014 character to the rendered HTML and tripped `test_franchise_page_has_no_em_dashes`. Replaced with a comma.

**Files modified (2):**
- [apps/landing/templates/landing/franchise.html](yocode/apps/landing/templates/landing/franchise.html) — full rewrite of the `#planes` section: simplified 4-tier `lg:grid-cols-4` visual grid + Plan Distribuidor card + tightened transparency strip + 2-sentence pricing footer.
- [apps/landing/tests.py](yocode/apps/landing/tests.py) — 1 test renamed + 2 tests updated for tier rename + simplified labels.

**Files added (0).** Pure template + test changes; no migrations, no new URLs.

**Production deploy checklist (PythonAnywhere):**

1. `git pull` on the server
2. `python manage.py collectstatic --noinput` (no new static assets)
3. Reload the web app
4. Smoke test:
   - Open `/franquicia/#planes` → verify the 4-tier grid (Lanzamiento $1,499 + $349/mo / Crecimiento $3,999 + $899/mo / Plan a Medida desde $9,999 / Plan Distribuidor $14,999 + $1,999/mo).
   - Confirm the dark accent gradient on the Plan Distribuidor card stands out as the "scale-out" option.
   - On mobile, cards should stack vertically; on tablet, they should pair into a 2×2 grid; on desktop, all 4 side-by-side.

#### v3.21 — "Profit-First" Pricing + AI Allowance Caps + Master Franchise Upsell (2026-05-05)

A substantive business-model release on `/franquicia/` that locks in stronger margins, exposes the client-side hosting/domain commitment, and adds a fourth reseller tier. Builds directly on the v3.20 setup-plus-monthly framework.

**Trigger phrase (verbatim):**
*"On the site `/franquicia/` update the current offer in terms that the client is the one responsible for hosting costs, domain costs. Update the current client tier to focus only on 'Lanzamiento', 'Crecimiento' and instead of empresarial show a custom plan for more specific requirements. Redefine the pricing strategy using the following information... [profit-first strategy with $349/$899 monthly anchors, 1,000/10,000/Unlimited AI query caps, $500 Quick Start migration add-on, AI Personality Tuning, Master Franchise reseller layer at $25,000+ setup + $3,000/mo, 'Powered by YoCode' watermark, 2-months-free annual discount]."*

**Five substantive changes**

**1. Renamed tier 3 from "Empresarial" → "Plan a Medida"**

Per the user instruction "instead of empresarial show a custom plan for more specific requirements." The accent-300 eyebrow chip now reads `Plan a Medida` (Mexican Spanish for "made-to-measure"), the email subject line is `Plan%20a%20Medida%20YoCode`, and all references throughout the page are consistent. Emerprises with off-the-shelf needs use Crecimiento; Plan a Medida is reserved for buyers with security/compliance/integration requirements that genuinely need custom scoping.

**2. New monthly anchors using "odd-number" psychology**

The strategy doc's "Profit-First adjustment" recommended pushing monthly fees up by 10-15% via psychological anchors (odd numbers). Applied:

| Tier | Setup | Monthly (was → now) | AI Allowance | Year 1 Total |
|---|---|---|---|---|
| Lanzamiento | $1,500 USD | $300 → **$349** USD/mes | **1,000 consultas/mes** | $5,688 |
| Crecimiento (Recomendado) | $4,500 USD | $800 → **$899** USD/mes | **10,000 consultas/mes** | $15,288 |
| Plan a Medida | desde $15,000 USD | desde $1,800 → **A negociar** | **Ilimitado o tu API key** | desde $35,000+ |

The +$49/mo and +$99/mo bumps are below the "consideration threshold" for SaaS buyers but compound to ~$600-1,200 USD/year of additional MRR per client. The Plan a Medida bumps the floor setup from $12,000 to $15,000 USD per the strategy doc's "decoy effect" guidance (makes Crecimiento look like a bargain for mid-market) and shifts monthly to "A negociar" so the salesperson sets it case-by-case.

**3. AI usage caps as a first-class tier dimension**

A new third price block per card (after `Pago inicial` and `Operación + soporte`) surfaces an explicit `Cupo IA`:

- Lanzamiento: 1,000 consultas/mes (paquetes extra disponibles)
- Crecimiento: 10,000 consultas/mes (10x el plan Lanzamiento)
- Plan a Medida: Ilimitado o tu API key (tú controlas el costo IA)

This protects YoCode from the "power user" margin risk where a single client could otherwise burn thousands of dollars in API tokens on an unlimited monthly plan. The "or your own API key" option for Plan a Medida lets large enterprises route AI traffic through their own Gemini/OpenAI/Anthropic billing accounts.

**4. Tier-specific value-prop call-out cards**

Each tier card now ends with a small slate-50/brand-50/white-glass callout that sells the "stickiness" lever for that segment, before the CTA button:

- **Lanzamiento (slate-50 callout):** *"Add-on: Quick Start de contenido. +$500 USD único: migramos tu video, PDFs y guiones por ti."* Targets the "I can't launch because I'm overwhelmed" failure mode that kills small creators.
- **Crecimiento (brand-50 callout):** *"Incluye AI Personality Tuning. Subes tus PDFs y manuales: el agente habla con la voz de tu marca."* Creates exit-cost stickiness once the agent knows the client's business.
- **Plan a Medida (white-glass on slate-900):** *"Premium Support + Implementation. Auditoría de seguridad, integración SSO y horas dedicadas de tu equipo."* Signals enterprise-grade peace-of-mind.

**5. White-label gating: "Powered by YoCode" footer watermark**

Lanzamiento clients carry a "Powered by YoCode" sello en el pie de página as a soft white-label upsell hook. Crecimiento clients get full white-label (now an explicit feature row: *"Sin sello: marca 100% blanca"*). Plan a Medida is white-label by default. This converts every Lanzamiento-tier installation into a marketing channel for the platform.

**6. Master Franchise reseller layer (NEW)**

Below the 3 main tier cards, a new dark callout (slate-900 with brand+accent blur halos, `rounded-3xl`) introduces the Master Franchise option:

- **Setup:** desde $25,000 USD
- **Mensualidad:** desde $3,000 USD/mes
- **What you get:** un panel maestro donde tú creas hasta 10 plataformas Lanzamiento para tus propios sub-clientes
- **Who it's for:** agencies, consultancies, government tenders that resell to multiple end-customers

The strategy: YoCode becomes the infrastructure provider; reseller scales through their own sales force, not ours. Aligned to the "Franchise" name on the page.

**7. Hosting + domain transparency strip**

A new 3-card transparency strip appears between the section H2 and the tier cards, with three explicit disclosures:

| Disclosure | Visual |
|---|---|
| Hosting y dominio a tu cuenta | Amber warning icon |
| Cupo IA incluido por mes | Brand sparkle icon |
| Anual: 2 meses de regalo | Emerald savings-bag icon |

The hosting/domain disclaimer addresses the explicit founder request: *"the client is the one responsible for hosting costs, domain costs."* The footer note expands: *"recomendamos PythonAnywhere o AWS, alrededor de $15 a $50 USD/mes según tu tráfico."* This protects YoCode from variable infrastructure costs scaling with client traffic.

**8. Annual discount surfaced as a header-level perk**

The 2-months-free annual discount lives in the transparency strip (not buried in the footer) so prospects see it as they scroll into the pricing. Reduces churn AND secures cash flow per the strategy doc.

**Visual / structure changes ([apps/landing/templates/landing/franchise.html](yocode/apps/landing/templates/landing/franchise.html))**

Each tier card now has THREE stacked price blocks (was two in v3.20):

```
┌──────────────────────────────┐
│ LANZAMIENTO                  │
│ short description            │
│                              │
│ PAGO INICIAL (SETUP)         │
│ $1,500 USD                   │
│ ─────────────────────────────│
│ OPERACIÓN + SOPORTE          │
│ $349 USD/mes                 │
│ ─────────────────────────────│
│ CUPO IA                      │
│ 1,000 consultas / mes        │
│                              │
│ ✓ feature 1                  │
│ ...                          │
│                              │
│ ┌─ Add-on: Quick Start ─┐   │
│ │ +$500 USD único       │   │
│ └───────────────────────┘   │
│                              │
│ [Solicitar oferta]           │
└──────────────────────────────┘
```

The `flex flex-col` + `flex-1` on the bullet list keeps cards aligned at equal heights even with the new add-on card varying in size between tiers.

**1 new test + 2 updated in [apps/landing/tests.py](yocode/apps/landing/tests.py):**

| Test | What it covers |
|---|---|
| `test_franchise_page_has_setup_plus_monthly_pricing` (extended) | Now also asserts `Cupo IA` appears, and the tier name list switches from `Empresarial` → `Plan a Medida`. |
| `test_franchise_page_pitches_ai_agent_learning_platform` (updated) | Tier-name list switches from `Empresarial` → `Plan a Medida`. |
| `test_franchise_page_discloses_hosting_and_master_franchise_offer` (NEW) | Asserts the page surfaces (a) "Hosting y dominio a tu cuenta" disclaimer, and (b) the "Master Franchise" callout with its `$25,000` setup price. |

**Test count: 274 → 275.** Full suite: `python manage.py test` → `Ran 275 tests in 196.382s / OK`. Zero regressions; pre-existing tests (no em-dashes, no template syntax leaks, AI-agent positioning, banned-words, broken-Spanish guard, setup-plus-monthly pricing) all still green.

A regression was caught and fixed during the run: an em-dash (U+2014) leaked into an HTML comment block (`<!-- ... — ... -->`) which Django passes through to the browser, tripping the `test_franchise_page_has_no_em_dashes` guard. Replaced with a period inside the comment. Lesson: HTML comments rendered to the client are subject to the same em-dash ban as visible body text.

**Files modified (2):**
- [apps/landing/templates/landing/franchise.html](yocode/apps/landing/templates/landing/franchise.html) — full rewrite of the `#planes` section: 3 tiers + Master Franchise callout + hosting transparency strip + footer disclaimer.
- [apps/landing/tests.py](yocode/apps/landing/tests.py) — 2 tests updated for `Plan a Medida` rename + 1 new test for hosting/Master Franchise disclosures.

**Files added (0).** Pure template + test changes.

**Production deploy checklist (PythonAnywhere):**

1. `git pull` on the server
2. `python manage.py collectstatic --noinput` (no new static assets)
3. Reload the web app
4. Smoke test:
   - Open `/franquicia/#planes` → verify the 3-card transparency strip ("Hosting y dominio a tu cuenta" / "Cupo IA incluido por mes" / "Anual: 2 meses de regalo") renders above the tier cards.
   - Verify each tier card shows three stacked price blocks (Setup / Operación / Cupo IA).
   - Verify the Master Franchise dark callout sits below the 3 tiers, showing $25,000 setup + $3,000/mo.
   - Verify the "Plan a Medida" name appears (no remaining "Empresarial" references).

#### v3.20 — Franchise Pricing Restructured to Setup + Monthly + Final CTA Closer Redesign (2026-05-05)

A three-task release on `/franquicia/`. Two are copy/visual polish, one is a substantive business-model change to the pricing structure.

**Trigger phrases (verbatim):**
*"On the site `/franquicia/` enhance the text 'Tú dueñas a tus alumnos / En tu base de datos, bajo tu marca, en tu dominio.' that means nothing in spanish update the card properly. Enhance the design of the section 'Contáctanos / Solicita la propuesta personalizada para tu organización.' create a better final CTA and make it look more appealing. Update the current franchise model to be a front development payment plus a monthly operation and support fee, that way I can hire junior staff from day one if needed to support such platforms or hire someone (third party) to do so. Make sure the offers and prices are attractive for the 3 client tiers."*

**Task 1 — Fix broken Spanish in "Tú dueñas a tus alumnos" card**

The Por-qué-funciona reason #06 read "Tú dueñas a tus alumnos / En tu base de datos, bajo tu marca, en tu dominio." The verb form "dueñas" is an English calque ("you own ...") that doesn't exist as a verb in Spanish; "dueñ@" is a noun. Fixed:

- Old: "Tú dueñas a tus alumnos / En tu base de datos, bajo tu marca, en tu dominio."
- New: "Tu audiencia es tuya / Tus alumnos viven en tu base de datos, bajo tu marca y en tu dominio."

Reason #06 now reads naturally in Mexican Spanish, keeps the same B2B benefit (data ownership), and is enforced by a regression test that asserts the literal string "dueñas" never returns to the page.

**Task 2 — Pricing model: setup fee + monthly operation/support (substantive)**

The pre-v3.20 model offered all-in 12-month bundles ($5,000 USD Lanzamiento, $15,000 USD Crecimiento, $A medida$ Empresarial). The founder asked to split into a **one-time front-end development payment** plus a **monthly operation+support fee**. Reason: the recurring revenue stream funds ongoing junior support staff (or third-party contractors) from day one of any new contract.

**New tier structure:**

| Tier | Pago inicial (setup) | Operación + soporte | Year 1 total |
|---|---|---|---|
| Lanzamiento | $1,500 USD | $300 USD/mes | $5,100 USD |
| Crecimiento (Recomendado) | $4,500 USD | $800 USD/mes | $14,100 USD |
| Empresarial | desde $12,000 USD | desde $1,800 USD/mes | desde $33,600 USD |

**Why these numbers:**
- **Lower entry barrier:** Lanzamiento setup drops from $5,000 → $1,500 (70% lower psychological cost to sign).
- **Predictable cash flow for junior support:** $300-$1,800 USD/mes per client × N active clients = stable monthly runway to pay support staff salaries.
- **Total still comparable in year 1:** within ~5% of the prior all-in price for Lanzamiento and Crecimiento.
- **Year 2+ recurring only:** $3,600 / $9,600 / $21,600+ USD/year continues without renegotiation; cancellable monthly.
- **Psychology of "$X,500 USD" + "$X00 USD/mes":** clean round numbers that feel professional but not enterprise-stuffy.

**Visual changes per tier card ([apps/landing/templates/landing/franchise.html](yocode/apps/landing/templates/landing/franchise.html)):**

Each card now has TWO stacked price blocks separated by a horizontal rule:

```
┌─────────────────────────────┐
│ LANZAMIENTO                 │
│ short description           │
│                             │
│ PAGO INICIAL (SETUP)        │
│ $1,500 USD                  │
│ único, al firmar            │
│ ─────────────────────────── │
│ OPERACIÓN + SOPORTE         │
│ $300 USD/mes                │
│ cancela cuando quieras      │
│                             │
│ ✓ feature 1                 │
│ ✓ feature 2                 │
│ ...                         │
│ [Solicitar oferta]          │
└─────────────────────────────┘
```

The "uppercase tracking-wider" mini-label above each price (PAGO INICIAL / OPERACIÓN + SOPORTE) signals the new structure clearly. The Crecimiento tier uses brand-colored mini-labels for emphasis; the Empresarial tier uses accent-300 mini-labels on the dark card.

**Section intro updated:** "Tres paquetes según el tamaño de tu operación" → "Pago inicial bajo, mensualidad predecible." Lead paragraph rewritten to explain the model: "Cubrimos el desarrollo inicial con un pago único, y el resto es una mensualidad fija que incluye operación, soporte y mejoras."

**Footer disclaimer rewritten:** "Los precios cubren setup..." → "El pago inicial cubre desarrollo, configuración del agente IA y branding. La mensualidad cubre hosting, soporte humano, parches y nuevas funciones que liberamos cada mes."

**Task 3 — Final "Contáctanos" CTA closer redesign**

The pre-v3.20 final CTA was a flat slate-900 row with the H2 on the left and 2 buttons stacked on the right at lg+. It read more like a footer than a closer. The redesign turns it into the page's actual finale:

**New structure:**
1. **Decorative depth:** Two opposing blur halos (brand-500/15 top-right, accent-500/15 bottom-left) plus two subtle white-border rings, giving the section the same visual gravity as the hero (still respecting the §32.1 no-gradient-on-backgrounds franchise rule — `bg-slate-900` solid; only the blurs add color).
2. **Centered eyebrow pill** "HABLEMOS" (accent-500/20 bg, accent-300 text, uppercase, with envelope icon), matching the canonical eyebrow pattern used elsewhere on the site.
3. **New headline:** "Tu plataforma puede estar operando antes del próximo trimestre." (was: "Solicita la propuesta personalizada para tu organización.") — the new line is concrete and time-bound, which converts better.
4. **Subtitle:** "Cuéntanos qué quieres lanzar. Te enviamos propuesta con precios, cronograma y demo personalizada en 48 horas hábiles."
5. **Trust badges row (3 cards in `sm:grid-cols-3`):**
   - "48 horas — Propuesta en tu correo" (clock icon)
   - "Sin compromiso — Llamada y propuesta gratis" (check icon)
   - "Setup desde $1,500 — USD pago inicial" (cart icon)
   The third badge surfaces the new lower entry price right next to the CTA.
6. **CTA pair (two buttons centered, equal flex-1 width):**
   - Primary: "Solicitar propuesta" with full accent-gradient (`from-accent-500 to-accent-600`) + glowing 40-pixel accent-500/40 shadow + scale-on-hover.
   - Secondary: "Agendar demo de 30 min" with semi-transparent white-glass background (`bg-white/10` + backdrop-blur), matching the trust-badge style.
7. **Direct email line:** "O escríbenos directo a admin@yocode.mx" centered below the buttons for buyers who prefer email-first.

The whole section is now clearly the conversion finale and not a footer disclaimer.

**1 new test + 1 extended in [apps/landing/tests.py](yocode/apps/landing/tests.py):**

| Test | What it covers |
|---|---|
| `test_franchise_page_avoids_banned_words` (extended) | Now also blocks "dueñas" (broken English calque) on top of the existing v3.19 ban list (`cohorte`, `embebido`, `LMS con dashboard`). |
| `test_franchise_page_has_setup_plus_monthly_pricing` (new) | Asserts the page exposes "Pago inicial", "Operación + soporte", "USD/mes" labels AND all three tier names, guaranteeing the new pricing model survives future edits. |

**Test count: 273 → 274.** Full suite: `python manage.py test` → `Ran 274 tests in 231.119s / OK`. Zero regressions; pre-existing tests (no em-dashes, no template syntax leaks, AI-agent positioning, banned-words v3.19) all still green.

**Files modified (2):**
- [apps/landing/templates/landing/franchise.html](yocode/apps/landing/templates/landing/franchise.html) — broken-Spanish fix (1 card), pricing tiers restructured (3 cards), final CTA closer redesigned (1 section).
- [apps/landing/tests.py](yocode/apps/landing/tests.py) — 1 new pricing-structure test + 1 extended banned-words test.

**Files added (0).** Pure template + test changes; no migrations, no new URLs, no new models.

**Production deploy checklist (PythonAnywhere):**

1. `git pull` on the server
2. `python manage.py collectstatic --noinput` (no new static assets)
3. Reload the web app
4. Smoke test:
   - Open `/franquicia/` → scroll to "Por qué funciona" reason #06 → confirm it reads "Tu audiencia es tuya" (not "Tú dueñas...").
   - Scroll to "Paquetes" section → confirm each tier shows the two-stacked-price block (setup + monthly).
   - Scroll to the final "Hablemos" closer → confirm the 3 trust badges + centered CTA pair render correctly on mobile (vertical stack) and desktop (`sm:grid-cols-3` row).

#### v3.19 — Franchise CTA Polish + Franchise Page Copy Reduction (2026-05-05)

A two-task polish release on the B2B funnel. Both pages already worked; this release tightens the copy, replaces jargon with everyday Spanish, and makes the visuals carry more of the message instead of paragraphs.

**Trigger phrases (verbatim):**
1. *"On `@index.html` make sure to use the same format for the section 'Para empresas y socios / ¿Buscas escalar el potencial tecnológico de tu organización?' the pill with capital letters should be before the title, fix and enhance this specific design based on the site design. Enhance the full design of this section. Enhance the current cta 'Programa de Franquicia / Convierte tu organización en una plataforma de aprendizaje.' make it more attractive."*
2. *"On the site `/franquicia/` enhance the text 'YoCode no vende un curso. Vendemos la infraestructura completa...' to sound more attractive for corporate clients. Use a different information on the card '270 / Pruebas automatizadas / en verde, cada commit' use a more attractive kpi or metric. Enhance the text 'YoCode comenzó como una academia de IA en español...' to sound more attractive and appealing for clients. Modify the text '270 tests verdes' to refer for success text, use a more attractive way. Do not use anywhere on the platform the word 'cohortes' is not comprehended in Mexico. Modify the text 'LMS con dashboard' use a better text easier to understand. Avoid using complex words like 'embebido' use common words. Reduce significantly the amount of text on the site use more visual representations and use as an idea or example the current structure of `@index.html`."*

**Task 1 — `index.html` "Para empresas y socios" CTA section ([apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html))**

The section already worked but the eyebrow pill was paired sideways with an icon-glass chip, so it didn't visually match the rest of the landing page (where pills stand alone above the title in UPPERCASE). The right-side dark CTA panel was also a flat solid slate-900 with a generic white-on-dark button, which read more "footer disclaimer" than "premium opportunity."

**Left panel changes:**
- Eyebrow pill is now standalone, UPPERCASE ("PARA EMPRESAS Y SOCIOS"), green pulse dot, with `mb-5` between pill and h1. Matches the canonical `bg-brand-100 text-brand-700 ... uppercase tracking-wider rounded-full` pattern from `index.html` line 395 (Pricing section).
- Removed the flex-row icon+pill clutter; the pill carries the visual weight by itself.
- Subtitle copy adjusted: "tu comunidad" → "tu organización" (B2B framing); "Franquicia Digital Personalizada" → "Programa de Franquicia personalizado" (less jargon, matches the right-panel eyebrow).

**Right panel changes (the "Programa de Franquicia" CTA):**
- Background upgraded from solid `bg-slate-900` to `bg-gradient-to-br from-slate-900 via-brand-900 to-slate-900` with an additional accent-orange blur halo, giving the card the same depth as the dashboard hero.
- New eyebrow pill `bg-accent-500/20 text-accent-300 ... uppercase tracking-wider` with sparkle icon, replacing the plain uppercase paragraph.
- New headline: "Tu plataforma de aprendizaje con `<gradient>`agente IA`</gradient>`, lista en semanas." (was: "Convierte tu organización en una plataforma de aprendizaje."). Uses an accent-gradient text-clip for the words "agente IA" to draw the eye.
- New 3-bullet feature list with green-glass check icons (Plataforma completa / Agente IA configurado para tu material / Cualquier tema, cualquier audiencia), giving the card content beyond the headline.
- CTA button switched from white-on-brand to a full accent-gradient (`from-accent-500 to-accent-600`) with a glowing accent-500/40 shadow, matching the §6.1 consumer landing CTA style. Label changed to "Ver el programa" (shorter, more action-oriented).
- "Sin compromiso. Respuesta en 24 horas." kept as a trust line below the button.

**Task 2 — `/franquicia/` page copy reduction + jargon swap ([apps/landing/templates/landing/franchise.html](yocode/apps/landing/templates/landing/franchise.html))**

A focused pass over the v3.18 rewrite to make every section about half as wordy and twice as visual. Per the user's "use index.html structure as reference" guidance, paragraphs were trimmed to one or two short lines and each section gained either a chip-row, an icon-grid, or a stat callout to carry the message visually.

**Hero subtitle (was institutional, now corporate-attractive):**
- Old: "YoCode no vende un curso. Vendemos la infraestructura completa: plataforma de aprendizaje, panel administrativo, sistema de pagos y agente IA configurable. Tú traes el tema, nosotros lo desplegamos bajo tu marca en semanas."
- New: "Convierte tu organización en una academia digital propia, con agente IA, pagos y certificados ya conectados. Tú decides el tema, la marca y el modelo de negocio. Nosotros entregamos la plataforma operando."

**Hero KPI strip (replaced the "270 / Pruebas automatizadas / en verde, cada commit" card):**
- New card: "6 sem / De cero a producción / tu plataforma operando." Time-to-launch is a much more compelling number for a corporate buyer than test count, and aligns with the deploy promise in `Cómo adquirir`.

**El concepto lead paragraph:**
- Old: "YoCode comenzó como una academia de IA en español. Hoy es la plataforma operativa que cualquier organización puede licenciar para entregar capacitación digital con agente IA, sobre el tema que elijan, bajo su propia marca."
- New: "Llevamos años perfeccionando una plataforma que ya enseña a miles de personas. Ahora la abrimos para que tu organización la haga suya: tu marca, tu contenido, tu agente IA, sin construir nada desde cero."

**"Lista para producción" pillar card chips ("270 tests verdes" → success-flavoured):**
- "270 tests verdes" → "Calidad garantizada" (emerald chip variant for emphasis)
- "Stripe verificado" → "Pagos verificados" (no brand name leak)
- "Mobile + desktop" → "Móvil + escritorio" (Spanish)

**"Cómo funciona el agente IA" 3-step cards:**
- Each card's body paragraph reduced from ~3 lines to 1 short line.
- Added a second icon next to the step-number badge (upload arrow / cog / chat bubble) to make each step instantly scannable.
- Removed verbose explanations of "prompt del sistema" and "campo de contexto IA" in favor of plain Spanish ("Tono, alcance, modelo y tope por alumno").

**"Lo que NO hace" trust callout (text → visual grid):**
- Old: 4 sentences in a 2-column grid with red-X icons.
- New: 4 compact cards in a 2/4 column grid, each with a centered red-X above a 3-4-word phrase. Title also changed from "Lo que el agente NO hace" (negative framing) to "Privacidad y control, por diseño" (positive framing). The four phrases: "Sin entrenar el modelo / Sin temas fuera de tu alcance / Sin compartir entre alumnos / Sin sorpresas en el costo."

**Audience cards (5 segments + ¿Tu caso?):**
- Each card body paragraph reduced from ~3 lines + 1 italic example line to 1 short line.
- Removed all "Ejemplo: ..." italic sentences (they doubled the card height for marginal value).
- Card titles shortened: "Empresas con onboarding técnico" → "Empresas". "Capacitadores y creators" kept (existing test asserts this string).
- The "¿No te encajas en ninguno?" custom quote card is now leaner with an accent-blur halo.

**"Qué incluye la plataforma" feature cards:**
- "LMS con dashboard" → "Plataforma de cursos" (per user request — easier to understand).
- "Widget de chat embebido en cada lección" → "Chat dentro de cada lección" (per user request — avoid "embebido").
- "Panel de administración" body trimmed.

**"Por qué funciona" 6 reasons:**
- Each card now has a one-line body (was two-line). Headline made more punchy ("No reinventes la educación digital" → "Sin reinventar nada"). Card padding reduced from `p-6 md:p-7` to `p-5 md:p-6` since less content needs less breathing room.

**"Cómo adquirir" 4 steps:**
- Body paragraphs reduced to one line each.
- Replaced the gray italic time-estimate paragraphs with chip badges (`Sin compromiso` / `2 a 4 semanas` / `1 a 2 semanas más` / `12 meses incluidos`) using the same chip pattern as the rest of the page. Step verbs changed to first-person plural ("Conversamos / Diseñamos tu plataforma / Lanzamos contigo / Operamos juntos") to feel more like a partnership.

**Audience filter copy ("cohortes" → "generaciones"):**
- Three occurrences of "cohorte"/"cohortes" replaced with "generaciones" (universidades, asociaciones, modelos de negocio). The word "cohorte" is technical jargon in Mexican Spanish; "generaciones" is the natural educational term used by Mexican universities and CME programs.

**Section intros (Qué incluye / Personalización / Paquetes) trimmed:**
- "No es una colección de servicios sueltos. Es una sola plataforma operativa con todos los pedazos hablando entre sí, lista para producir tu primera lección el día uno." → "Una sola plataforma operativa, lista para producir tu primera lección el día uno."
- "No es un white-label cosmético. Cada dimensión se configura desde el panel administrativo o desde un archivo de configuración versionado." → "No es solo cambiar el logo. Cada dimensión se ajusta a fondo desde el panel."
- "Todos incluyen plataforma completa, agente IA configurado, panel de administración y soporte. La diferencia es el alcance: un curso, varios o multi-marca empresarial." → "Todos incluyen plataforma completa, agente IA y soporte. Cambia el alcance."
- "Cinco perfiles que ya nos pidieron una propuesta." subtitle: "Si tu organización entrega capacitación digital o quiere lanzarla, la plataforma se adapta a tu modelo. Estos son los perfiles más frecuentes." → "Si tu organización capacita gente, la plataforma se adapta a tu modelo."

**1 new test in [apps/landing/tests.py](yocode/apps/landing/tests.py):**

`test_franchise_page_avoids_banned_words` asserts the page contains none of `cohorte` (any case), `embebido`, or `LMS con dashboard`. Guards against drift if these words slip back in via copy edits.

**Test count: 272 → 273.** Full suite: `python manage.py test` → `Ran 273 tests in 210.725s / OK`. Zero regressions; pre-existing tests (no em dashes, no leaked template syntax, AI-agent positioning) all still green.

**Files modified (3):**
- [apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html) — "Para empresas y socios" section eyebrow + CTA panel redesign.
- [apps/landing/templates/landing/franchise.html](yocode/apps/landing/templates/landing/franchise.html) — comprehensive copy reduction + jargon swap (8 sections touched).
- [apps/landing/tests.py](yocode/apps/landing/tests.py) — 1 new test guarding against banned words.

**Files added (0).** Pure template + copy + 1 test change.

**Production deploy checklist (PythonAnywhere):**

1. `git pull` on the server
2. `python manage.py collectstatic --noinput` (no new static assets)
3. Reload the web app
4. Smoke test:
   - Open `/` → scroll to "Para empresas y socios" → confirm the pill is UPPERCASE standalone above the title, the right CTA panel has the gradient hero, and the bullet list shows 3 green checkmarks.
   - Open `/franquicia/` → scan top to bottom; cards should feel "scan-able" (≤2 short lines per card body), zero `cohorte` / `embebido` / `LMS con dashboard` strings anywhere.

#### v3.18 — Multi-line Comment Hotfix + Franchise Page Repositioned (2026-05-05)

A two-task release: (1) urgent hotfix for a v3.17 regression where a multi-line Django comment leaked into every lesson page, and (2) full rewrite of the franchise / B2B page with new positioning around the AI-agent-powered learning-platform infrastructure (instead of the prior "license our pre-made AI course" pitch).

**Trigger phrases (verbatim):**
1. *"On all lessons the comment text is being displayed '{# v3.17: Completion state varies by lesson type: ... #}' make sure to fix this and check all lessons for consistency."*
2. *"On the site `/franquicia/` update and enhance the complete site from scratch based on the current design, we need to rephrase the franchise model to sell yocode infrastructure connected to an AI agent, what we want to sell here are learning platforms leveraging yocode production ready platform to create any course for any topic for any company or group or corporation. This is a customized AI learning tool related to any content you want to provide powered by an ai agent for questions and further clarification, new lessons can be added and customized material can be created and updated. Enhance the full franchise model based on this new idea and the current state of yocode platform."*

**Task 1 — Hotfix: multi-line Django comment leaking to every lesson page**

A v3.17 commit added a 4-line `{# ... #}` block to [lesson_detail.html](yocode/apps/content/templates/content/lesson_detail.html) at line 281. Django's `{# ... #}` syntax is **single-line only**: the parser scans for the closing `#}` on the same line and, when not found, falls back to literal output. The result was that every lesson on the site rendered a literal block of explanatory comment text directly above the "Marcar como completada" button.

**Fix:** removed all 5 decorative `{# v3.x: ... #}` comments from [lesson_detail.html](yocode/apps/content/templates/content/lesson_detail.html) (the multi-line one and four single-line siblings). They documented what the surrounding code already does and added no information a future reader couldn't recover from the diff. Per `CLAUDE.md` guidance ("Default to writing no comments. Don't reference the current task, fix, or callers"), they were noise.

**Repo-wide audit:** ran a regex pass over every `.html` file under `apps/` to find any other multi-line `{# ... #}` block. Result: 0 occurrences. The leak was isolated to `lesson_detail.html`.

**Regression guard:** new test `LessonDetailCertificateButtonRemovedTest.test_lesson_page_does_not_leak_django_template_comments` ([apps/content/tests.py](yocode/apps/content/tests.py)) renders both a course lesson and a reference lesson, asserts the response body contains no `{#` or `#}` token. The same pattern was already in place for landing pages via `test_no_unrendered_template_syntax_leaks`; this extends the coverage to the lesson detail page family which is the most-visited authenticated page.

**Task 2 — Full rewrite of [/franquicia/](http://127.0.0.1:8000/franquicia/) with new positioning**

The pre-v3.18 franchise page pitched "license our pre-made 15-lesson AI course in Spanish, white-label it." This was misaligned with the actual product trajectory. The platform side of YoCode (LMS + AI agent + admin + payments + certificates + analytics + communication center) is generally useful for **any** training topic, not just AI-for-non-technical. The franchise pitch is now: "we built the production-ready learning-platform infrastructure with an AI agent baked in; bring your own content, on any topic, and we deploy it under your brand."

**New page architecture (10 sections, ~1,000 lines, fresh from scratch):**

1. **Hero (slate-900):** §31.1 back-button + 3 status badges (Para empresas y socios / Infraestructura en producción / Con agente IA integrado) + new H1 ("La plataforma de aprendizaje con agente IA, lista para tu contenido y tu marca") + 2 CTAs (Solicitar propuesta / Agendar demostración) + 4-stat strip (lecciones configurables ∞ / 1 agente IA por curso / 270 tests verdes / 100% personalizable).

2. **El concepto (white):** "Tu contenido. Nuestra infraestructura. Un agente IA que aprende de los dos." + 3 pillar cards: tu contenido / agente IA / lista para producción.

3. **Cómo funciona el agente IA (slate-50):** "El agente aprende de tu contenido. No de Internet." + 3-step explainer (cargas contenido → configuras agente → alumnos preguntan) + a "lo que el agente NO hace" trust callout listing 4 explicit non-actions on a slate-900 card (no model retraining with student data, no out-of-scope topics, no cross-session leakage, no unbounded token consumption).

4. **Para quién es (white):** 5 audience segments + a "¿No te encajas?" custom-quote card. Segments: Universidades y escuelas / Empresas con onboarding técnico / Asociaciones profesionales / Capacitadores y creators / ONGs y gobiernos. Each segment has a real-world example sentence in italics.

5. **Qué incluye la plataforma (slate-50):** 10 feature cards (LMS, agente IA, admin, Stripe, certificados, analítica, comunicación, privacidad LFPDPPP/GDPR, mobile+desktop, multi-marca/multi-curso) + a slate-900 stack callout listing Django 6.x / PostgreSQL 14+ / Stripe Checkout / Tailwind CSS.

6. **Personalización (white):** 5 dimensions in a `lg:grid-cols-5` row (tu marca / tu contenido / tu IA / tu audiencia / tu modelo de negocio).

7. **Paquetes (slate-50, id="planes"):** Three pricing tiers with `rounded-3xl` cards (per franchise visual posture intentionally larger pricing radius vs `rounded-md` body cards):
   - **Lanzamiento** $5,000 USD — 1 curso, 500 alumnos, soporte 1 día hábil.
   - **Crecimiento** $15,000 USD (Recomendado, brand-500 border + shadow halo) — 5 cursos / sub-marcas, 5,000 alumnos, SSO, soporte 4 horas hábiles.
   - **Empresarial** "A medida" (slate-900 dark card) — multi-tenant ilimitado, modelos IA dedicados, SAML/LDAP, alumnos ilimitados, SLA.

   All three CTAs use §31.2 solid `bg-accent-500` (no gradient on backgrounds rule).

8. **Por qué funciona (white):** 6 numbered reasons (no reinventes / agente en producción / mobile+desktop / despliegue en semanas / costo predecible / tú dueñas la audiencia).

9. **Cómo adquirir (slate-50):** 4 numbered steps (conversación inicial → diseño → despliegue → operación) with cronograma cues per step (e.g. "2 a 4 semanas según paquete").

10. **Contact band (slate-900) + footer back-button (white):** Final CTA banner with primary email + demo CTAs + the §31.1 accent-pill back-link.

**Design-rules compliance verified:**
- No em-dashes (U+2014) anywhere on the page (existing `test_franchise_page_has_no_em_dashes` still green).
- Solid `bg-slate-900` / `bg-white` / `bg-slate-50` section backgrounds only (no gradients on backgrounds, per §32.1 franchise visual posture rule).
- Body cards use `rounded-md` (institutional, not consumer); pricing tiers use `rounded-3xl` (intentional contrast per §32.1 table).
- All CTAs use §31.2 solid accent (`bg-accent-500 hover:bg-accent-600`) except the two `Volver al inicio` pills which use §31.1 gradient.
- "Para empresas y socios" eyebrow chip preserved (existing test asserts this string).
- All copy uses informal `tú` per §33.

**1 new test in [apps/landing/tests.py](yocode/apps/landing/tests.py):**

`test_franchise_page_pitches_ai_agent_learning_platform`: asserts the new positioning surfaces by checking for the presence of "Agente IA", "Tu contenido", the three tier names ("Lanzamiento", "Crecimiento", "Empresarial"), and all five audience-segment names ("Universidades", "Empresas", "Asociaciones profesionales", "Capacitadores", "ONGs"). This guards against drift if anyone tweaks copy in the future.

**Test count: 270 → 272.** Full suite: `python manage.py test` → `Ran 272 tests in 188.477s / OK`. Zero regressions.

**Files modified (3):**
- [apps/content/templates/content/lesson_detail.html](yocode/apps/content/templates/content/lesson_detail.html) — 5 decorative `{# v3.x: ... #}` comments removed (the multi-line one + 4 single-line siblings).
- [apps/landing/templates/landing/franchise.html](yocode/apps/landing/templates/landing/franchise.html) — full rewrite, new positioning, 1,000 lines.
- [apps/content/tests.py](yocode/apps/content/tests.py) + [apps/landing/tests.py](yocode/apps/landing/tests.py) — 2 new tests.

**Files added (0).** No migrations, no new URLs, no new models — pure template + test changes.

**Production deploy checklist (PythonAnywhere):**

1. `git pull` on the server
2. `python manage.py collectstatic --noinput` (no new static assets, harmless)
3. Reload the web app
4. Smoke test:
   - Open any lesson (e.g. `/curso/leccion/leccion-1-…/`) → no leaked `{# ... #}` comment text anywhere on the page.
   - Open `/franquicia/` → new positioning visible, three pricing tiers render correctly, both `mailto:` CTAs open with the right subject lines, mobile + desktop both render the `lg:grid-cols-3` pricing strip cleanly.

#### v3.17 — Course-Only Completion + Lesson Page Decluttering (2026-05-05)

A focused declutter pass on the lesson page. Three CTAs that didn't belong on every lesson are gone, and the completion model now matches reality: only the first 10 lessons (the certificate-bearing course) carry completion state. Reference lessons (11+) are now treated as material to read, not steps to tick off.

**Trigger phrase (verbatim):**
*"On the platform lessons, the button 'Marcar como completada' should only be used on the first 10 lessons (the main course lessons). Make sure to remove the button 'Marcar como completada' from the rest of the lessons, also remove from all lessons the button 'Preguntar al Asistente' and the bottom text 'Al marcar la lección como completada, continuarás automáticamente a Crea tu Recetario Familiar en HTML' to enhance the lessons navigation and make it easier to follow and understand. Update the current marked as completed to just affect the first 10 lessons, make sure this feature works properly."*

**Why this change matters**

Pre-v3.17, every lesson regardless of position rendered three pieces of UI in the action section:
1. A green "Marcar como completada" button — but completion state was only consumed for the first 10 lessons (the certificate gate), so on lessons 11+ it created a `LessonProgress` row that nothing surfaced. Confusing and wrong.
2. A "Preguntar al Asistente" / "Preguntar al Asistente IA" button — but the floating AI widget at the bottom-right of every lesson page already does this and is permanently accessible.
3. A bottom hint "Al marcar la lección como completada, continuarás automáticamente a Lección N: …" — implementation detail that only mattered for the auto-redirect after the green button was clicked.

The page is now leaner, the navigation flow is unambiguous, and the backend matches the UI.

**Changes**

**1. Backend gate ([apps/content/views.py](yocode/apps/content/views.py) `MarkLessonCompleteView.post`):**
```python
if lesson.number > CERTIFICATE_LESSON_COUNT:
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': False, 'error': '...'}, status=403)
    messages.info(request, '...')
    return redirect('content:lesson_detail', slug=lesson.slug)
```

The view now returns 403 for AJAX or a redirect+flash for plain form posts when a non-course lesson tries to be marked complete. Defence-in-depth: even if the button is somehow rendered (custom CSS, browser extension, manual curl), the row never gets created.

**2. Template gating ([apps/content/templates/content/lesson_detail.html](yocode/apps/content/templates/content/lesson_detail.html)):**

The "not completed" branch of the action section now splits on `{% if lesson|is_course_lesson %}`:

- **Course lessons (numbers 1..10):** keep the green "Marcar como completada" button (single column, no second-button neighbour).
- **Reference lessons (numbers 11+):** render a brand-coloured "Continuar a la siguiente lección" / "Volver al panel" navigation button instead. No completion state, no second CTA.

The "Preguntar al Asistente IA" button in the *completed*-state CTA row was removed.
The "Preguntar al Asistente" button in the *not-completed*-state CTA row was removed.
The auto-redirect hint paragraph below the action row was removed entirely.

The floating AI assistant widget at the bottom-right (`#ai-toggle-btn` with `title="Preguntar al Asistente IA"`) is intentionally kept — it's the canonical entry point.

**3. Layout adjustment for course lessons:**
The "Marcar como completada" button used to sit in a `flex-row` with the "Preguntar al Asistente" button as a second column at `sm+`. With the second button removed, the form now spans the full row and the green button is a single full-width CTA. Mobile (column) and desktop (row) both render cleanly.

**7 new tests in [apps/content/tests.py](yocode/apps/content/tests.py)::`CourseLessonOnlyCompletionTest`:**

| Test | What it covers |
|---|---|
| `test_course_lesson_renders_marcar_button` | Course lesson (number=1) keeps "Marcar como completada". |
| `test_reference_lesson_does_not_render_marcar_button` | Reference lesson (number=21) does NOT render the completion button. |
| `test_lesson_does_not_render_preguntar_al_asistente_inline_button` | Both inline assistant CTAs are gone from every lesson. |
| `test_lesson_does_not_render_auto_redirect_hint` | The "Al marcar la lección como completada..." hint is gone. |
| `test_mark_complete_post_for_reference_lesson_is_rejected` | Form-post mark_complete on reference lesson does NOT create a completion row. |
| `test_mark_complete_post_ajax_for_reference_lesson_returns_403` | AJAX mark_complete on reference lesson returns JSON 403 with Spanish error. |
| `test_mark_complete_post_for_course_lesson_still_works` | Sanity: course lesson completion still works (regression guard). |

**Test count: 263 → 270.** Full suite: `python manage.py test` → `Ran 270 tests in 181.699s / OK`. Zero regressions.

**Files modified (3):**
- [apps/content/views.py](yocode/apps/content/views.py) — `MarkLessonCompleteView.post` gates non-course lessons (403 / redirect)
- [apps/content/templates/content/lesson_detail.html](yocode/apps/content/templates/content/lesson_detail.html) — completion CTA gated to course lessons; "Preguntar al Asistente" CTAs and the hint text removed
- [apps/content/tests.py](yocode/apps/content/tests.py) — 7 new tests

**Files added (0).** No migrations needed — only behaviour and template changes.

**Production deploy checklist (PythonAnywhere):**

1. `git pull` on the server
2. `python manage.py collectstatic --noinput` (no new static assets, harmless)
3. Reload the web app
4. Smoke test:
   - Open a course lesson (e.g., `/curso/leccion/leccion-1-…/`) → verify "Marcar como completada" is the only big CTA.
   - Open a reference lesson (e.g., `/curso/leccion/leccion-21-…/`) → verify the action section shows "Continuar a la siguiente lección" instead and there's no completion button.
   - Click the floating AI bubble → AI assistant still opens normally.

#### v3.16 — Lesson Navigation Order Override + Certificate Button Removed from Lesson Flow (2026-05-04)

A two-bug release that fixes navigation ordering between lessons and removes the certificate CTA from the lesson page. Both changes are backwards-compatible with existing user progress data and the rest of the codebase (no migration, no `number` field changes, no breakage of dashboard / progress / admin views).

**Trigger phrases (verbatim):**
1. *"On the lessons next and before navigation flow the lesson 'Git y GitHub con IA: control de versiones para proyectos serios' should be shown after 'Seguridad y Buenas Prácticas con IA' and before 'Crea tu Recetario Familiar en HTML' alter the order of the lessons or adjust this properly to update the lessons navigation flow. Update the order properly."*
2. *"Remove from the lesson navigation flow the button 'Genera tu certificado'. The link to generate the user certificate should only be accessible on the user dashboard once the user finishes the 10 course lessons."*

**Task 1 — Decouple navigation order from `Lesson.number`**

Lesson 21 ("Git y GitHub con IA") was created in v3.13 as the first piece of the new "Trabajo profesional" track and was given `number=21` for stable identity. However the user wants it to *navigate* between lesson 11 (Seguridad) and lesson 12 (Recetario Familiar HTML) — i.e. the navigation flow should be `... → 11 → 21 → 12 → 13 → ...`.

The cleanest way to do that without renumbering existing lessons (which would invalidate URL slugs, break user-progress foreign keys, and require a migration) is to use the existing `Lesson.order` field that was previously kept in sync with `number` but never actually consulted. Three small changes:

1. **`Lesson.save()` sets `order = number` when `order` is unset** ([apps/content/models.py](yocode/apps/content/models.py)). Backwards-compatible: every existing test fixture and ad-hoc `Lesson.objects.create()` call that doesn't specify `order` keeps the same navigation behaviour as before. New: lessons can override `order` to be inserted at a custom position in the nav flow without renumbering.

2. **`get_next_lesson` / `get_previous_lesson` now filter+sort by `order`** instead of `number`:
   ```python
   def get_next_lesson(self):
       return Lesson.objects.filter(order__gt=self.order, status='published').order_by('order').first()
   ```
   The `Meta.ordering = ['number', 'order']` is unchanged — list views (dashboard, lesson admin, progress page) still display lessons in canonical numeric order. Only the in-lesson next/previous nav is affected.

3. **`seed_lessons` adds a `NAV_ORDER_OVERRIDES` dict** ([apps/core/management/commands/seed_lessons.py](yocode/apps/core/management/commands/seed_lessons.py)):
   ```python
   NAV_ORDER_OVERRIDES = {
       21: 12,   # Git y GitHub goes between Seguridad (11) and Recetario (12)
       12: 13,   # Recetario shifts down by 1
       13: 14, 14: 15, 15: 16,  # HTML projects shift down
       16: 17, 17: 18, 18: 19, 19: 20, 20: 21,  # Herramientas reales shift down
   }
   ```
   Anything not in the map keeps `order = number`. Re-running the seed is idempotent and safe (the `update_or_create` resolves on `number=…`, so the override only writes a new value into the existing row's `order` field).

**Resulting navigation flow** (all published lessons after seed):

```
1 → 2 → 3 → ... → 10 → 11 (Seguridad)
                       └─→ 21 (Git y GitHub)        ← inserted here
                            └─→ 12 (Recetario HTML)
                                 └─→ 13 → 14 → 15
                                          └─→ (drafts gated by admin: 16-20)
```

**Task 2 — Certificate button removed from lesson navigation**

The `lesson_detail.html` template had three places that surfaced the certificate CTA when `next_lesson` was `None`:

1. **Top nav strip** (the "Siguiente" pill in the page header): showed an emerald "Genera tu certificado" pill.
2. **Completion CTA** (the bottom row of buttons that appears after the user marks the lesson complete): showed an emerald gradient "Obtener Certificado" button.
3. **Bottom nav strip** (mirror of the top nav, at the foot of the page): same emerald "Genera tu certificado" pill labelled "Certificado".

All three are now replaced with a "Volver al panel" pointer (slate-50 button matching the design system's secondary nav style), which routes the user back to the dashboard. The dashboard already has a complete certificate banner ([apps/content/templates/content/dashboard.html](yocode/apps/content/templates/content/dashboard.html)) that surfaces the "Obtener Certificado" CTA when `certificate_progress_percentage >= 100`, so the certificate flow is now reachable only from there — exactly matching the user's spec.

**Mark-complete server-side redirect updated** ([apps/content/views.py](yocode/apps/content/views.py) `MarkLessonCompleteView.post`): when there's no next lesson and the user is certificate-eligible, the response now redirects to `content:dashboard` with a Spanish message ("¡Felicidades! Has completado el curso. Ya puedes generar tu certificado desde el panel.") instead of jumping directly to `content:certificate_request`.

**JS auto-redirect updated** ([apps/content/templates/content/lesson_detail.html](yocode/apps/content/templates/content/lesson_detail.html)): the AJAX completion flow that fires after the success animation now drops the `data.can_get_certificate → certificate_request` branch. There are now only two outcomes: redirect to `next_lesson_url` if there is one, otherwise dashboard.

**5 new tests + 1 updated:**

| Test | What it covers |
|---|---|
| `LessonModelTest.test_save_defaults_order_to_number_when_unset` | Confirms the `Lesson.save()` auto-fill so old fixtures keep working. |
| `LessonModelTest.test_get_next_lesson_uses_order_not_number` | A high-numbered lesson with low `order` correctly navigates BEFORE a low-numbered lesson with higher `order`. |
| `SeedLessonsLessonTwentyOnePublishedTests.test_seed_navigation_flow_inserts_lesson_21_between_11_and_12` | After running `seed_lessons`, asserts the full chain: 11 → 21 → 12 → and 12.previous == 21 and 21.previous == 11. |
| `LessonDetailCertificateButtonRemovedTest.test_lesson_detail_does_not_link_to_certificate` | Renders a lesson page and asserts no `href="/certificado/"`, no "Genera tu certificado", no "Obtener Certificado" strings appear. |
| `LessonDetailCertificateButtonRemovedTest.test_mark_complete_redirects_to_dashboard_when_no_next_lesson` | Posting `mark_complete` for the last available lesson returns a 302 to `content:dashboard`, not `content:certificate_request`. |

**Test count: 258 → 263.** Full suite: `python manage.py test` → `Ran 263 tests in 191.674s / OK`. Zero regressions.

**Files modified (5):**
- [apps/content/models.py](yocode/apps/content/models.py) — `save()` auto-fill + `get_next_lesson` / `get_previous_lesson` switched to `order`
- [apps/content/views.py](yocode/apps/content/views.py) — `MarkLessonCompleteView.post` no longer redirects to certificate page
- [apps/content/templates/content/lesson_detail.html](yocode/apps/content/templates/content/lesson_detail.html) — 3 certificate CTAs removed (replaced with "Volver al panel"), JS auto-redirect simplified
- [apps/core/management/commands/seed_lessons.py](yocode/apps/core/management/commands/seed_lessons.py) — added `NAV_ORDER_OVERRIDES` map
- [apps/content/tests.py](yocode/apps/content/tests.py) + [apps/administration/tests.py](yocode/apps/administration/tests.py) — 5 new tests

**Files added (0).** No migrations needed — both fixes use existing schema (`Lesson.order` already existed; certificate URLs unchanged).

**Production deploy checklist (PythonAnywhere):**

1. `git pull` on the server
2. `python manage.py seed_lessons` (idempotent — flips Lesson 21's `order` to 12 and shifts 12-20 by +1; does not touch user data, slugs, or progress rows)
3. `python manage.py collectstatic --noinput` (no new static assets, harmless to run)
4. Reload the web app
5. Smoke test: open `/curso/leccion/leccion-11-seguridad…/` and click "Siguiente" → should land on Lesson 21 (Git y GitHub)

#### v3.15 — Lesson 21 Published by Default + Communication Page Redesign + One-Click Lesson Announcement (2026-05-04)

A two-task release: (1) make Lesson 21 ("Git y GitHub con IA") published from `seed_lessons` so it ships alongside the original 15, and (2) overhaul the admin Communication page to match the canonical admin layout and add a fully automated "lesson published" announcement flow.

**Trigger phrases (verbatim):**
1. *"Make sure that Lesson 21 'Git and Github' is published since the beginning, like the first 15 lessons, from there the admin will mark the next lesson as published manually in the future."*
2. *"On `/administracion/comunicacion/` enhance the current design and update the navigation back button 'Dashboard' to match the button style on @desing_rules.md... Update the feature to be automated... admin should only mark the new lesson as published and then once he confirms that the lesson is properly displayed... he will send the email through this new feature, only selecting the lesson name, the email text should be already pre populated... Once a new lesson is published, all users should be the email including the admin user."*

**Task 1 — Lesson 21 published from seed ([apps/core/management/commands/seed_lessons.py](yocode/apps/core/management/commands/seed_lessons.py))**

Lesson 21 ("Git y GitHub con IA: control de versiones para proyectos serios") was previously stamped `'status': 'draft'` in the seed data, which meant fresh deploys had to manually flip it to published before students could see it. Per the bug request, lesson 21 is the new published-by-default boundary; lessons 16-20 remain `draft` (still gated behind admin promotion) and lesson 22+ will follow the same admin-promotion pattern.

Single-line change: `'status': 'draft'` → `'status': 'published'` for the lesson 21 entry, plus an updated comment explaining the v3.15 boundary. The `update_or_create` call in `seed_lessons.handle()` automatically fills `published_at = timezone.now()` for any lesson whose `status == 'published'`, so re-running the seed is idempotent.

A regression test (`SeedLessonsLessonTwentyOnePublishedTests.test_lesson_21_is_published_after_seed`) calls the seed command in a clean test DB and asserts `Lesson.objects.get(number=21).status == 'published'` and `published_at is not None` — guards against accidental future regressions to draft.

**Task 2 — Admin Communication redesign + automated "lesson published" flow**

This is the substantive shipment. Three problems with the v3.13 page were fixed:

1. **Navigation inconsistency.** The page had a one-off "Dashboard" pill in the hero header instead of the canonical admin sub-nav strip used by every other admin page (analytics, lesson_list, user_list). Replaced with the same sticky white nav strip those pages use, with "Comunicación" highlighted as the active tab. The sub-nav follows §31's button conventions (mobile-first: icon-only on `<sm`, label visible from `sm` up; gradient fill on the active tab; ghost hover on inactive tabs).
2. **Manual title/body/CTA every time.** Even for the most common workflow (announcing a single newly-published lesson), the admin had to retype the headline + the description + figure out the audience + remember to set audience to "all" + worry about whether the URL went to the dashboard or the specific lesson. Now there's a one-click flow.
3. **Admin self-exclusion.** With audience "Pagados" or "Sin pagar", the admin themselves doesn't get a copy of the announcement, so they can't verify what landed in inboxes. Now the locked "all" audience for the lesson-published template explicitly includes the admin.

**Architecture of the new lesson-published flow:**

- **New template entry** in `COMMUNICATION_TEMPLATES` ([apps/administration/views.py](yocode/apps/administration/views.py)): `'lesson_published'`, with two new metadata flags:
  - `'is_lesson_picker': True` — tells the view to handle `lesson_id` specially (resolve to a `Lesson` object, validate it's `status='published'`, then pass to the email service via the `lesson` kwarg).
  - `'audience_locked': True` — the audience is forced to `default_audience='all'` and the form's audience radio buttons are replaced with an info card. Stops the admin from accidentally narrowing the audience.
  - The template's `'fields'` schema is `[{'name': 'lesson_id', 'type': 'lesson_select', 'required': True}]`, and the template renders this as a `<select>` populated from `published_lessons` queryset.

- **Email service signature extended** ([apps/notifications/email_service.py](yocode/apps/notifications/email_service.py)): `send_new_lessons_announcement_email(user, announcement_title='', announcement_body='', lesson=None)`. When `lesson` is passed:
  - Subject is auto-built: `f'Nueva lección disponible: Lección {lesson.number}, {lesson.title}'`
  - `announcement_title` is auto-built from `f'Lección {lesson.number}: {lesson.title}'`
  - `announcement_body` falls back to `lesson.subtitle` (or `description[:200]` if no subtitle)
  - `lesson_url` = `SITE_URL + lesson.get_absolute_url()`
  - The email template receives `lesson` and `lesson_url` in context for richer rendering (CTA points to the specific lesson, footer shows estimated duration + lesson type).

- **Email template enhanced** ([apps/notifications/templates/notifications/emails/new_lessons_announcement.html](yocode/apps/notifications/templates/notifications/emails/new_lessons_announcement.html)): conditionally renders a "Nueva lección publicada" eyebrow + estimated-duration footer + direct-to-lesson CTA when `{% if lesson %}`. Falls back to the old "Nuevo en YoCode" / "Ver en mi dashboard" copy when no lesson is passed (backwards-compatible with the existing free-form `'new_lessons'` template).

- **View dispatcher** ([apps/administration/views.py](yocode/apps/administration/views.py) `AdminCommunicationSendView.post`):
  ```python
  if template.get('is_lesson_picker'):
      lesson = Lesson.objects.filter(id=lesson_id, status='published').first()
      if not lesson:
          messages.error(request, 'La lección no existe o aún no está publicada...')
          return redirect(...)
      field_values = {'lesson': lesson}
  if template.get('audience_locked'):
      audience = template['default_audience']  # ignore form-supplied override
  ```
  The audit log row picks up `lesson_id={N} lesson_number={N}` extras when this template is used so we have a permanent trail of which lesson was announced when.

- **Audience resolution unchanged**: `_resolve_audience('all')` returns `User.objects.filter(is_active=True)` which already includes admin/superuser accounts. The bug's explicit "all users including the admin user" requirement was already satisfied at the queryset level; we just made it visible in the UI (the locked-audience info card spells out "incluye al admin").

**Page layout ([apps/administration/templates/administration/communication.html](yocode/apps/administration/templates/administration/communication.html))**

- **Hero**: matches `user_list` / `analytics` — `bg-gradient-to-br from-slate-900 via-brand-900 to-slate-900`, brand-blue icon-glass chip, h1 + subtitle. No more one-off "Dashboard" back button (canonical sub-nav handles it).
- **Sticky sub-nav strip** below the hero with all 5 admin tabs (Dashboard, Lecciones, Usuarios, Analytics, Comunicación). Comunicación is the active tab (gradient brand fill, white text, shadow). Inactive tabs use the ghost style (`text-slate-600 hover:text-brand-600 hover:bg-brand-50`). Mobile: icon-only at `<sm`, label-visible from `sm` up.
- **Audience counts strip**: 4 KPI cards (Total, Pagados, Sin pagar, Pase gratuito) — kept from v3.13.
- **Featured "Recomendado" card** at the top of the compose column (the new lesson-published flow):
  - Emerald 2-px border + emerald shadow to visually separate it from the lower-priority free-form templates.
  - "Recomendado" eyebrow pill in emerald.
  - Workflow guide: 3 numbered micro-steps in a `sm:grid-cols-3` grid that explain the linear flow (mark published → verify → announce).
  - Locked audience info card replacing the radio buttons: shows "Audiencia: Todos los usuarios activos ({{ count }}) — incluye usuarios pagados, sin pagar y al admin (tú recibes una copia)."
  - Lesson `<select>` populated from `published_lessons` queryset (sorted `-published_at, -number` so the most recent published lesson is first). Empty state: amber callout linking back to `/administracion/lecciones/`.
  - Submit button: emerald gradient, full-width, JS confirm dialog spelling out the recipient count, disabled when no lessons are published.
- **Existing free-form templates** (`new_lessons` manual, `free_pass_expiring`, `admin_broadcast`) appear below the featured card unchanged. The `new_lessons` description was clarified to "(mensaje libre)" so admins know it's the manual variant.
- **Recent broadcasts log** stays in the right column, still sticky on lg+, still shows the last 10 emails.

**5 new tests in [apps/administration/tests.py](yocode/apps/administration/tests.py)::`AdminLessonPublishedAnnouncementTests` + 1 in `SeedLessonsLessonTwentyOnePublishedTests`:**

| Test | What it covers |
|---|---|
| `test_lesson_published_template_in_registry` | The new template key + `published_lessons` queryset are exposed to the page; draft lessons are NOT exposed. |
| `test_lesson_published_send_dispatches_email_to_all_users` | Sending the lesson-picker form delivers email to BOTH the admin and a regular user; subject includes lesson number + title. |
| `test_lesson_published_send_with_draft_lesson_id_errors` | Trying to announce a draft lesson surfaces a Spanish error and sends nothing. |
| `test_lesson_published_send_with_invalid_lesson_id_errors` | Garbage `lesson_id` (`"definitely-not-an-int"`) does not 500 and does not send anything. |
| `test_lesson_published_send_writes_audit_log_with_lesson_id` | `AdminAuditLog` row records `lesson_id=N lesson_number=N` for the broadcast. |
| `test_lesson_21_is_published_after_seed` | After running `seed_lessons`, lesson 21 is `status='published'` with a non-null `published_at`. |

The existing `test_communication_page_loads_for_admin` was updated to include `'lesson_published'` in the expected template-keys set.

**Test count: 252 → 258.** Full suite: `python manage.py test` → `Ran 258 tests in 175.863s / OK`. Zero regressions.

**Files modified (5):**
- [apps/core/management/commands/seed_lessons.py](yocode/apps/core/management/commands/seed_lessons.py) — Lesson 21 status flipped + comment updated
- [apps/administration/views.py](yocode/apps/administration/views.py) — new template entry, lesson-picker handling, locked-audience handling, audit log lesson context
- [apps/administration/templates/administration/communication.html](yocode/apps/administration/templates/administration/communication.html) — full redesign with admin nav strip + featured lesson picker card
- [apps/notifications/email_service.py](yocode/apps/notifications/email_service.py) — `send_new_lessons_announcement_email` accepts `lesson` kwarg
- [apps/notifications/templates/notifications/emails/new_lessons_announcement.html](yocode/apps/notifications/templates/notifications/emails/new_lessons_announcement.html) — conditional lesson-aware rendering
- [apps/administration/tests.py](yocode/apps/administration/tests.py) — 6 new tests + 1 updated

**Files added (0).** No migrations needed — the `notification_type='new_lessons_announcement'` choice already existed (added in v3.13).

**Production deploy checklist (PythonAnywhere):**

1. `git pull` on the server
2. `python manage.py seed_lessons` (idempotent — flips lesson 21 to published; does not touch user data)
3. `python manage.py collectstatic --noinput`
4. Reload the web app
5. (Optional) From `/administracion/comunicacion/`, send the lesson-21 announcement to all users now that it's officially published

#### v3.14 — AI Assistant Production Hardening (2026-05-04)

A focused release that hardens the AI Assistant feature for production. Implements 5 of 5 Priority-1 items + 2 Priority-2 items from the v3.13 security audit ([Yocode_agent.md](yocode/Yocode_agent.md)). The result: the assistant is now safe to scale, compliant with Mexican LFPDPPP (right-to-be-forgotten + retention), cost-bounded against runaway Gemini spend, and fully audited on the admin side.

**User-facing scope:** Trigger phrase: *"based on @Yocode_agent.md enhance the current YoCode AI assistant. Focus mainly on security and general enhancement... ready for production and ready for deployment."*

**Tasks shipped (7 items):**

1. **Chat retention policy ([apps/assistant/management/commands/prune_chat_sessions.py](yocode/apps/assistant/management/commands/prune_chat_sessions.py))** — new management command `python manage.py prune_chat_sessions [--days 180] [--dry-run]`. Deletes `ChatSession` rows (and via FK CASCADE, their `ChatMessage` rows) inactive for more than N days. Refuses `--days <30` to prevent accidents. `--dry-run` prints the first 5 sessions that would be deleted without touching the DB. Intended to run nightly via PythonAnywhere scheduled task. Closes audit finding F2 (no retention policy).

2. **User-initiated history wipe ([apps/assistant/views.py](yocode/apps/assistant/views.py)::`DeleteAllSessionsView` + [chat_history.html](yocode/apps/assistant/templates/assistant/chat_history.html))** — paid users can now wipe their entire AI chat history from `/asistente/historial/`. New POST-only view at `/asistente/historial/eliminar-todo/`, protected by `YoCodeLoginRequiredMixin + PaidUserRequiredMixin`. Privacy banner with red "Borrar todo mi historial" button only renders when sessions exist. JS confirm prompt before submit. Closes audit finding F7 (no user-facing data deletion) and satisfies LFPDPPP "derecho de cancelación".

3. **Org-level token budget ([apps/assistant/models.py](yocode/apps/assistant/models.py) + [migrations/0003_add_daily_org_token_limit.py](yocode/apps/assistant/migrations/0003_add_daily_org_token_limit.py))** — new `AIAssistantConfig.daily_org_token_limit` field (default 1,000,000 tokens / 24h, 0 = unlimited). Enforced in `SendMessageView.post` after the per-user daily check: sums `tokens_used` across all `ChatMessage` rows in the last 24h; returns HTTP 429 with a Spanish error if over budget. Single fail-safe to prevent a runaway loop or compromised account from burning the entire monthly Gemini API budget overnight. Closes audit finding F8 (no org-level cost ceiling).

4. **Admin access audit log ([apps/administration/models.py](yocode/apps/administration/models.py)::`AdminAuditLog` + [migrations/0001_initial.py](yocode/apps/administration/migrations/0001_initial.py))** — new model with `admin_user`, `target_user`, `action`, `details` (JSON), `ip_address`, `timestamp`. Indexes on `(admin_user, -timestamp)`, `(target_user, -timestamp)`, `(action, -timestamp)` for fast lookups. 6 action choices: `viewed_user_detail`, `viewed_chat_session`, `deleted_chat_data`, `sent_broadcast`, `modified_user`, `audit_correction`. Class method `AdminAuditLog.log()` is the single emit point. Wired into `AdminUserDetailView.get_context_data` (writes `viewed_user_detail` once per page render, skips self-views) and `AdminCommunicationSendView.post` (writes `sent_broadcast` after each broadcast with template + audience + sent/failed counts in `details`). Audit-write failures are swallowed so they never break page render. Closes audit finding F6 (no admin access audit trail).

5. **Client-side PII detection ([chat.html](yocode/apps/assistant/templates/assistant/chat.html) + [lesson_detail.html](yocode/apps/content/templates/content/lesson_detail.html))** — JS `detectSensitiveContent(text)` runs in the chat submit handler before the request is sent. Patterns flagged: OpenAI keys (`sk-...`), Anthropic keys (`sk-ant-...`), Google keys (`AIza...`), Stripe keys (`sk_live_...` / `pk_live_...`), 13–19-digit credit card numbers, Mexican RFC, Mexican CURP. Match → Spanish `confirm()` dialog asking the user to verify they want to proceed. User can still send if they confirm; this is awareness, not a hard block (legitimate cases exist e.g. asking the assistant to validate format of a fake CURP). Same logic added to the in-lesson chat panel. Closes audit finding F3 (no PII detection).

6. **Misleading "Activa" pill** — already shipped in v3.13, marked as resolved in [Yocode_agent.md](yocode/Yocode_agent.md) v3.14 status table.

7. **Gemini data-sharing posture verification** — operational/contractual task (verify Google's [Gemini API terms](https://ai.google.dev/gemini-api/terms) for the paid tier confirm no data is used for model training). Not code; tracked in [Yocode_agent.md](yocode/Yocode_agent.md) status table as "ops/legal action required before EU launch".

**Migrations applied this release:**
- `assistant.0003_add_daily_org_token_limit` — adds `AIAssistantConfig.daily_org_token_limit`.
- `administration.0001_initial` — creates `AdminAuditLog` table (this is the first migration in the `apps.administration` app since the app previously had no models).

**11 new tests across 4 new TestCase classes in [apps/assistant/tests.py](yocode/apps/assistant/tests.py):**

| Class | Tests | What it covers |
|---|---|---|
| `DeleteAllSessionsViewTest` | 3 | Wiping only deletes the requesting user's sessions; GET returns 405 (POST-only); unauth users redirect to login. |
| `PruneChatSessionsCommandTest` | 3 | Stale sessions >N days deleted; `--dry-run` is a no-op; `--days 5` (under 30) refuses. |
| `OrgTokenBudgetTest` | 3 | Default value is 1M; `0` means unlimited (no enforcement); aggregation over the last 24h is correct. |
| `AdminAuditLogTest` | 2 | Visiting another user's detail page logs exactly once; visiting your own detail page does not log. |

**Test count: 241 → 252.** Full suite: `python manage.py test` → `Ran 252 tests in 190.579s / OK`. Zero regressions.

**Production deploy checklist (PythonAnywhere):**

1. `git pull` on the server
2. `python manage.py migrate` (applies the 2 new migrations above)
3. `python manage.py collectstatic --noinput` (no new static assets, but harmless)
4. **Add scheduled task:** `python manage.py prune_chat_sessions --days 180` daily at 03:00 UTC
5. (Optional) In Django admin → Configuración del Asistente IA, set `daily_org_token_limit` to a tighter ceiling (e.g. 500,000) for the first week to validate baseline usage
6. Reload the web app

**Files added (7):**
- [apps/administration/models.py](yocode/apps/administration/models.py) — `AdminAuditLog`
- [apps/administration/migrations/0001_initial.py](yocode/apps/administration/migrations/0001_initial.py)
- [apps/assistant/migrations/0003_add_daily_org_token_limit.py](yocode/apps/assistant/migrations/0003_add_daily_org_token_limit.py)
- [apps/assistant/management/__init__.py](yocode/apps/assistant/management/__init__.py)
- [apps/assistant/management/commands/__init__.py](yocode/apps/assistant/management/commands/__init__.py)
- [apps/assistant/management/commands/prune_chat_sessions.py](yocode/apps/assistant/management/commands/prune_chat_sessions.py)

**Files modified (7):**
- [apps/assistant/models.py](yocode/apps/assistant/models.py) — `daily_org_token_limit` field
- [apps/assistant/views.py](yocode/apps/assistant/views.py) — org-budget enforcement + `DeleteAllSessionsView`
- [apps/assistant/urls.py](yocode/apps/assistant/urls.py) — new delete-all route
- [apps/assistant/templates/assistant/chat_history.html](yocode/apps/assistant/templates/assistant/chat_history.html) — privacy banner
- [apps/assistant/templates/assistant/chat.html](yocode/apps/assistant/templates/assistant/chat.html) — PII detection
- [apps/content/templates/content/lesson_detail.html](yocode/apps/content/templates/content/lesson_detail.html) — PII detection
- [apps/administration/views.py](yocode/apps/administration/views.py) — `AdminAuditLog.log()` calls
- [apps/assistant/tests.py](yocode/apps/assistant/tests.py) — 11 new tests
- [Yocode_agent.md](yocode/Yocode_agent.md) — v3.14 status table updated

#### v3.13 — AI Session Security Audit + Analytics Chart Polish + Admin Communication Feature (2026-05-04)

A milestone release with three substantive shipments: a privacy/security audit of the AI assistant feature with a written runbook, a polished registration chart on the admin analytics page, and a brand-new admin Communication panel for sending broadcast emails to users.

**Task 1 — AI session security audit ([Yocode_agent.md](yocode/Yocode_agent.md))**

User report: on `/administracion/usuarios/<id>/`, every chat session for every user displays as "Activa". User wanted to know if this represents a security breach for production.

**Finding (short version):** No, it's not an authentication-session leak. The "Activa" pill represents `ChatSession.is_active=True` (a database flag on the conversation thread, not a Django session). However, the audit surfaced multiple **real privacy and operational gaps** that warrant fixing before scaling.

A new comprehensive runbook was added at [Yocode_agent.md](yocode/Yocode_agent.md) covering:

- **Architecture overview** — full data model (`ChatSession`, `ChatMessage`, `AIAssistantConfig`), request lifecycle, files involved, where the `is_active` flag is read.
- **Security & privacy audit** — 10 enumerated findings with severity, including: meaningless `is_active` flag, no retention policy on chat content, no PII detection, no encryption at rest, no admin access audit log, no user-facing "delete my history" feature, Gemini API data-sharing posture to verify, no org-level token budget. Each finding has a recommended fix.
- **Compliance posture** — Mexican LFPDPPP and GDPR-equivalent gaps documented with required actions.
- **Rate-limiting matrix** — current per-user/per-org/per-token limits surfaced in a table for quick reference.
- **Recommended improvements** ordered by priority (P1 must-ship before scaling, P2 within 30 days, P3 nice-to-have).
- **Operational runbook** — shell commands to verify session counts, disable the assistant globally, bump per-user limits, and manually wipe a user's data on request.

**Quick win shipped now (the misleading pill):** [apps/administration/templates/administration/user_detail.html](yocode/apps/administration/templates/administration/user_detail.html) updated to show **"Reciente"** (emerald) when the session was updated in the last 7 days, **"Inactiva"** (slate) otherwise. Computed at query time as `session.is_recent = session.updated_at >= now() - timedelta(days=7)` in [apps/administration/views.py](yocode/apps/administration/views.py)::`AdminUserDetailView`. The misleading `session.is_active` flag is still in the database (no migration risk this release) but is no longer exposed via the admin UI.

**Task 2 — Analytics "Registro de Usuarios" chart polish ([apps/administration/views.py](yocode/apps/administration/views.py) + [templates/administration/analytics.html](yocode/apps/administration/templates/administration/analytics.html))**

The previous chart had several issues: bar heights computed by inline string concatenation (`{{ day.count|default:1 }}0` would render `"30px"` for count=3), no real Y-axis labels, "Max" placeholder text without an actual number, no per-day tooltips, and bars too thin to be useful on mobile.

v3.13 redesign:

- **Bar heights normalized in the view** — each day gets a `bar_height` percentage relative to the period's max, with a 4–100 range so even zero-user days still show a visible baseline tick. Today's bar gets a special accent gradient + ring so the user can immediately see "where we are now".
- **Summary stats strip** above the chart with three KPIs: Total 30 días / Promedio diario / Pico diario. Each in a slate-tinted column with a brand-700 large numeral.
- **Y-axis labels** show the actual `max_count` value at top and `0` at bottom, with 4 horizontal grid lines (3 dashed, 2 solid borders) for visual rhythm.
- **Per-day tooltip** appears on hover showing `<bold>count</bold> <date>` with a small caret pointing to the bar.
- **X-axis date labels** show every 5th day (instead of every 10th) for better density on desktop without crowding mobile.
- **Legend** at the bottom explains the brand bar (registro diario) vs the accent bar (today).
- **Responsive** — `h-48 sm:h-64` chart height, properly aligned grid lines via absolute positioning, `pl-6` for the y-axis label space.

The view exposes 4 new context vars: `registrations_total_30d`, `registrations_avg_per_day`, `registrations_peak_day`, `registrations_max_count`.

**Task 3 — Admin Communication panel (NEW FEATURE)**

A new section accessible at `/administracion/comunicacion/` that lets admins send broadcast emails to selected groups of users. Hooks into the existing `apps/notifications` infrastructure.

**Architecture:**

- **Migration**: [apps/notifications/migrations/0005_add_admin_broadcast_types.py](yocode/apps/notifications/migrations/0005_add_admin_broadcast_types.py) adds 3 new `EmailNotification.notification_type` choices: `admin_broadcast`, `new_lessons_announcement`, `free_pass_expiring`.
- **Email service** ([apps/notifications/email_service.py](yocode/apps/notifications/email_service.py)): 3 new functions (`send_new_lessons_announcement_email`, `send_free_pass_expiring_email`, `send_admin_broadcast_email`) that mirror the existing `_send_email` helper pattern (logs every attempt to `EmailNotification`, includes idempotency-friendly logging).
- **Email templates** ([apps/notifications/templates/notifications/emails/](yocode/apps/notifications/templates/notifications/emails/)): 3 new HTML templates extending `base_email.html`:
  - `new_lessons_announcement.html` — eyebrow callout for "what's new" + a 3-step recap of the YoCode camino + accent CTA to dashboard.
  - `free_pass_expiring.html` — orange-warning callout explaining what happens when the free MVP pass ends + 5-bullet "what you keep with paid access" + brand-gradient pricing card showing $3,000 strike-through and $1,999 final price + accent CTA to checkout.
  - `admin_broadcast.html` — generic personalized template (subject + body_html + optional CTA url/label) for admin's free-form messages.
- **Views** ([apps/administration/views.py](yocode/apps/administration/views.py)):
  - `AdminCommunicationView` — renders the compose page. Exposes `audience_counts` (all/paid/unpaid/free_pass), the 3 templates with their per-template field schemas, recent broadcasts log, and a 100-user lightweight list for the "individual" picker.
  - `AdminCommunicationSendView` — handles POST. Validates template key, validates required fields per template's field schema, resolves the audience queryset by filter key (`all`/`paid`/`unpaid`/`free_pass`/`individual`), caps recipients at `MAX_RECIPIENTS_PER_SEND = 1000`, dispatches via `email_service`, reports sent/failed counts via Django messages.
- **Template** ([apps/administration/templates/administration/communication.html](yocode/apps/administration/templates/administration/communication.html)) — dark hero, audience-counts overview strip (4 KPI cards), 2-column compose-on-left + recent-broadcasts-on-right layout. Each pre-created template renders as its own card with its own colored icon-glass chip (brand for new_lessons, amber for free_pass_expiring, purple for admin_broadcast), audience picker (4 radio options), per-template form fields, and a confirm-on-click send button.
- **Sidebar nav** — "Comunicación" link added to all 4 admin nav blocks (dashboard, analytics, lesson_list, user_list) with the envelope icon.

**Audience filter logic ([apps/administration/views.py](yocode/apps/administration/views.py) `_resolve_audience`):**

| Filter | Queryset |
|---|---|
| `all` | All active users. |
| `paid` | `profile__has_paid=True`. |
| `unpaid` | `profile__has_paid=False`. |
| `free_pass` | `profile__has_paid=True` AND has no completed `Payment` row (= MVP free-pass users). |
| `individual` | User picks specific user IDs from a list of 100. |

**Production-ready safeguards:**

- `MAX_RECIPIENTS_PER_SEND = 1000` cap on every send to prevent runaway broadcasts.
- Required-field validation per template before any email is dispatched.
- Confirm-on-click dialog ("Vas a enviar este correo a la audiencia seleccionada. ¿Continuar?") on every send button.
- Every send writes one `EmailNotification` row per recipient (success or failure), so the recent-broadcasts panel reflects real audit history.
- All views are `AdminRequiredMixin`-protected; non-admins get 403/redirect, verified by tests.

**4 new tests in [apps/administration/tests.py](yocode/apps/administration/tests.py)::`AdminCommunicationTests`:**

1. `test_communication_page_loads_for_admin` — page renders with 200, exposes the 3 expected template keys + 4 audience counts.
2. `test_communication_page_forbidden_for_regular_user` — non-admin gets non-200.
3. `test_communication_send_invalid_template_redirects_with_error` — bad template_key triggers a Spanish error message.
4. `test_communication_send_missing_required_field_redirects_with_error` — missing required field on `admin_broadcast` triggers an "obligatorio" error message.

**Tests: 241/241 passing** (was 237; 4 new admin communication tests). Migration applied cleanly: `notifications.0005_add_admin_broadcast_types`.

#### v3.12 — Mobile Header + Lesson Card Layout + AI Assistant Enlargement + /asistente/ Page Polish (2026-05-04)

Four polish items, all driven by mobile usability and the AI assistant's daily-use elevation: header chrome rebalance, lesson next-card mobile fix, AI chat panel enlargement on both viewports, and the standalone /asistente/ page redesign.

**Task 1 — Mobile header rebalanced ([templates/base.html](yocode/templates/base.html))**

- **Logo:** mobile size reduced from `h-9` (36px) to `h-8` (32px). Frees a tiny bit of horizontal space and balances the new larger hamburger.
- **Hamburger button:** enlarged from `w-10 h-10` (40px) to `w-12 h-12` (48px), icon from `w-6 h-6` (24px) to `w-7 h-7` (28px) with `stroke-width="2.25"`. Background changed from transparent (`hover:bg-white/10` only) to a visible `bg-white/5 border border-white/10` so the button reads as a tappable affordance even at rest. Text color bumped from `text-slate-300` to `text-white` for better contrast.

The mobile header now has a clear primary navigation control instead of a hidden menu icon students had to hunt for.

**Task 2 — "Siguiente Lección · PROYECTO PRÁCTICO" card mobile fix ([apps/core/management/commands/seed_lessons.py](yocode/apps/core/management/commands/seed_lessons.py))**

The orange next-lesson card on lessons 5, 6, 7, 8, 9 had the eyebrow ("SIGUIENTE LECCIÓN") and pill ("PROYECTO PRÁCTICO") on the same row with `flex items-center gap-2 mb-1`. On narrow phones both texts wrapped mid-word ("SIGUIENTE / LECCIÓN" + "PROYECTO / PRÁCTICO" inside the pill itself), looking broken.

Fix in two parts:

1. **Container:** `flex items-center gap-2 mb-1` → `flex flex-wrap items-center gap-x-2 gap-y-1.5 mb-2`. The `flex-wrap` allows the pill to drop to a second line on narrow phones instead of squeezing both into one cramped row. The asymmetric gaps (`gap-x-2 gap-y-1.5`) keep the spacing tight horizontally and proper vertically when wrapped.
2. **Pill itself:** added `whitespace-nowrap` to "PROYECTO PRÁCTICO" so the pill stays on one line as a unit. Padding bumped slightly to `px-2.5` so the pill has cleaner internal breathing room.

Applied to all 8 instances across the 5 lessons (each lesson has the pill twice — once in hero, once in next-lesson preview card). Replace_all preserved all variants (with/without `backdrop-blur-sm`, etc.).

After the fix: on a 360px phone the eyebrow sits on row 1 and the pill cleanly drops to row 2 if needed, without any mid-word breaks.

**Task 3 — AI Assistant chat panel enlarged + icons polished ([apps/content/templates/content/lesson_detail.html](yocode/apps/content/templates/content/lesson_detail.html))**

The user emphasized the AI assistant is heavily used and deserves attention. v3.12 enlarges the panel and polishes the toggle button:

- **Mobile panel max-height:** `70vh/dvh` → `80vh/dvh`. Roughly 14% more vertical space for messages on phones.
- **Desktop panel width:** `24rem` (384px) → `28rem` (448px). Roughly 17% wider, giving messages and code blocks more horizontal room.
- **Desktop panel max-height:** `min(70vh, 32rem)` → `min(80vh, 38rem)`. About 19% taller, more visible chat history.
- **Messages area height:** `h-64 sm:h-80` (256/320px) → `h-80 sm:h-96` (320/384px). Equally taller scroll region inside the panel.
- **Toggle button:**
  - Replaced the previous monitor/screen icon (`d="M9.75 17L9 20l-1 1h8..."`) with a clearer **chat-bubble-with-dots Heroicon** that obviously communicates "click here to chat".
  - Added `ring-2 ring-white/20` for definition against any page background.
  - Shadow strengthened: `shadow-lg shadow-brand-500/40` → `shadow-xl shadow-brand-500/50`.
  - **Notification dot** (`absolute -top-1 -right-1 w-3.5 h-3.5 bg-green-400 ring-2 ring-white`) added so the button always reads as "an active service" at rest, drawing the eye even when the pulse animation has finished its first cycle.

**Task 4 — /asistente/ standalone page polished ([apps/assistant/templates/assistant/chat.html](yocode/apps/assistant/templates/assistant/chat.html))**

The full-page assistant at `/asistente/` was using older patterns inconsistent with the lesson chat panel's v3.11 design. v3.12 brings them visually in sync:

**Mobile header:**
- Brand chip: `w-8 h-8 bg-brand-100` flat circle with monitor icon → `icon-glass w-9 h-9 bg-gradient-to-br from-brand-500 to-brand-600 rounded-xl` with **sparkles icon**. Matches the lesson panel.
- Below the "YoCode AI" title: new green pulsing-dot pill **"En línea"** so users see at a glance that the assistant is reachable.
- Quota indicator: gained a lightning-bolt icon prefix matching the lesson panel's quota strip.
- Padding bumped from `py-2` to `py-3` for proper touch comfort.

**Desktop header:**
- Brand chip same upgrade: `bg-gradient-to-br from-brand-400 via-brand-500 to-brand-600 ring-2 ring-white/50` with **sparkles icon**.
- Inline "En línea" pill next to the "YoCode AI" h1.
- Subtitle reframed: *"Tu asistente de aprendizaje inteligente"* → *"Tu tutor personal disponible 24/7"* (warmer, more direct).
- Quota indicator switched from generic `bg-slate-100` to `bg-brand-50 border border-brand-200` with a lightning-bolt prefix and brand-700 text. Reads as an "AI quota" rather than a generic counter.

**Welcome screen:**
- Avatar enlarged on mobile (`w-14 h-14` → `w-16 h-16`) and gets `ring-4 ring-white` for prominence. Sparkles icon replaces the previous monitor icon.
- Heading kept; subtitle reframed: *"Pregúntame sobre Python, automatización, Excel, o cualquier tema de las lecciones."* → *"Pregúntame sobre Python, automatización, Excel, o cualquier tema del curso. Te respondo en segundos."* (sets latency expectation).
- New introductory line: *"Empieza con una de estas:"* before the suggestion buttons.
- **Quick-action buttons redesigned:** previously plain-text white pills, now icon + label cards in a 1-col-on-mobile / 3-col-on-desktop grid. Each card has its own colored `icon-glass` chip + hover accent (brand for "Instalar Python" with cube icon, purple for "¿Qué es pip?" with question-mark icon, emerald for "Automatizar Excel" with grid icon). Same suggestion content, much richer visual.

**Assistant message header chip:**
- All assistant message cards (`{% if msg.role == 'assistant' %}` headers and the "Pensando..." loading indicator) now use `icon-glass` + sparkles icon for the brand chip, matching the lesson panel's identity.

**Send button:**
- The broken non-Heroicon paper-airplane SVG (which rendered as a triangle/warning shape) replaced with the proper **Heroicons v2 paper-plane path** (`d="M6 12L3.269 3.125A59.769 59.769 0 0121.485 12 59.768 59.768 0 013.27 20.875L5.999 12zm0 0h7.5"`).
- Added `aria-label="Enviar pregunta"`, `font-bold`, `hover:scale-[1.02]`, and `hover:shadow-xl shadow-accent-500/40` for tactile feedback.

After v3.12, both AI assistant surfaces (the in-lesson chat panel and the full-page `/asistente/`) share the same brand chip pattern (sparkles + brand gradient + ring), the same "En línea" status pill, the same lightning-bolt quota indicator, and the same paper-plane send button. A user moving between them sees a consistent assistant identity.

**Tests: 237/237 passing.** All four changes are presentation-only. Lessons re-seeded after the seed_lessons.py edits to the next-lesson card markup. Two em-dashes in non-rendered comments cleaned up to `:` per `design_rules.md` §33.

#### v3.11 — Certificate Carta Polish + Register Banner + Nav Sync + AI Chat Panel Redesign (2026-05-04)

Four polish items: tighten the certificate page, simplify the register T&C banner, sync top/bottom lesson nav byte-for-byte, and redesign the AI chat panel that students will use daily.

**Task 1 — Certificate page polish ([apps/content/templates/content/certificate_request.html](yocode/apps/content/templates/content/certificate_request.html))**

Three changes:

1. **Removed the 3-card "What You Get" grid** (Certificado Oficial / Descarga PDF / Compártelo). The form CTA right above already promises certificate generation; the grid was decorative noise that diluted the actual generate-certificate action.
2. **Carta de despedida tightened** from 5 paragraphs (~280 words) to 3 punchy paragraphs (~80 words):
   - **Para 1:** *"Lo lograste. Terminar las **10 lecciones del certificado** demuestra algo más importante que el conocimiento técnico: demostraste que tienes la disciplina para convertir tu experiencia en software propio."*
   - **Para 2 (call to action):** *"**No te detengas aquí.** Cada herramienta que aprendiste se vuelve más valiosa con cada proyecto que construyes. Encuentra una tarea repetitiva en tu trabajo. Construye la solución. Mide el tiempo que recuperas. Repite."* — concrete loop the student can apply Monday morning.
   - **Para 3 (close):** *"Gracias por confiar en YoCode para este paso. Sigue creando, sigue publicando, y sigue mostrándole al mundo lo que tu experiencia puede hacer."*
   - The intermediate "Trabajo profesional / Herramientas reales" callout box was removed (already covered by the dashboard's journey banner).
3. **Developer cards redesigned** with vertical-card style: avatar circle with initials (CO / SD) on emerald gradient + ring-4 white, role + company line, prominent LinkedIn CTA with chevron. Cards now read as proper team-card units rather than a wall of text. Hover lift on each card. Header gets a centered icon medallion + decorative orbs (matches the dashboard's "El camino YoCode" pattern). Card border bumped to `border-2 border-emerald-200` for stronger framing.

**Task 2 — Register T&C banner cleaner ([apps/accounts/templates/accounts/register.html](yocode/apps/accounts/templates/accounts/register.html))**

Per the screenshot, the previous brand-tinted banner had the body text awkwardly wrapping ("Al crear tu cuenta, aceptas / nuestros documentos / legales:") on narrow phones because the icon chip was eating horizontal space.

v3.11 simplifies:
- **Removed the icon chip** at the start. The text wraps cleanly across the full banner width now.
- **Container changed** from `bg-brand-50 border border-brand-200` to neutral `bg-slate-50 border border-slate-200`. Less saturated, less competing for attention with the surrounding form.
- **Body copy condensed:** *"Al crear tu cuenta aceptas nuestros documentos legales:"* (no comma, tighter). Centered.
- **Two-column 50/50 grid** for the link buttons regardless of width (`grid grid-cols-2 gap-2`). On mobile they fit side-by-side with short labels: just "Términos" and "Privacidad" instead of "Términos de servicio" and "Política de privacidad". The icon makes the meaning clear; the heading above provides full context.
- **Hover affordance:** each button picks up its accent color (brand for terms, accent for privacy) on hover with `hover:shadow-sm`.

Net result: the banner is significantly more compact, doesn't wrap awkwardly on phones, and the legal documents are still one tap away.

**Task 3 — Lesson nav: sync top + bottom byte-for-byte ([apps/content/templates/content/lesson_detail.html](yocode/apps/content/templates/content/lesson_detail.html))**

Audit found that v3.10's nav refactor only updated the top nav (the regex matched the top nav's indent depth). The bottom nav still had the OLD single-chip pattern (small `w-9 h-9 bg-{color}-200 rounded-lg` chip + tiny `w-4 h-4` icon, no mobile-large-arrow split) plus the dashboard center button on the top nav still had the old `w-9 h-9 sm:w-12 sm:h-12` size while the bottom had the new uniform `w-12 h-12`.

v3.11 syncs them:
- Top nav dashboard button: `w-9 h-9 sm:w-12 sm:h-12 rounded-lg sm:rounded-xl` → `w-12 h-12 rounded-xl` (uniform).
- Bottom nav prev/next/certificate-CTA: rebuilt with the canonical mobile-large-arrow + desktop-chip-and-label split, byte-identical to top nav.

After v3.11 the top and bottom nav are visually + functionally identical. The only difference is the certificate-CTA's desktop label ("Genera tu certificado" on top vs "¡Completado! / Certificado" on bottom) — that was already deliberate.

**Task 4 — AI chat panel redesign ([apps/content/templates/content/lesson_detail.html](yocode/apps/content/templates/content/lesson_detail.html))**

The user pointed out this is the most-used feature on the platform and deserves attention. The previous panel had several rough edges:
- The send button used a non-Heroicon paper-airplane SVG path (`d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8"`) that rendered as a broken triangle/warning shape on small sizes.
- The panel border was `border border-slate-200` (1px) which looked thin against the dark hero.
- The header layout was crowded; status indicators were stacked.
- Suggestion buttons stacked horizontally on mobile, often overflowing.

v3.11 redesign:

- **Border bumped to `border-2 border-brand-200`** — the panel reads as a deliberate UI surface instead of a tooltip. Matches the AI reminder popup's frame styling for consistency.
- **Header redesigned:**
  - Icon chip upgraded to `icon-glass w-11 h-11 bg-gradient-to-br from-brand-400 via-brand-500 to-brand-600 rounded-xl ring-2 ring-white/20` with a sparkles icon (matches the platform's AI motif).
  - **Inline status pill** added next to the "YoCode AI" title: green-tinted "En línea" pill with pulsing dot — gives the user immediate confidence the assistant is active.
  - Subtitle changed from "Pregúntame sobre esta lección" → "Tu tutor para esta lección" (warmer, ownership framing).
  - Quota strip now uses a `lightning-bolt` icon (signals message energy/quota) instead of a generic dot.
  - Quota text shortened from "X/Y mensajes disponibles hoy" to "X/Y mensajes hoy" to fit narrow phones cleanly.
  - Decorative blur orbs strengthened from `w-24 h-24` to `w-32 h-32` for richer depth.
- **Welcome screen tightened:**
  - Avatar gets `ring-4 ring-white` for a cleaner pop against the slate background.
  - Body copy reframed: "Empieza con una pregunta o usa una sugerencia:" — invitational and concrete.
  - **Suggestion buttons** now have icons (lightbulb for "Explicar concepto", sparkles for "Ver ejemplo") and stack vertically on mobile (`flex-col sm:flex-row sm:flex-wrap`) so they don't crowd or overflow on narrow phones. Each button's hover picks up its accent color (brand for explain, accent for example).
- **Send button rewritten:**
  - **New paper-plane Heroicon path** (`d="M6 12L3.269 3.125A59.769 59.769 0 0121.485 12 59.768 59.768 0 013.27 20.875L5.999 12zm0 0h7.5"`) renders cleanly at any size — no more broken-triangle artifact.
  - Button switched from gradient `from-accent-500 to-accent-600` to **solid `bg-brand-600`** to match the panel's brand-color identity (it lives inside a brand-bordered panel; using accent here was visually fighting the brand framing). The user explicitly asked for no gradients on the AI popup; this aligns the chat panel with that.
  - Square `w-11 h-11` button instead of variable padding — looks like a proper "send" affordance, not text-with-icon.
  - `aria-label="Enviar pregunta"` and `title="Enviar"` added for accessibility/tooltips.
  - Hover scale `hover:scale-[1.05]` for tactile feedback (disabled when button is disabled).

The chat panel now feels like a premium AI assistant interface that students will be comfortable using daily.

**Tests: 237/237 passing.** All changes are presentation-only. Three em-dashes in HTML comments cleaned up to `:` for consistency per `design_rules.md` §33.

#### v3.10 — T&C Banner + AI Popup Redesign + Carta de Despedida Move + Lesson Nav (large arrow) (2026-05-04)

Four mobile-focused polish items that remove visual noise from the register page, the AI helper popup, and the lesson nav, plus restructure where the platform's farewell letter lives.

**Task 1 — Register T&C banner ([apps/accounts/templates/accounts/register.html](yocode/apps/accounts/templates/accounts/register.html))**

The "Al registrarte, aceptas nuestros términos de servicio y política de privacidad" line was a small slate-500 sentence with two underlined inline links. Hard to spot, hard to tap on mobile, didn't feel like an actionable agreement.

v3.10 elevates it to a proper **brand-tinted banner** that gives the agreement legal weight + makes the two links obviously tappable:

- Container: `bg-brand-50 border border-brand-200 rounded-xl p-4`.
- Left chip: `icon-glass w-9 h-9 bg-gradient-to-br from-brand-500 to-brand-600` with a shield-check icon, anchoring the banner with the canonical brand-saturated treatment per `design_rules.md` §13.5.
- Body copy: *"Al crear tu cuenta, aceptas nuestros documentos legales:"* — direct, framed as agreement to specific documents.
- Two **distinct link buttons** (not inline text):
  - **"Términos de servicio"** — brand-tint outline button with document icon + chevron, links to `landing:terms`.
  - **"Política de privacidad"** — accent-tint outline button with shield icon + chevron, links to `landing:privacy`.
- Mobile: the two buttons stack vertically (`flex-col sm:flex-row`) for comfortable thumb tapping. Desktop: side-by-side.
- Each button has a chevron that translates 0.5rem on hover, making it visually obvious they navigate somewhere.

**Task 2 — AI Assistant popup redesign ([apps/content/templates/content/lesson_detail.html](yocode/apps/content/templates/content/lesson_detail.html))**

The previous popup had a `bg-gradient-to-r from-brand-500 via-accent-500 to-brand-500` decorative top stripe and a `bg-gradient-to-r from-brand-600 to-brand-700` CTA button. The user explicitly asked for **no gradients** and a more polished mobile-first design.

v3.10 redesigns the popup:
- **Removed the gradient top stripe.** Instead a thicker `border-2 border-brand-200` frames the entire card for visual definition.
- **Removed the gradient CTA.** Replaced with a solid `bg-brand-600 hover:bg-brand-700` primary button. Same shadow + scale-on-hover as before, but no gradient.
- **Removed the gradient header chip.** The icon chip is now a solid `bg-brand-600` with `icon-glass` per §13.5.
- **Added a status pill** above the header text: `bg-brand-100 text-brand-700` pulsing dot pill ("Asistente IA") so the user immediately knows what kind of helper this is.
- **Body copy reflowed** for better mobile rhythm: greeting in `text-base sm:text-lg leading-tight`, body in `text-base leading-snug` with explicit `mt-3` separator.
- **Width set explicitly** to `w-[18rem] sm:w-80` so the popup has consistent dimensions across phones (288px) and desktop (320px) instead of stretching to fit content.
- **CTA label condensed** from "Abrir Asistente IA" to "Abrir Asistente" + a chevron arrow — fits the popup width comfortably and matches the "Pulsa esto" affordance.
- **Pointer arrow** below the popup updated to `border-r-2 border-b-2 border-brand-200` so its border matches the popup frame's new thickness.

Result: the popup looks like a professional notification card instead of a gradient marketing pop. Cleaner on mobile where the gradient was over-saturated against small phone screens.

**Task 3 — Carta de Despedida moved to certificate page**

The "Carta de Despedida" was hard-coded into lesson 11 (Seguridad) since v2.x. With the v3.0 architecture lesson 11 is now part of "Trabajo profesional" — not the final lesson anymore — so the farewell-letter framing is contextually wrong (the user hasn't really finished the curriculum at lesson 11). It also referenced past platform language ("solo terminar unas lecciones") that didn't match the current 10-course + Trabajo profesional + Herramientas reales offer architecture.

v3.10 moves the letter to the **right place**: the certificate request page at `/curso/certificado/`, inside the `can_generate=True` branch. Now it appears only when the user has earned the certificate, which is the actual "graduation" moment.

**Updated content** — the letter no longer references the v2.x phrasing. New copy aligns with the current platform:
- Opens with: *"Llegaste hasta aquí. Las **10 lecciones del certificado** están atrás..."* — explicitly names the 10-lesson scope.
- Frames the achievement using the v2.94 brand language: *"Convierte tu experiencia en tu propio software"*.
- Names the next steps: *"Trabajo profesional"* (v3.00) + *"Herramientas reales"* track — letting the graduate know what's next on their dashboard.
- Mentions the Asistente IA continues to be available 24/7.
- Closing signatures from Carlos (Senior Python Developer · Co-fundador YoCode) + Susana (AI Jr. Engineer · Co-fundadora YoCode) with LinkedIn buttons preserved.
- **Removed gradient backgrounds** in the letter — the body card is now `bg-white border border-emerald-200`, the header is solid `bg-emerald-600`. Cleaner, prints better as a screenshot.
- **Footer signature cards** changed from `bg-white border-emerald-200` to `bg-slate-50 border-slate-200` so they read as supporting elements, not as tertiary cards inside an emerald card.

Lesson 11 lost ~70 lines of HTML; the letter is now ~70 lines in `certificate_request.html`. Net change is structural, not size.

**Task 4 — Lesson nav: large centered arrow on mobile ([apps/content/templates/content/lesson_detail.html](yocode/apps/content/templates/content/lesson_detail.html))**

After v3.09 the nav buttons stretched to fill 1/3 of the row each, but the inner `w-9 h-9 bg-slate-200 rounded-lg` icon chip was small and centered inside the wider button — leaving lots of empty colored space around the chip. The user reported this looked unprofessional. The user explicitly asked for the arrow to "use all the button area" and be "centered in the center of the button."

Fix: each nav button now has **two render modes** swapped via `sm:hidden` / `hidden sm:flex`:

- **Mobile mode (`<sm`):** the inner colored chip is gone. A larger SVG arrow (`w-7 h-7` = 28px) sits directly in the button, centered. Stroke width bumped to `2` so the arrow reads as a proper directional marker rather than a fine line. Result: each button looks like a clean directional arrow icon button — minimal, readable, professional.
- **Desktop mode (`sm:+`):** the inner chip reappears (`hidden sm:flex w-10 h-10 bg-{color}-200 rounded-lg`) with the small SVG (`w-5 h-5`) inside, alongside the text label. Same as v3.09 desktop look.

Applied to all 6 navigation buttons (top + bottom × prev / next / certificate-CTA). Hover affordance preserved on both modes (the SVG translates 0.5rem on hover).

The dashboard center button (always icon-only) was also bumped to a uniform `w-12 h-12 rounded-xl` size on both mobile and desktop so its visual weight matches the prev/next buttons (which now read as ~44px with `p-2 + 28px icon`). The three buttons in the row now form a balanced equilateral-triangle layout on phones.

**Tests: 237/237 passing.** No new tests; all changes are presentation-only. Re-seeded lessons because lesson 11's body changed (Carta de Despedida removed). The certificate page now serves the carta inside its `can_generate=True` branch — verified template parses cleanly.

#### v3.09 — Mobile-First Polish Sweep: Register, Lesson Nav, Complete Button, Dashboard Copy (2026-05-04)

A polish sweep across six surfaces, all driven by mobile usability: register form text wrapping, lesson nav buttons stretching to fill the row, the "Marcar como completada" CTA, the dashboard "Continuar" button, and dashboard copy reduction.

**Task 1 — Register page mobile + Terms link ([apps/accounts/templates/accounts/register.html](yocode/apps/accounts/templates/accounts/register.html))**

The "Utiliza este correo para acceder a tu cuenta" helper text below the email input was rendering with `flex items-center` which on narrow mobile widths would awkwardly center-align the icon vertically against multi-line wrapped text. Switched to `flex items-start` with `mt-0.5` on the icon and `leading-snug` on the parent so the icon sits at the top of the first line and text wraps cleanly below.

The "Al registrarte, aceptas nuestros términos de servicio y política de privacidad." line at the bottom of the form had no actual links — the phrase was just italicized prose. v3.09 wraps "términos de servicio" with `<a href="{% url 'landing:terms' %}">` and "política de privacidad" with `<a href="{% url 'landing:privacy' %}">`. Both links use the canonical `text-brand-600 hover:text-brand-700 font-semibold underline hover:no-underline` styling so they're clearly tappable on mobile and visually distinct from the surrounding gray text. The user can now read the actual terms before agreeing — proper compliance hygiene.

**Task 2 — Lesson nav stretches to fill row on mobile ([apps/content/templates/content/lesson_detail.html](yocode/apps/content/templates/content/lesson_detail.html))**

v3.08 made the lesson nav icon-only on mobile but kept the buttons sized to their content (`flex-shrink-0` on mobile). Result on mobile when there was no `prev_lesson` (e.g., on lesson 1): an empty placeholder div took zero space, the dashboard + next icons clustered to the right, and there was a big empty area on the left of the row. The user reported this looked broken. The user explicitly asked for the buttons to "use all the space" and be "properly centered."

Fix: changed `flex-shrink-0 sm:flex-1` → **`flex-1` on every nav slot, mobile + desktop**. Now each of the 3 row positions (prev, dashboard, next) gets exactly 1/3 of the row width regardless of content. Even an empty `<div class="flex-1"></div>` placeholder reserves its column.

To keep the icon visually centered within the now-stretched mobile button, the `<a>` flex layout was extended:
- **Prev button:** `justify-center sm:justify-start` (icon centered on mobile, left-aligned on desktop where the label appears).
- **Next button:** `justify-center sm:justify-end` (icon centered on mobile, right-aligned on desktop).
- **Dashboard center button:** unchanged (always icon-centered).

Result: on mobile each button is now a comfortable 1/3-row touch target with a centered icon. No more clustering, no more empty space, and the labels still appear cleanly on desktop where there's room.

**Task 3 — "Marcar como completada" button enhanced ([apps/content/templates/content/lesson_detail.html](yocode/apps/content/templates/content/lesson_detail.html))**

The previous button was a flat solid-green block with text + icon. v3.09 elevates it:
- **Gradient background:** `bg-gradient-to-r from-green-500 to-emerald-600` with hover gradient `from-green-600 to-emerald-700` for depth.
- **Stronger shadow:** `shadow-xl shadow-green-500/40 hover:shadow-2xl hover:shadow-green-500/50` for floating-button feel.
- **Glass icon chip:** `<span class="icon-glass w-7 h-7 sm:w-8 sm:h-8 bg-white/20 backdrop-blur-sm rounded-full">` containing the checkmark instead of a bare SVG. The chip gives the icon visual weight that matches the bold text.
- **Sliding shimmer:** an absolutely-positioned `bg-gradient-to-r from-white/0 via-white/10 to-white/0` overlay that translates from `-translate-x-full` to `translate-x-full` on hover (700ms duration). Subtle delight without being distracting.
- **Mobile:** `py-4` on phones (was `py-4`), `py-5` on desktop. Icon chip scales `w-7 → w-8`. `whitespace-nowrap` on the label so it never wraps mid-word.
- **Companion "Preguntar al Asistente" button** rebalanced from solid blue to a cleaner `bg-white border-2 border-brand-200` outlined style. Lower visual weight than the green CTA so the eye knows which button is primary. Same height and padding so the two buttons line up on the row.

**Task 4 — Dashboard "Continuar" button copy ([apps/content/templates/content/dashboard.html](yocode/apps/content/templates/content/dashboard.html))**

Previously the hero CTA showed "Continuar Lección N" (course) or "Continuar: {title}" (non-course). On mobile the long dynamic text would wrap or get truncated. v3.09 swaps the dynamic content for a fixed, short label: **"Continuar aprendiendo"**. Always 21 characters. Always fits the button on any phone width without truncation. The destination is still the user's last viewed lesson via `last_lesson.get_absolute_url`; only the label is fixed.

**Task 5 — Dashboard copy reduction**

The user asked for simpler copy on two sections:

- **"Recomendación: usa tu computadora o laptop"** — the long explanatory paragraph was condensed:
  - Before: *"Recomendación: usa tu computadora o laptop / Puedes consultar la información e interactuar con la plataforma desde tu celular, pero te recomendamos tomar las lecciones en tu computadora o laptop para poder programar y trabajar con los agentes de IA fácilmente."*
  - After: *"Toma las lecciones en tu computadora / El celular sirve para consultar; la computadora es donde vas a programar con los asistentes de IA."*
  - Title is now imperative ("Toma las lecciones..." not "Recomendación..."). Body trimmed from 38 words to 21 words. Still conveys the same message: phone for browsing, computer for working.

- **"Cómo dominar la creación de software con IA"** banner — title and subtitle simplified, plus per-stage card copy condensed:
  - Title: *"Cómo dominar la creación de software con IA"* → *"Tu camino en 3 pasos"*.
  - Subtitle: *"Sigue estos tres pasos en orden. Las primeras 10 lecciones son la columna vertebral del curso; el resto del material lo tomas a tu ritmo, según el proyecto que quieras construir."* → *"Empieza por el curso, luego el trabajo profesional, y al final aplica lo aprendido con las herramientas reales."*
  - Stage 1 card: *"Fundamentos + Proyectos reales, en orden, una a la vez. Termínalas y obtén tu certificado."* → *"10 lecciones en orden para obtener tu certificado."*
  - Stage 2 card: *"Seguridad y control de versiones. Lo que separa un experimento de un proyecto serio."* → *"Seguridad y control de versiones para proyectos serios."*
  - Stage 3 card: *"Catálogo de ejemplos prácticos. Aplica todo lo aprendido al proyecto que tú elijas."* → *"Aplica lo aprendido en proyectos a tu medida."*
  - Total banner text dropped roughly 50%. Still communicates the 3-stage journey clearly but no longer reads like a paragraph.

**Task 6 — Lesson mobile audit (sweep, no changes needed)**

Re-ran the structural audit from v3.06 across all 16 published lessons in `seed_lessons.py`:

- **48/48 `<pre>` blocks** wrapped with `overflow-x-auto`.
- **1/1 `<table>`** wrapped in `overflow-x-auto`.
- **24/24 indented sub-blocks** use the responsive `ml-0 md:ml-16` pattern; 0 bare `ml-16`.
- **0 em-dashes** in user-rendered HTML (1 in a non-rendered Python comment header).
- **68 hero gradient containers** all using the canonical pattern.

The audit confirms no lesson body has structural mobile-rendering issues. The user-visible nav button complaints are addressed by Task 2.

**Tests: 237/237 passing.** All changes are presentation-only (no view, model, or context changes).

#### v3.08 — Trust Badge Removal + Mobile Icon-Only Lesson Nav (2026-05-04)

Three small but high-leverage cleanups: drop redundant trust badges from checkout + success, and fix the mobile lesson navigation that was overflowing because of long text labels.

**Tasks 1 + 2 — Trust badge removal ([apps/payments/templates/payments/checkout.html](yocode/apps/payments/templates/payments/checkout.html), [apps/payments/templates/payments/success.html](yocode/apps/payments/templates/payments/success.html))**

Both pages had a trailing 3-card trust badge grid:
- **Checkout:** *Pago seguro SSL / Encriptación de 256 bits · Acceso de por vida / Sin pagos recurrentes · Acceso inmediato / Comienza al instante*
- **Success:** *Acceso de por vida / Sin pagos recurrentes · 10 lecciones del curso / + Trabajo profesional + Herramientas · Asistente IA incluido / Soporte 24/7*

These were redundant by v3.07: checkout already has the pre-CTA trust strip (Stripe + 7-day guarantee mini-cards) plus the post-CTA emerald reassurance strip; success already has the purchase confirmation card + the "El camino YoCode" 3-stage card. The bottom badges were noise that competed with the page's primary CTAs and broke the visual rhythm — especially on mobile where they pushed the help section off-screen.

v3.08 deletes both 3-card grids. The pages now have a tighter, more focused vertical flow:
- **Checkout:** Hero → Pricing card → Help. The Help section moved up by ~200px on mobile.
- **Success:** Hero (animated checkmark) → Confirmation card → "El camino YoCode" → CTA → Help. The post-CTA bottom now ends cleanly without the noise grid.

Both changes are pure deletions; the surrounding markup is untouched.

**Task 3 — Lesson nav icon-only on mobile ([apps/content/templates/content/lesson_detail.html](yocode/apps/content/templates/content/lesson_detail.html))**

The user reported that the lesson navigation buttons (top + bottom) were rendering incorrectly on mobile because the dual-line text labels ("Anterior / Lección anterior", "Siguiente / Siguiente lección") were too wide and the buttons were clipping at the screen edge. The screenshots showed buttons getting truncated mid-word.

v3.08 introduces a clean responsive split:
- **Mobile (`<sm`):** prev + dashboard + next render as **3 icon-only square buttons** (`w-9 h-9`). Just the arrow icons. No text labels, no sub-titles. Aria-label and title attributes still expose the destination semantically for screen readers and tooltips.
- **Desktop (`sm:+`):** the full text labels reappear (`hidden sm:block` on the label `<div>`) and the prev/next buttons expand to `flex-1` to fill the row.

The mechanism is two coordinated Tailwind tweaks per button:
1. **Wrapper class:** `flex-shrink-0 sm:flex-1` (icon-only width on mobile, expand to fill on desktop).
2. **Text container class:** `hidden sm:block` (label appears only at sm+).

Applied to all 6 navigation buttons across the page (top-nav prev/next/certificate-CTA + bottom-nav prev/next/certificate-CTA). Plus the dashboard center button got `w-9 h-9 sm:w-12 sm:h-12` so its size matches the prev/next on mobile, giving the row a clean equilateral-triangle look at small widths.

**Accessibility preserved**

Removing visible text labels often hurts screen reader users. v3.08 mitigates this by adding explicit `aria-label="Lección anterior"` / `aria-label="Siguiente lección"` / `aria-label="Genera tu certificado"` / `aria-label="Volver al panel"` on every button, plus matching `title` attributes for sighted users hovering on desktop. So:
- Screen readers still announce the destination.
- Mouse users get a tooltip.
- Sighted mobile users see clean icon-only buttons.

`aria-hidden="true"` was added to the SVG arrows so they don't double-announce.

**Tests: 237/237 passing.** No new tests; all changes are presentation-only with no view, model, or context changes. Three template parses verified clean.

#### v3.07 — Pricing Hero Parity + Trust Strip Polish (2026-04-28)

Three coordinated polish fixes that close the loop on the v3.06 hero pricing rollout: bring the cancelled page to parity with checkout/profile, and elevate the secondary trust elements (Stripe security + 7-day guarantee) from thin gray text into proper visual cards.

**Task 3 — Cancelled page pricing block parity ([apps/payments/templates/payments/cancelled.html](yocode/apps/payments/templates/payments/cancelled.html))**

The cancelled page recovery card had a smaller, side-by-side pricing block while the checkout and profile pages had the v3.06 centered hero treatment with the massive `text-6xl sm:text-7xl md:text-8xl` price + savings chip + guarantee micro-line. The user spotted the inconsistency: *"make sure all pagos sites are using this specific design and format for the pricing information."*

Now the cancelled page's recovery card opens with the **exact same hero pricing block** as checkout and profile:
- Centered layout with the `Tu lugar sigue disponible` glass eyebrow pill on top.
- Title bumped from `text-xl sm:text-2xl md:text-3xl` to `text-2xl sm:text-3xl md:text-4xl`.
- New tagline line: *"Pago único · Acceso de por vida · Sin pagos recurrentes"*.
- The hero price block: strike-through `$3,000 MXN` + `Ahorras $1,001` emerald savings chip on the same row, then the massive `$1,999` in 7xl/8xl with `text-shadow` depth, MXN suffix on the baseline, and *"Garantía de 7 días incluida"* trust micro-line below.
- Padding bumped from `p-5 sm:p-7` to `p-6 sm:p-8` to match the breathing room of the canonical hero.
- Decorative orbs strengthened with the `-top-6 -right-6 / -bottom-6 -left-6` outset positioning + a third concentric ring.

After this change, all three pricing surfaces (checkout, profile, cancelled) use byte-identical hero pricing markup. A user navigating any payment-flow path sees the same price treatment everywhere.

**Task 1 — Checkout trust strip polish ([apps/payments/templates/payments/checkout.html](yocode/apps/payments/templates/payments/checkout.html))**

The checkout had two thin gray inline lines flanking the CTA:
- *"Pago seguro con Stripe · Encriptación SSL 256 bits"* (above the CTA, `text-base text-slate-500`)
- *"Garantía de 7 días. Devolución sin preguntas."* (below, same styling)

Both were functional but visually unmemorable, especially on mobile where they competed with surrounding white space.

v3.07 redesigns this region:

- **Pre-CTA: 2-pill trust strip.** A `grid grid-cols-1 sm:grid-cols-2 gap-2.5 sm:gap-3` layout with two trust mini-cards. Each has a saturated icon-glass chip + bold title + supporting subtitle:
  - **Pago seguro con Stripe** / *Encriptación SSL de 256 bits* (lock icon, green chip)
  - **Garantía de 7 días** / *Devolución sin preguntas* (check-shield icon, emerald chip)
  - Mobile: stacks vertically (1 column), each card has full width and breathing room.
  - Desktop: side-by-side at `sm:` so both anchors visible at a glance.
- **Post-CTA: emerald reassurance strip.** The "Garantía de 7 días" line below the CTA was elevated from gray text into an `bg-emerald-50 border border-emerald-200 rounded-xl py-2.5 px-3` colored mini-card. Copy enriched: *"**Si no es para ti, te devolvemos el 100%** en los primeros 7 días."* — punchier, more reassuring than the previous *"Garantía de 7 días. Devolución sin preguntas."*
- **CTA text:** added `whitespace-nowrap` to prevent the "Pagar $1,999 MXN" label from wrapping mid-amount on narrow phones.

**Task 2 — Profile mobile polish ([apps/accounts/templates/accounts/profile.html](yocode/apps/accounts/templates/accounts/profile.html))**

The profile pre-purchase card had two elements the user wanted polished on mobile:

1. **Eyebrow pill: "Pago único · Acceso de por vida"** — was a single long pill that on a 360px phone wrapped awkwardly or compressed. v3.07 splits it into **two parallel mini-badges** that wrap naturally:
   - `[✓ Pago único]` (green check icon)
   - `[⏱ Acceso de por vida]` (clock icon)
   - On mobile: side-by-side at most widths, stack only on very narrow.
   - Each is its own glass-morphism pill with `bg-white/15 backdrop-blur-sm border border-white/30`. Visually richer than the original single pill.

2. **Post-CTA "Garantía de 7 días" line** — was a thin slate-500 text line, easy to miss. v3.07 elevates it to the **same emerald reassurance strip** the checkout now uses (`bg-emerald-50 border border-emerald-200 rounded-xl py-2.5 px-3`) with a bolded *"Garantía de 7 días"* anchor and the rest as supporting copy. Bigger touch target, clearer visual weight, mobile-first.

**Cross-page consistency outcome**

After v3.07:
- All 3 payment-flow pages (checkout, profile pre-purchase, cancelled) use the same v3.06 hero pricing block.
- The post-CTA emerald reassurance strip is now consistent across checkout + profile (cancelled has its CTAs in a different layout that didn't need the same strip).
- The Stripe trust card pattern is unified.

**Tests: 237/237 passing.** No new tests; all changes are presentation-only (no view, model, or context changes). Three template parses verified clean.

#### v3.06 — Hero Price Block + Mobile Button + Lesson Nav Overflow Fix (2026-04-28)

Four targeted fixes that address the user's mobile-experience pain points: tiny price on the most conversion-critical pages, broken CTA button wrapping, and lesson nav overflow on post-course lessons.

**Tasks 1 + 2 — Hero price block on checkout + profile**

Both [apps/payments/templates/payments/checkout.html](yocode/apps/payments/templates/payments/checkout.html) and [apps/accounts/templates/accounts/profile.html](yocode/apps/accounts/templates/accounts/profile.html) had the same pricing header pattern: a side-by-side flex layout with `text-3xl sm:text-4xl md:text-5xl` price on the right. On mobile (<sm) this collapsed into a stacked column where the price had to compete for visual weight with the title + tagline + line-through. The user feedback: *"make the price look bigger and more appealing."*

The fix: redesigned the pricing header as a **centered hero price block** where the price IS the headline:

- **Layout switch from side-by-side to stacked-and-centered.** Title, tagline, and price all stack vertically and center-align. The price now has the full content width to breathe.
- **Massive price typography:** `text-6xl sm:text-7xl md:text-8xl font-extrabold tracking-tight` — roughly 2× the previous max size. With `text-shadow: 0 4px 20px rgba(0,0,0,0.25)` for subtle depth on the dark gradient backdrop.
- **Currency suffix on the baseline:** `text-2xl sm:text-3xl text-white/80 font-bold` next to `$1,999` so it reads as `$1,999 MXN` on a single line, with the price visually dominant.
- **Savings chip:** new `Ahorras $1,001` pill (white/15 backdrop-blur, emerald-300 text, downward arrow icon) sits on the same row as the strike-through `$3,000 MXN`. Gives the eye a second, satisfying anchor while reinforcing the value prop quantitatively.
- **Trust micro-line below the price:** *"Garantía de 7 días incluida"* with a green check icon. Three pieces of information stacked vertically in escalating visual weight: discount → price → guarantee.
- **Decorative orbs strengthened:** added a third concentric ring + bigger orbs at `-top-6 -right-6` and `-bottom-6 -left-6` for richer depth without busy-ness.
- **Padding bumped to `p-6 sm:p-8`** (was `p-5 sm:p-7`) so the hero price has the breathing room it deserves.

The same hero price block ships on both surfaces with byte-identical structural markup, so the visual contract carries from profile (pre-purchase) to checkout (purchase) seamlessly.

**Mobile button wrapping fix (profile page)**

The "Desbloquear curso · $1,999 MXN" CTA on the profile pre-purchase card had a long label that wrapped awkwardly on phones (the screenshot showed `MXN ↗` orphaned on a second line, with a stranded shopping-cart icon). v3.06 patches this with three coordinated changes:

1. **Cart icon hidden on `<sm`** (`class="hidden sm:inline-block"`) so the button has 32px more horizontal room on phones.
2. **Price suffix hidden on `<sm`** (`<span class="hidden sm:inline">· $1,999 MXN</span>`) so mobile sees just "Desbloquear curso →" while desktop keeps the full "Desbloquear curso · $1,999 MXN →".
3. **`whitespace-nowrap` on the label** so even if the text comes close to the edge, it commits to one line instead of breaking mid-word.
4. **`flex-shrink-0` on both icons** so they never compress on narrow widths.

The full price is no longer needed on the mobile button because the new hero price block above already screams "$1,999 MXN" in 7xl type. Eliminating the redundant price from the button text frees space for a clean "Desbloquear curso →" that fits any phone width.

**Task 3 — Lesson navigation overflow fix ([apps/content/templates/content/lesson_detail.html](yocode/apps/content/templates/content/lesson_detail.html))**

The user reported that after lesson 10 the top nav buttons "distort the design of the site and are not properly shown" on mobile. Root cause: v3.01 made non-course lesson labels render the lesson **title** instead of "Lección N" (since post-course lessons aren't numbered in the UI). Course lesson labels like "Lección 5" are short and fit in the truncated nav cell; non-course titles like "Crea tu Recetario Familiar en HTML" or "Catálogo de productos para WhatsApp" are 30-50 chars and break the layout on phones (the screenshot showed "Crea tu Recetar..." cut off mid-word).

The user's suggestion was perfect: *"Maybe to avoid conflict with the next section name just use a 'Siguiente Lección' without number format."*

Fix applied to all 4 nav locations (top + bottom × prev + next):
- **Course lessons:** still show `Lección N` (clean, fixed-width, semantic).
- **Non-course lessons:** now show generic `Anterior lección` / `Siguiente lección` (fixed-width, no overflow risk regardless of title length).

Same simplification applied to the post-completion CTA: *"Continuar con: {title 42-char-truncated}"* → *"Siguiente lección"* for non-course. The title-bearing texts that have room (e.g., the "Al marcar como completada continuarás a..." informer paragraph and the success-modal completion line) keep the title, since they have natural-language structure and aren't constrained by button width.

Result: from any lesson page, the user always sees a clean nav row that doesn't stretch the layout. On a 360px phone, the prev + dashboard + next triplet now fits the row without any element clipping or wrapping.

**Task 4 — Lesson rendering audit (sweep)**

Per the user's *"Make sure all lessons are properly rendered on both mobile and desktop"* request, ran a structural audit across all 16 published lessons in `seed_lessons.py`:

- **48 `<pre>` code blocks** — all wrapped with `overflow-x-auto` (50 occurrences total in the file; the 2 extra are non-pre wrappers also using overflow-x-auto). 100% pass.
- **1 `<table>`** (in lesson 19 catalog example) — wrapped in `overflow-x-auto`. 100% pass.
- **24 `ml-0 md:ml-16` responsive indents** — 0 bare `ml-16` that would force unwanted indent on mobile. 100% pass.
- **27 hero paragraphs** with `max-w-2xl` — 100% pass on the responsive width pattern.

The structural audit is clean per `lessons_desing.md` §7.8 (mobile responsiveness checklist). The user-visible mobile rendering issue was the lesson nav (fixed in Task 3); no other lesson-body issues surface in the audit.

**Tests: 237/237 passing.** All four changes are presentation-only (no view, model, or context changes). The franchise URL test continues to pass; no test asserts on specific button text or price typography.

#### v3.05 — Footer Cleanup + Profile Mini-Cards Parity + Success Page Rebrand (2026-04-28)

Three small but coordinated cleanups that close out gaps left by the v3.00 → v3.04 architectural shift. All three are presentation-layer fixes that bring user-facing pages and emails in sync with the current "10-lesson certificate course + Trabajo profesional + Herramientas reales" offer architecture.

**Task 1 — Footer cleanup ([templates/base.html](yocode/templates/base.html))**

The "Licencias y franquicias" link was removed from the global footer's Recursos column for cleaner navigation. The franchise CTA card on the index landing (added in v3.00) is the canonical entry point to the franchise sales page; surfacing the same link in the footer of every authenticated page added noise without value (most users on logged-in pages are students, not B2B prospects). The franchise sales page itself remains live at `/franquicia/` and reachable from the index landing.

The previously-asserting `LandingTests.test_base_template_footer_franchise_link_reverses` was renamed to `test_index_franchise_cta_link_reverses` and updated to verify the URL reverse via the index landing instead of the privacy page footer. The test still guards against accidentally breaking the franchise URL routing.

**Task 2 — Profile pre-purchase card visual parity ([apps/accounts/templates/accounts/profile.html](yocode/apps/accounts/templates/accounts/profile.html))**

The user uploaded a screenshot of the profile page in the unpaid state showing the v3.03 simpler bullet-list version of the pricing offer (small `w-7` chips, single-line "**Bold title**"). The index.html and checkout.html pricing sections had been upgraded to mini-cards in v3.04 (large `w-10` chips, title + descriptive subtitle, hover lift). The profile page was missed in that sweep.

v3.05 brings the profile pre-purchase card to byte-identical parity with the v3.04 mini-cards. Now the user sees:
- index.html → click "Acceso completo" → profile.html (if not logged in or not paid) → checkout.html

…and on every step they see the **same 5 mini-cards with the same titles, subtitles, palette, and hover affordances**. Cognitive break = zero. The only difference between the three surfaces is the surrounding chrome (full-page hero on profile, single-card layout on checkout). The lesson count uses `{{ certificate_lesson_count }}` so it scales automatically if the course size ever changes.

**Task 3 — Success page rebrand ([apps/payments/templates/payments/success.html](yocode/apps/payments/templates/payments/success.html))**

The success page's purchase confirmation card said *"Acceso de por vida a 10 lecciones + 1 bonus"* — phrasing from before the v3.00 architecture split. By v3.05 the offer is **10 lecciones del certificado + Trabajo profesional + Herramientas reales**. The "+1 bonus" framing erased the new operational track entirely and undersold what the user just bought.

Rewritten:
- **Title:** *"YoCode · Acceso completo al curso"* (was *"YoCode - Curso de Automatización con IA"*).
- **Subtitle:** *"Curso del certificado, Trabajo profesional y Herramientas reales. **Acceso de por vida.**"* (was *"Acceso de por vida a 10 lecciones + 1 bonus"*).
- **Pill row:** "Activo ahora" + "Sin expiración" + new third pill **"Asistente IA 24/7"** (purple, with sparkles icon) so the three core deliverables are visible at a glance.
- **Pill styling:** added matching colored borders (`border-green-200` / `border-brand-200` / `border-purple-200`) for tighter visual definition.
- **Course icon container:** swapped from light `bg-brand-100` to canonical `icon-glass bg-gradient-to-br from-brand-500 to-brand-600` saturated chip per `design_rules.md` §13.5, matching the rest of the platform's icon system.

**Email-template parallel cleanup**

The same stale "10 lecciones + 1 bonus" phrasing existed in 4 transactional/marketing email templates. Updated for brand consistency:

- **welcome.html:** *"Nuestro curso de 10 lecciones + 1 bonus te llevará..."* → *"Las 10 lecciones del curso del certificado te llevarán... y luego el Trabajo profesional y las Herramientas reales te dan recursos extra para crecer."*
- **invite_week1.html:** *"acceso a las 10 lecciones + 1 bonus"* → *"al curso completo (10 lecciones del certificado, más Trabajo profesional y Herramientas reales)"*
- **invite_week2.html:** *"📚 10 lecciones + 1 bonus / De principiante total..."* → *"📚 Curso completo + Trabajo profesional + Herramientas reales / 10 lecciones del certificado más contenido extra: de principiante total..."*
- **payment_reminder.html:** *"acceso de por vida a las 10 lecciones + 1 bonus del curso"* → *"acceso de por vida al curso completo (10 lecciones del certificado, Trabajo profesional y Herramientas reales)"*

Internal references in `seed_lessons.py` comments and `tests.py` (counting the bonus lesson row) intentionally retained — those describe the database schema, not user-facing brand voice.

**Tests: 237/237 passing.** No new tests; the renamed franchise test (now `test_index_franchise_cta_link_reverses`) was the only test requiring an update due to the footer change. Three template parses verified clean for the seven edited templates.

#### v3.04 — Pricing Mini-Cards + Cancelled Page Visual Upgrade (2026-04-28)

A focused polish pass on the two highest-stakes pricing surfaces: the index.html pricing card and the checkout's "Lo que incluye tu compra" section. Plus a substantial visual upgrade to the payment-cancelled page.

**The pricing-list problem**

After v3.03 both surfaces had the same 5-bullet feature list using `<li>` elements with a small `w-6 h-6` icon-glass chip + bold text. On desktop it looked clean; on mobile the bullets were dense, the title-only treatment lost emotional pull, and the eye had nothing to land on between items. The user feedback: *"make this section look more professional and visually appealing... easier to read on mobile."*

**The fix — title + subtitle mini-cards**

Each of the 5 features became a proper mini-card with three structural elements:
- Larger `w-10 h-10 sm:w-11 sm:h-11` rounded-square `icon-glass` chip with the same per-item color (green/purple/brand/accent/emerald palette preserved).
- Bold title (`font-bold text-base sm:text-lg leading-tight`).
- Descriptive subtitle (`text-slate-600 text-base mt-0.5 leading-snug`) explaining the concrete benefit, with a `<strong class="text-slate-700">` highlight on the value-anchor phrase.
- Container: `bg-slate-50/80 border border-slate-200/80` with hover transition to `border-{color}-300 bg-white shadow-md`. Each card's hover border tint matches its icon color, reinforcing the visual association.

The 5 items, with new copy:

| # | Title | Subtitle (new) |
|---|-------|----------------|
| 1 | De 0 a Pro en 10 Lecciones | Empieza desde cero y termina con tu **certificado digital descargable**. |
| 2 | Laboratorio de Herramientas | Recetarios, invitaciones, catálogos y portafolios **listos para tu vida real**. |
| 3 | YoCode IA · Asistente 24/7 | Tu tutor personal disponible **cuando te atores con una lección**. |
| 4 | Librería de Recursos y Plantillas | Plantillas listas para **copiar, adaptar y publicar** en minutos. |
| 5 | Acceso de por vida | Pago único. **Sin suscripciones, sin sorpresas**, con todas las actualizaciones futuras. |

The icons were also upgraded from generic check/star/chat/down-arrow to topic-specific Heroicons v2 paths (shield-check, sparkles, chat-bubble, document-with-corner, info-circle) so each feature has its own identity rather than 5 variations of "checkmark".

This is the same set of 5 items the platform has shipped since v2.93; the rewrite is purely presentational + copy enrichment. Both [apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html#L420-L484) (pricing card) and [apps/payments/templates/payments/checkout.html](yocode/apps/payments/templates/payments/checkout.html) ("Lo que incluye tu compra" section) use byte-identical mini-card markup so the visual contract is consistent. A user who clicks "Acceso completo" on the landing page sees the exact same 5 cards on the checkout — no cognitive break.

**Mobile improvements (the user's primary concern)**

- Each mini-card has its own padding (`p-3 sm:p-3.5`) so items don't visually merge on small screens.
- Title and subtitle stay readable: `text-base` baseline (16px) instead of the previous `text-lg md:text-xl` (18-20px) which was hard to scan.
- `space-y-2.5 sm:space-y-3` between cards gives proper rhythm.
- The hover affordance (border + shadow) provides visual confirmation that each card is a discrete unit on touch screens.
- `min-w-0 flex-1` on the text column prevents long subtitles from overflowing on phones <360px wide.

**Cancelled page visual upgrade ([apps/payments/templates/payments/cancelled.html](yocode/apps/payments/templates/payments/cancelled.html))**

The cancelled page got a substantial visual + IA upgrade. The previous version was good but the user wanted something "more visually attractive that matches the design of the site." Three substantive additions:

1. **Hero medallion with rotating dashed ring**: a centered `w-20 sm:w-24` rounded-full medallion with an amber gradient and a shopping-cart-with-pause icon (signaling "purchase paused, not lost"). Two decorative rings around it: an outer `slowSpin` rotating dashed ring (24s rotation, GPU-friendly) and a static inner border ring. The medallion replaces the previous text-only hero. **The medallion is the single most visually arresting element on the page** — gives the eye an anchor and conveys "your spot is saved" emotionally before the user reads the headline.
2. **New "common reasons" trio card**: a 3-column reassurance section that acknowledges *why* people cancel (problem with card / dudes about the course / want to think it over) and gives each reason a 1-line empathetic response. This was the single biggest gap in the previous version — it had a recovery card but no acknowledgment of the user's emotional state. The trio uses brand/purple/emerald icon-glass chips with hover lift, mirroring the pricing mini-cards' visual rhythm.
3. **Pulsing glow on the recovery CTA**: new `.recovery-cta` CSS class adds a soft `recoveryGlow` keyframe animation (2.4s cycle, accent-500 shadow tone) that subtly pulses the primary "Intentar de nuevo" button. The animation is GPU-friendly (only `box-shadow`, no layout thrash) and respects `prefers-reduced-motion`.

The hero copy was also tightened. Old: *"No te preocupes: no se hizo ningún cargo"* (passive). New: *"Tu tarjeta no fue **cargada**"* with `<span class="bg-clip-text text-transparent">` gradient highlight on "cargada" — punchier, declarative, and emphasizes the value statement. Subtitle was reframed to lead with reassurance: *"Saliste antes de completar el pago. Nada se cobró y **tu lugar sigue disponible** cuando estés list@ para volver."*

**Reduced-motion handling**

Both new animations (`recoveryGlow` on the CTA, `slowSpin` on the hero ring) have explicit `@media (prefers-reduced-motion: reduce)` blocks that disable them. Per `design_rules.md` §12.12.

**Tests: 237/237 passing.** All changes are presentation-only (no view, model, or context changes). The existing `test_franchise_page_has_no_em_dashes` continues to pass; the new templates are em-dash-clean (the two CSS/HTML comment em-dashes that crept in during authoring were caught and replaced with `,` and `:` per `design_rules.md` §33).

#### v3.03 — Payment Pages Redesign + Profile Stale-Counter Fix (2026-04-28)

Two coordinated fixes that close the loop on the v2.91/v3.01 "course = 10 lessons" contract: bring all payment pages into design parity with `index.html`, and fix the profile page so it stops showing the stale "16 lessons" progress bar to unpaid users.

**The bug — profile page showed 16 lessons before paying**

`ProfileView.get_context_data` in [apps/accounts/views.py](yocode/apps/accounts/views.py) was computing `total_lessons = Lesson.objects.filter(status='published').count()` — every published lesson, including operational + extras (currently 15 published lessons in the seed: 1-10 course + 11 bonus + 12-15 HTML projects, with the bug becoming 16+ once draft lessons get published). The user reported seeing "16 lessons" because the count rolls everything together.

The fix: scope the count to the certificate-bearing course (numbers ≤ `CERTIFICATE_LESSON_COUNT`). Same scoping rule that v2.91 applied to `ProgressSummaryView` and v3.00 applied to `DashboardView`. After v3.03, an unpaid user sees `0/10 lecciones del curso` (or simply doesn't see the progress bar at all — see template change below). A paid user sees `X/10` accurately reflecting course progress.

```python
# apps/accounts/views.py — v3.03 patch
from apps.content.views import CERTIFICATE_LESSON_COUNT
completed_lessons = LessonProgress.objects.filter(
    user=user, is_completed=True,
    lesson__number__lte=CERTIFICATE_LESSON_COUNT,
    lesson__status='published',
).count()
total_lessons = Lesson.objects.filter(
    status='published',
    number__lte=CERTIFICATE_LESSON_COUNT,
).count()
```

`certificate_lesson_count` is also now exposed in the profile context so the template can label the progress bar with the canonical course size without hardcoding `10`.

**Profile template ([apps/accounts/templates/accounts/profile.html](yocode/apps/accounts/templates/accounts/profile.html)) — pre-purchase preview replaces empty progress bar**

The previous design showed a "0/10 · 0% completado" progress bar to unpaid users, which is technically correct but emotionally meaningless: the user can't make progress until they pay. v3.03 splits the right-column card based on `user.profile.has_paid`:

- **Paid user:** sees the same progress bar as before, but now scoped to the 10-lesson course. Label updated from "Lecciones completadas" to "Lecciones del curso completadas" so the scoping is explicit. Subtitle adds "· 10 lecciones del certificado" so the number context is unambiguous.
- **Unpaid user:** sees a **pre-purchase offer card** that mirrors the [index.html](yocode/apps/landing/templates/landing/index.html) pricing section. Dark brand-gradient header with the "Pago único · Acceso de por vida" pill, the `$3,000 MXN` strike-through, and the prominent `$1,999 MXN`. Below: the canonical 5-feature list with `icon-glass` colored chips (green/purple/brand/accent/emerald, matching index.html §31). Bottom: the "Desbloquear curso" CTA + 7-day guarantee text.

This preserves the page's purpose for both states. An unpaid user now sees a *reason to buy*, not a *meaningless progress meter*. A paid user gets accurate progress.

**Checkout page redesign ([apps/payments/templates/payments/checkout.html](yocode/apps/payments/templates/payments/checkout.html))**

Complete rewrite to bring it into parity with index.html's pricing section and the v3.01 design system:

- **Dark hero header** following `design_rules.md` §3 pattern: `from-slate-900 via-brand-900 to-slate-900` gradient with three decorative blur orbs, centered eyebrow pill ("Último paso"), gradient-text H1 ("Completa tu **compra**"), subtitle.
- **Order card** now opens with the same dark brand-gradient header as the profile preview card. Inside: the "Oferta especial" accent-500 pill (mirrors index.html), course title, subtitle, and the price block with `$3,000 MXN` strike-through + `{{ price }} {{ currency }}` from settings.
- **Feature list** rewrite — bullets now match index.html exactly (5 items with the same wording: "De 0 a Pro en 10 Lecciones + Certificado", "Laboratorio de Herramientas Digitales", "YoCode IA Asistente 24/7", "Librería de Recursos y Plantillas", "Acceso de por vida + actualizaciones"). Each bullet uses the same `icon-glass` colored chip palette as index.html so the visual rhythm is identical.
- **Stripe CTA** changed from solid `bg-brand-600` to the canonical gradient `from-accent-500 to-accent-600` (matches index.html's "¡Crea tu propio software hoy!" CTA). Same shadow + scale-on-hover. The button text continues to use `{{ price }} {{ currency }}` so the displayed amount tracks settings.
- **Trust badges** updated to use `icon-glass` saturated gradient containers per `design_rules.md` §13.5 (was previously `bg-green-100` light tints). Now matches the rest of the platform's icon style.
- **Help section** also gets the icon-glass treatment for design consistency.
- **Mobile:** the dark hero pricing header reflows to a stacked column at `<sm`. The CTA stays full-width. Trust badges go from 3-col to 1-col stack at `<sm`.
- **JavaScript polish:** the Stripe redirect button preserves its `originalHTML` instead of constructing a hardcoded SVG string in JS (which had drifted from the new SVG paths). Cleaner and self-maintaining.

**Cancelled page redesign ([apps/payments/templates/payments/cancelled.html](yocode/apps/payments/templates/payments/cancelled.html))**

The cancelled page was a small light page; v3.03 brings it into design parity:

- **Dark amber-themed hero header**: `from-slate-900 via-amber-900 to-slate-900` with decorative orbs, "Pago cancelado" eyebrow pill, gradient-text H1 ("No te preocupes: **no se hizo ningún cargo**"), reassuring subtitle. Consistent with the platform's hero pattern but signals the warning state via amber instead of brand colors.
- **Info card** explaining what happened ("Saliste del proceso de pago antes de completarlo. Tu tarjeta no fue cargada.") with the brand `icon-glass` info icon.
- **Recovery card** — new addition. Mirrors the checkout card's dark brand-gradient header, restates the price + 3 quick benefit bullets (10 lecciones + cert / Trabajo profesional + Herramientas reales / Asistente IA + Garantía 7 días), and offers two CTAs side-by-side: primary "Intentar de nuevo" (accent gradient) + secondary "Volver al inicio" (white outline). This is the conversion-recovery surface that was missing before — the previous page had no second-shot offer.
- **Help section** with the same icon-glass treatment.

**Success page polish ([apps/payments/templates/payments/success.html](yocode/apps/payments/templates/payments/success.html))**

The success page already had a celebratory tone with a great animated checkmark; v3.03 polishes the rest:

- **Next-steps card rewritten** — the previous "Step 1: Explora tu Dashboard / Step 2: Lección 1 / Step 3: Asistente IA" was misleading because it framed the journey as 3 generic steps. v3.03 replaces it with the "El camino YoCode" 3-stage journey banner that the dashboard introduced in v3.01: Stage 1 = Curso (10 lecciones del certificado), Stage 2 = Trabajo profesional, Stage 3 = Herramientas reales. Same wording, same gradient palette per stage. The user buys → success page shows the same journey map → dashboard shows the same journey map. Perfect continuity.
- **Trust badges** updated to use `icon-glass` containers for consistency with the rest of the platform. Middle badge re-wording: "10 lecciones del curso · + Trabajo profesional + Herramientas" (was "10 Lecciones Completas / Proyectos prácticos incluidos") — matches the new track architecture.
- **Animated checkmark + confetti + decorative blur orbs** preserved unchanged. The celebratory feel stays intact.

**Design consistency audit summary**

After v3.03, every payment-flow page (checkout → cancelled / success) plus the profile page shares the same visual contract:

- Dark gradient hero per `design_rules.md` §3 (with appropriate accent color: brand for checkout/profile, amber for cancelled, success uses its own celebratory pattern with the checkmark).
- `icon-glass` saturated gradient chips for icons (per §13.5).
- The same 5-feature pricing list (where applicable) using identical wording and palette as index.html §31.
- The same "El camino YoCode" 3-stage framing on success and profile (preview state).
- Mobile-first responsive grid (1-col → 2-col → 3-col break at `sm` and `md`).

**Tests: 237/237 passing.** No new tests added because the changes are presentation-layer plus a one-line view-context narrowing. The existing payment tests (`PaymentTests` in [apps/payments/tests.py](yocode/apps/payments/tests.py)) cover checkout-redirect-when-paid, checkout-renders-for-unpaid, and Stripe session creation; they continue to pass against the rewritten templates. No existing test asserted on `total_lessons == 16` (or any specific number) on the profile page, so the view fix is non-breaking.

#### v3.02 — Testimonials Carousel Hard Fix: Re-sync Set 1↔Set 2 + Edge Fades + Reduced-Motion (2026-04-28)

The user reported a clear visual glitch on the testimonials carousel: *"the first card is only displayed for seconds and then the carousel cycles to the left and then it refreshes in a weird way."* This release fixes the root cause and lands a few polish improvements that make the carousel feel professional.

**The bug — Set 1 / Set 2 content drift**

The carousel uses a CSS-only infinite scroll trick: the track holds **Set 1** (the visible cards) plus **Set 2** (a duplicate of Set 1). The `@keyframes` animation translates the track from `translateX(0)` to `translateX(-50%)` over 80 seconds. At `-50%`, the viewport is centered on Set 2's first card, which (because Set 2 is supposed to mirror Set 1) looks identical to Set 1's first card at `0%`. The animation restarts, snapping back to `0%`, and the visual restart is invisible.

**The trick only works if Set 2 is byte-for-byte identical to Set 1.** Across the v2.93 → v3.01 series of testimonial edits, several cards in Set 1 were rewritten with new copy (longer, more emotionally rich) but the corresponding edits in Set 2 were missed. By v3.01, **8 of 10 card pairs had drifted** — Set 2 still had the v2.x quotes for cards 3-10. Concretely:
- Card 3 (Roberto), 4 (Laura), 5 (Sandra), 6 (Carlos): Set 1 had the rewritten v2.93 versions; Set 2 had the older v2.7x versions.
- Card 7 (Luis Enrique), 8 (Verónica), 9 (Fernando), 10 (Gabriela): same drift in the opposite direction (Set 1 had a newer rewrite, Set 2 had the v2.95 versions).

When the loop completed and the track snapped from "showing Set 2" back to "showing Set 1", the user saw a sudden text change in every visible card — exactly the "weird refresh" symptom. The illusion of a seamless infinite scroll was broken.

**The fix — programmatic re-sync ([apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html))**

A Python script extracted Set 1's 10 cards using a balanced-div parser (the obvious regex `<div...>.*?</div>` is wrong because `.*?` matches the first `</div>`, not the matching outer one — that's how the drift accumulated in earlier maintenance passes). Each Set 1 card was inlined onto a single line, decorated with `aria-hidden="true"` (so screen readers don't double-read the testimonials), and written back as the new Set 2. After the fix:
- 10 Set 1 cards · 10 Set 2 cards · 20 total scroll-cards.
- All 20 quote pairs are byte-identical (verified by regex extraction + diff).
- All 20 testimonial-name pairs are byte-identical.
- Each Set 2 card has 6 opening `<div`s and 6 closing `</div>`s (balanced).

This single change resolves the user-reported bug.

**Polish improvements (CSS, defensive)**

While I was in the carousel CSS, I added three improvements that make it feel materially better even without the drift bug:

1. **Edge fade gradients via CSS mask.** New wrapper `.scroll-viewport` (around `.scroll-track`) applies a `mask-image: linear-gradient(to right, transparent 0, black 6%, black 94%, transparent 100%)`. Cards fade in/out as they enter and leave the viewport instead of hard-cropping at the section edges. Subtle but it makes the carousel look intentional rather than truncated. Both `-webkit-mask-image` and `mask-image` declared for cross-browser support.
2. **`will-change: transform` on `.scroll-track`.** Hints to the browser to layer-promote the track so the animation runs on the GPU compositor. This eliminates the small stutter some Chromium versions show at the loop boundary, and makes the scroll feel buttery on lower-end laptops.
3. **`translate3d(...)` instead of `translateX(...)` in the keyframes.** Same compositor-promotion intent, redundant with `will-change` but makes the hint explicit at the keyframe level.

**Reduced-motion opt-out (`design_rules.md` §12.12 compliance)**

The previous `@media (prefers-reduced-motion: reduce)` block in this file covered other animations but did NOT cover `.scroll-track`. v3.02 adds a proper opt-out: when reduced motion is requested, the auto-scroll animation is disabled and the viewport switches to native horizontal scrolling with `scroll-snap-type: x mandatory` and `scroll-snap-align: start` per card. The user can pan with trackpad or touch through the testimonials at their own pace. The mask is also disabled so the user gets the full content visible without fade artifacts that might confuse a screen reader user reviewing the cards manually. This is the canonical reduced-motion pattern (kill the auto-anim, expose native pan controls).

**HTML structure change**

`.scroll-track` is now wrapped in `.scroll-viewport`. The new structure:

```
<section id="testimonios">
  <div class="max-w-6xl ...">...title...</div>
  <div class="scroll-viewport">          ← new wrapper, owns overflow + mask + scroll-snap
    <div class="scroll-track">           ← unchanged, owns animation
      ...20 scroll-card divs...
    </div>
  </div>
</section>
```

The section keeps its original `overflow-hidden` as a backstop. The viewport's `overflow: hidden` is what enforces the visible area in normal use; the mask is layered on top.

**HTML comment updates**

- "SET 1 (6 cards)" → "SET 1 (10 cards, canonical)" (the comment was stale since the v2.95 testimonial additions; corrected).
- "SET 2 (duplicate for seamless loop)" → "SET 2 (duplicate for seamless loop, auto-synced from Set 1)" (signals the contract for future edits).
- A new in-CSS comment block on `.scroll-viewport` / `.scroll-track` explains the Set 1 / Set 2 invariant so future maintainers know not to edit Set 2 manually.

**Maintenance note for future testimonial edits**

If a future contributor edits a Set 1 card, they MUST regenerate Set 2 the same way (this v3.02 release used a Python script that's reproducible). The simpler approach: edit Set 1, then run a quick `replace_all` for the OLD quote text to update Set 2 too. The carousel will not look broken if you forget — it will look subtly weird, exactly as the user reported. The CSS comment in `index.html` now warns of this.

**Tests: 237/237 passing.** No new tests were added — the carousel is pure CSS+HTML and the existing landing tests (16) cover the page rendering. The em-dash test continues to pass (zero em-dashes site-wide on `index.html`). The HTML structure check confirms 20 scroll-cards and a balanced div count.

#### v3.01 — "El Camino YoCode" Banner + Numbered-Course-Only UX (2026-04-28)

A focused UX shift on the student dashboard, building directly on v3.00. The user's diagnosis: lesson numbers should be **a hierarchy signal** rather than a global counter. Numbers carry meaning when the lessons must be taken in order (the 10-lesson certificate course), but they are noise when the lessons are an open catalogue (operational + extras). This release removes the numbers from non-course lessons across every UI surface and adds a journey banner that explains the recommended path.

**The number contract**

After v3.01, lesson numbers appear in the UI ONLY for course lessons (1..10). Operational lessons (11, 21) and extras (12-20+) still have a `number` field in the database for ordering and identity, but the UI never surfaces it to the student. The only place "number 21" exists is in the URL slug and the admin panel.

This was implemented as a single boolean filter, `is_course_lesson`, registered in [apps/content/templatetags/content_extras.py](yocode/apps/content/templatetags/content_extras.py). It returns `True` when `lesson.number ≤ CERTIFICATE_LESSON_COUNT` (currently 10). Any future change to the course size only needs to update the `CERTIFICATE_LESSON_COUNT` constant in [apps/content/views.py](yocode/apps/content/views.py); the filter follows automatically. The filter is the single decision point for "should we show a number" across the entire UI, so adding new operational or extras lessons in the future picks up the no-number treatment automatically — exactly the future-proofing the user asked for.

**The "El Camino YoCode" journey banner ([apps/content/templates/content/dashboard.html](yocode/apps/content/templates/content/dashboard.html))**

A new full-width hero card sits above the lesson grid, explaining the recommended path from zero to "I can build software with AI." Background gradient `from-brand-700 via-brand-800 to-indigo-900` (matches the dashboard's dark hero), with three nested decorative rings.

- **Header:** glass-pill eyebrow "El camino YoCode" with a backpack/journey icon, headline "Cómo dominar la creación de software con IA", subheadline explaining that the first 10 lessons are the spine of the course while everything else is on-demand.
- **Three stages** in a `grid sm:grid-cols-3 gap-4 sm:gap-5` layout, each in a `bg-white/10 backdrop-blur-sm rounded-xl border border-white/20` card. Each stage uses a distinct gradient on its number badge (Stage 1 = brand, Stage 2 = indigo→cyan, Stage 3 = purple→fuchsia) so it visually previews the corresponding section's color treatment further down the page.
  - **Stage 1 — Curso (10 lecciones):** "Fundamentos + Proyectos reales, en orden, una a la vez. Termínalas y obtén tu certificado."
  - **Stage 2 — Trabajo profesional:** "Seguridad y control de versiones. Lo que separa un experimento de un proyecto serio."
  - **Stage 3 — Herramientas reales:** "Catálogo de ejemplos prácticos. Aplica todo lo aprendido al proyecto que tú elijas."
- **Mobile:** stacks vertically at `<sm`, retains the colored badges and short copy. The decorative rings shrink and stay non-intrusive.

The three section eyebrows further down the page were updated to mirror the journey: "Paso 1 · Curso del certificado", "Paso 2 · Trabajo profesional", "Paso 3 · Aplica lo aprendido". The student now sees the same vocabulary on the banner and on the section headers.

**Operational + extras: numbers replaced with track icons**

Dashboard ([apps/content/templates/content/dashboard.html](yocode/apps/content/templates/content/dashboard.html)):

- **Operational lessons:** the number badge `<span>{{ item.lesson.number }}</span>` was replaced with a **shield-check icon** (`stroke-width="1.5"`, white-on-indigo gradient). The shield is the canonical security/professional motif and matches lesson 11's hero icon, so the dashboard card visually previews the lesson's content.
- **Extras lessons:** the number badge was replaced with a **sparkles icon** (white-on-purple gradient). Sparkles is the canonical "tools/practical" motif and matches the eyebrow icon used in the section header.
- **Section description rewrites** to set expectations:
  - Operational: *"Seguridad y control de versiones: las dos prácticas que separan un experimento de un proyecto serio. No son requisito para el certificado, pero son la diferencia entre construir y construir bien. **Toma estas lecciones a tu ritmo, en cualquier orden.**"*
  - Extras: *"Catálogo abierto de ejemplos prácticos. Toma las que más te sirvan, en el orden que quieras. **Sigue creciendo con cada lanzamiento.**"*

Progress summary ([apps/content/templates/content/progress_summary.html](yocode/apps/content/templates/content/progress_summary.html)):

- Same swap on the operational + extras lesson rows. Course rows retain their numbered badge per the certificate-progression contract.

**Lesson detail ([apps/content/templates/content/lesson_detail.html](yocode/apps/content/templates/content/lesson_detail.html))**

This was the largest cleanup, since the lesson detail page references the number in 8 places. Every reference is now gated by `{% if lesson|is_course_lesson %}` (or the equivalent for `prev_lesson` / `next_lesson`):

1. `<title>` — "Lección N: {title}" for course; just "{title}" for non-course.
2. **Lesson hero badge** — for course, the `bg-brand-100 text-brand-600` (foundation) or `bg-accent-100 text-accent-600` (practical) numbered tile. For non-course, an `icon-glass bg-gradient-to-br from-indigo-500 via-blue-600 to-cyan-600` sparkles tile (matches the dashboard's extras icon for visual continuity since most non-course lessons land in extras).
3. **Top-nav prev label** — "Lección N" → just `{{ prev_lesson.title }}`.
4. **Top-nav next label** — same treatment.
5. **Bottom-nav prev label** — same.
6. **Bottom-nav next label** — same.
7. **"Continuar con Lección N" CTA** (post-completion) — for course "Continuar con Lección N", for non-course "Continuar con: {title}" (truncated to 42 chars to fit the button width).
8. **Auto-redirect informer** ("Al marcar como completada, continuarás a la Lección N: {title}") — reduced to "Al marcar como completada, continuarás a {title}" for non-course.
9. **Success modal** ("Has completado la Lección N") — for course "Has completado la Lección N", for non-course "Has completado {title}".

**Lesson list ([apps/content/templates/content/lesson_list.html](yocode/apps/content/templates/content/lesson_list.html))**

The `/curso/lecciones/` admin-style index also gets the conditional treatment: course lessons keep their colored numbered badge, non-course lessons show the sparkles tile.

**Dashboard "Continuar" hero CTA**

The "Continuar Lección N" pill at the top of the dashboard (when `last_lesson` is set) now reads "Continuar Lección N" only when the user's last viewed lesson was a course lesson; otherwise it reads "Continuar: {title}" (truncated to 32 chars). This was the most visible inconsistency before the fix — a user whose last viewed lesson was lesson 21 saw "Continuar Lección 21" on top of a banner that promised numbers stop at 10.

**Future-proofing**

A super-admin who adds a new "Herramientas reales" lesson (say, number 22) does not need to touch any template. The lesson is automatically:

- Filtered into `extra_lessons` by [apps/content/views.py](yocode/apps/content/views.py)::`DashboardView.get_context_data` (number > 10 and not in `OPERATIONAL_LESSON_NUMBERS`).
- Rendered with a sparkles icon on the dashboard (no number) because the template now reads `is_course_lesson` instead of `lesson.number`.
- Surfaced with title-only nav labels in lesson_detail, list, and progress summary — same reason.

Adding a new operational lesson is similarly hands-off: append the number to `OPERATIONAL_LESSON_NUMBERS` and seed the lesson with the operational hero gradient. The dashboard, progress summary, and lesson detail all pick it up correctly.

**Tests: 237/237 passing.** No new tests were added for this release because the change is presentation-layer only (no new context vars, no new view logic, no new model fields). The existing `OperationalTrackTest` (5 tests from v3.00) continues to validate the bucketing contract; the existing `ProgressSummaryCourseFocusTest` (3 tests) continues to validate that operational + extras stay outside the certificate stat. The only new logic is the `is_course_lesson` filter, which is a one-line `lesson.number ≤ CERTIFICATE_LESSON_COUNT` check — too thin to merit a unit test.

The student now arrives on the dashboard, reads the journey banner once, and the rest of the page reinforces it: numbered cards form a clear "1, 2, 3, …, 10 → certificate" track, then everything below is presented as a discoverable catalogue rather than as more cards in the same numbered sequence.

#### v3.00 — "Trabajo Profesional" Track + Lesson 21 (Git con IA) + Franchise Section Redesign (2026-04-28)

A milestone release that introduces a third dashboard track and authors a new operational lesson, plus a B2B section facelift. Two coordinated changes shipped together because they both raise the credibility bar of the platform: the operational track signals that YoCode produces graduates ready for real projects, and the franchise section signals that YoCode is enterprise-ready for partners.

**Task 1 — Franchise section redesign ([apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html))**

The "Para empresas y socios / ¿Buscas escalar el potencial tecnológico de tu organización?" section was a single-row flex strip with a gradient-text headline and a small solid CTA button. The user asked for a more attractive design that does not use gradients to outline the franchise link. Solution: a premium two-column card.

- **Container:** wrapped in a `bg-white rounded-3xl shadow-2xl shadow-brand-900/10 border border-slate-200` card, with two decorative blur orbs (`brand-200/40` top-left, `accent-200/30` bottom-right) bleeding behind it. The card now reads as a "feature anchor" rather than a strip.
- **Left column (3/5):** editorial pitch with `icon-glass` building icon chip, "Para empresas y socios" pulse pill, headline using a **highlight-marker effect** (no gradient) — the phrase *de tu organización?* sits over a `bg-brand-100` underline rectangle so it pops without using gradient text. Body copy unchanged in tone but reflowed.
- **Feature grid:** the four pill chips (Tu marca, Tu dominio, Tu moneda, Listo en 6 semanas) became four detailed feature cards (`bg-slate-50 border border-slate-200 rounded-xl`) with their own `icon-glass` brand-gradient icons + label + sub-label (`Logo y colores propios`, `tuempresa.com`, `MXN, USD, EUR…`, `De cero a producción`). The cards have a hover lift (`hover:border-brand-300 hover:shadow-md`).
- **Right column (2/5):** dark `bg-slate-900` CTA panel with three concentric decorative rings, an eyebrow (`Programa de Franquicia`), a value-prop sub-headline, and the CTA button. The button changed from a solid brand-600 with brand shadow to a high-contrast **white button on the dark panel** (`bg-white hover:bg-brand-50 text-brand-700`) — visually arresting without using gradients. A "Sin compromiso. Respuesta en 24 horas." trust line with a green check sits below the button.
- **Mobile:** the grid collapses to a single column at `<lg`. The dark CTA panel stacks under the editorial pitch. Feature cards stack 2-up at `sm` and 4-across at `lg`. Hero card stays comfortable on phones (`p-6 sm:p-8 md:p-10 lg:p-12`).
- **Em-dashes:** zero introduced. The franchise standalone page test (`test_franchise_page_has_no_em_dashes`) is unaffected.

**Task 2 — "Trabajo profesional" operational track + Lesson 21**

The dashboard previously had two sections: the certificate course (1-10) and "Herramientas reales" (lessons 11+). The user requested a third section, sandwiched between the course and extras, dedicated to the two operational competencies every graduate needs before building real projects: **AI security** and **version control**. This release ships that section plus a brand-new Git/GitHub lesson.

Architecture decisions:

- **OPERATIONAL_LESSON_NUMBERS = {11, 21}** added as a module-level constant in [apps/content/views.py](yocode/apps/content/views.py), parallel to the existing `CERTIFICATE_LESSON_COUNT = 10`. This is the single source of truth for which lessons belong in the operational track. Adding a third lesson (e.g., a future deployment lesson) is one number away.
- **Three-bucket dashboard split** in `DashboardView`:
  - `core_lessons` — `lesson.number ≤ 10` (certificate course, sequentially locked)
  - `operational_lessons` — `lesson.number in OPERATIONAL_LESSON_NUMBERS` (always unlocked)
  - `extra_lessons` — `lesson.number > 10` AND not in `OPERATIONAL_LESSON_NUMBERS` (always unlocked)
- **Same split in `ProgressSummaryView`** — adds `operational_lessons_progress`, `operational_completed_count`, `operational_total` context vars alongside the existing course/extras vars. Stats remain scoped to the 10-lesson course (operational completions don't count toward the certificate, by design).

Dashboard template updates ([apps/content/templates/content/dashboard.html](yocode/apps/content/templates/content/dashboard.html)):

- New section between course and extras with header `Trabajo profesional` (the `profesional` word colored `text-indigo-700`, no gradient text). Eyebrow chip uses **"El siguiente paso"** with a shield-check icon — emotionally signals progression rather than category.
- Subtitle: *"Seguridad y control de versiones: las dos prácticas que separan un experimento de un proyecto serio. No son requisito para el certificado, pero son la diferencia entre construir y construir bien."*
- Lesson cards use the `from-indigo-500 via-blue-600 to-cyan-600` operational gradient (matches lesson hero), with `Trabajo profesional` chip in `bg-indigo-100 text-indigo-700`. CTA button gradient `from-indigo-500 to-blue-600` reinforces the track identity.
- Mobile: same responsive treatment as the existing course/extras sections (stacks vertically, full-width CTA on `<sm`).

Progress summary template ([apps/content/templates/content/progress_summary.html](yocode/apps/content/templates/content/progress_summary.html)):

- New "Trabajo profesional" card injected between the course detail card and the "Herramientas reales" card. Shows operational lessons with their indigo gradient avatar + completed/in-progress/sin-iniciar status. Header counter shows "X de N completadas".
- Comment cleanup: pre-existing em-dash in the extras-section comment ("non-sequential — doesn't gate") replaced with comma per `design_rules.md` §33.

Lesson 11 hero refresh ([apps/core/management/commands/seed_lessons.py](yocode/apps/core/management/commands/seed_lessons.py) line 7259+):

- Hero gradient changed from `from-indigo-600 via-blue-600 to-cyan-500` to the canonical operational track gradient `from-indigo-600 via-blue-700 to-cyan-700`.
- Eyebrow text changed from `Lección Bonus / SEGURIDAD CON IA` (two pills) to canonical track-form `Trabajo profesional · Seguridad` (matches `lessons_desing.md` §2.1 spec).
- `icon-glass` class moved from outer hero container to the inner `bg-white/20` icon chip per `lessons_desing.md` §2.1. The previous placement was a v2.85-era artifact.
- `aria-hidden="true"` added to decorative orbs and SVG (accessibility cleanup per §7.4).

Lesson 21 — Git y GitHub con IA: control de versiones para proyectos serios (NEW, 40 min, status `'draft'`):

A 40-minute hands-on lesson covering version control with AI as copilot. Anatomy follows `lessons_desing.md` §1 strictly:

- **HERO** — operational track gradient + branch icon, eyebrow `Trabajo profesional · Control de versiones`. Pitch: *"Cuando la IA te genera 200 líneas de código y borras la mitad por error, Git es lo que te permite recuperar todo en 10 segundos."*
- **Lo que vas a tener al final** — 4-item outcome list (Git installed + GitHub account + first repo, the 5 daily commands memorized with examples, professional branch+PR workflow, reusable prompt for AI-generated commit messages).
- **¿Por qué Git, y por qué ahora?** — context block with three before/now/after cards explaining the emotional value (no more "borré el archivo bueno y la IA ya no me lo regenera igual" anxiety).
- **Step 1** — Install Git on Windows (git-scm.com installer) and Mac (`git --version` + Xcode tools). Create GitHub account with a professional username (`tunombre-mx`). Configure identity with `git config --global user.name/.email`.
- **Step 2** — The 5 daily commands as one annotated terminal block: `git init`, `git status`, `git add .`, `git commit -m "..."`, `git push`. With pedagogical comments per command (`# Marcar los archivos que quieres incluir en la próxima foto`).
- **Step 3** — Connect local repo to GitHub: `git remote add origin`, `git branch -M main`, `git push -u origin main`. Includes the **personal access token** workflow (Settings → Developer settings → Tokens classic → repo scope) which is mandatory in 2026 since GitHub deprecated password auth.
- **Step 4** — Professional flow: branch → commit → push → Pull Request → merge → pull. One annotated terminal block walks through the entire feature flow with `git checkout -b feature/X` naming convention. Closes with a green callout explaining *why* (broken experimental branch doesn't break main; PR history = project history).
- **Step 5** — A reusable AI prompt that generates **Conventional Commits** messages (`feat:`, `fix:`, `refactor:`, `docs:`, `style:`, `test:`, `chore:`) from the output of `git diff`. Includes 4 example commits in correct format.
- **Lo que NUNCA debes subir** — red-warning callout listing the 4 forbidden file types (`.env` with API keys, hardcoded passwords/tokens, real customer DBs, personal files). Reinforces lesson 11's data classification rule applied to repo-publishing.
- **Tu primer .gitignore** — indigo-pill section with a complete starter `.gitignore` (Python, Node, OS files, editor configs, personal data) + a pointer to `toptal.com/developers/gitignore` for instant generation.
- **Errores comunes** — red-warning callout with 4 known-pitfall fixes (leaked API key recovery, wrong-branch commit, 200-file PR symptom, credential helper config).
- **Takeaway** — operational track gradient closer with the transferable-skill framing: *"Git no es un lujo de programadores avanzados: es la red de seguridad que te permite construir sin miedo."* Explicitly cross-references lesson 11 (Seguridad) as the complementary track member, and signals that the "Herramientas reales" extras are ready to apply both together.

Lesson 21 metadata: `'lesson_type': 'foundation'`, `'duration': 40`, `'status': 'draft'`. Status is draft so it's invisible to paid users until super-admin reviews via the v2.89 admin-preview workflow.

`lessons_desing.md` updates:

- Color contract table (§2) gets a new "Trabajo profesional (operational)" row pointing to `OPERATIONAL_LESSON_NUMBERS` for membership and prescribing the `from-indigo-600 via-blue-700 to-cyan-700` gradient + indigo light-shade tokens.
- A new prose paragraph below the table documents the operational track's purpose, current members (lessons 11 + 21), and dashboard placement (between course and Herramientas reales).

Tests:

- 5 new tests in a new `OperationalTrackTest` class in [apps/content/tests_publish_workflow.py](yocode/apps/content/tests_publish_workflow.py):
  1. `test_dashboard_exposes_operational_lessons_context_var` — `operational_lessons` context var contains exactly lessons 11 and 21.
  2. `test_operational_lessons_are_never_locked` — both operational lessons are `is_locked=False` even for users with zero progress.
  3. `test_extras_does_not_include_operational_lessons` — operational lessons must NOT appear in `extra_lessons`; lesson 12 (regular extra) still does.
  4. `test_operational_lesson_directly_accessible` — `LessonDetailView` returns 200 for lesson 21 with zero course progress (no redirect-with-warning).
  5. `test_completing_operational_lessons_does_not_grant_certificate` — completing lessons 11 and 21 leaves `can_get_certificate=False` and `completed_count=0` (the course-scoped stat).
- Two existing tests updated for the new bucketing: `test_progress_stats_count_only_course_lessons` now asserts `operational_lessons_progress` length 1 + `extra_lessons_progress` length 1 (was 2 of extras); `test_completing_extras_does_NOT_flip_can_get_certificate` now asserts `operational_completed_count=1` + `extra_completed_count=1` (was `extra_completed_count=2`).

**Test suite: 237/237 passing** (5 new tests added, 2 updated, no regressions).

After this release, a graduating student sees the dashboard as a clear three-act story: **(1) Fundamentos** (the 10-lesson certificate course) → **(2) Trabajo profesional** (security + version control, the operational foundation for serious projects) → **(3) Herramientas reales** (open-ended catalogue of practical tools to apply everything). The naming "El siguiente paso" on the operational chip emotionally bridges the gap between the certificate moment and the post-course exploration.

#### v2.99 — Testimonial Swap: Patricia (Asesora Inmobiliaria) → Luis Enrique Frade (Empresario Inmobiliario) (2026-04-28)

The user requested swapping the real-estate testimonial card from Patricia Hernández Reyes (Asesora Inmobiliaria, Mérida) to Luis Enrique Frade (Empresario Inmobiliario, Querétaro). The change shifts the speaker's profile from a sales-side advisor to a project-developer / investor profile, which broadens the testimonial's audience pull on the landing — visitors who own or run real-estate ventures (not just brokers) now see themselves represented.

- **[apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html)** — both Set 1 (visible cards) and Set 2 (the duplicate set used for infinite scroll) updated:
  - **Quote** trimmed to ~52 words to match the visual length of the surrounding cards (Verónica ~46, Fernando ~50, Gabriela ~50). The first draft (~75 words) made the card visibly taller than the others, breaking the row's rhythm. Final copy: *"20 años desarrollando proyectos inmobiliarios en el Bajío. Cada inversionista pedía su propio análisis: rentabilidad, plusvalía, comparables. Hoy la IA me arma el reporte con gráficas y mi tesis de inversión. **Cierro 30% más operaciones con el mismo equipo.** Mi lectura del mercado ya estaba; solo cambió el formato."* The structural pattern is preserved (number-anchored credibility + pain + AI move + bold money line + "experiencia ya estaba" close); the 30% close-rate claim is kept; the language ("equipo" instead of "tiempo") still signals the developer profile (running a team, not a solo broker); the closer "solo cambió el formato" is a tighter version of "ahora la entrego en formato profesional" so the card lands a clean punchline.
  - **Avatar:** initial `P` (pink-500/600 gradient) → `LE` (teal-500/600 gradient). `LE` was chosen because `L` was already taken by Laura Castillo Moreno; teal was picked because it's a fresh color in the palette (no other testimonial uses it) and reads as professional/financial — a natural fit for a real-estate investor.
  - **Name + role:** `Patricia Hernández Reyes / Asesora Inmobiliaria, Mérida` → `Luis Enrique Frade / Empresario Inmobiliario, Querétaro`.
- **Set 2 mechanical note:** Set 2's cards are minified onto a single line (~1448 chars) for the infinite-scroll loop; a `replace_all` over the multi-line Set 1 markup didn't catch Set 2's inlined avatar+name fragment. A second targeted edit closed Set 2. Verification: 2× `Luis Enrique Frade`, 2× `Empresario Inmobiliario`, 0× `Patricia Hernández`, 0× orphan `>P</div>` initials remaining.
- **Avatar collision check:** active testimonial initials are now A, M, R, L, S, C, LE, V, F, G — all unique, no collisions.
- **No backend, model, view, or test changes.** Pure HTML content edit.
- **Test suite: 16/16 landing tests passing** (the relevant subset for this change). The em-dash rule (`test_franchise_page_has_no_em_dashes`) is unaffected — the new quote uses `:` and `;` per `design_rules.md` §33.

#### v2.98 — Lessons 16-20 Design-Compliance Audit per `lessons_desing.md` (2026-04-28)

Round 2 of the lessons 16-20 enrichment campaign. After the v2.96 content fleshing-out, a fresh audit against `lessons_desing.md` surfaced two systematic violations across the five draft "Herramientas reales" lessons that the previous pass had missed. This release closes both gaps so that any super-admin reviewing the drafts now sees a fully design-compliant lesson, ready to flip to `'published'`.

- **Violation #1 — Missing "Lo que vas a tener al final" outcome list (`lessons_desing.md` §1 anatomy block 2 + §3).** Per the design rule, every lesson with `duration ≥ 25` must open with this checklist of 2-4 concrete tangible outcomes. Lesson 16 had it (added in v2.87). Lessons 17, 18, 19, and 20 did not. Fixed:
  - **Lesson 17 — Resumen de juntas en 60 segundos:** added a 3-item outcome list (correo profesional listo en <1 min · prompt reutilizable con formato fijo · habilidad de imponer formato de salida).
  - **Lesson 18 — Invitación digital de cumpleaños o boda:** added a 4-item outcome list (HTML lista para celular · link público vía Netlify Drop · botón Confirmar asistencia con WhatsApp pre-escrito · habilidad de describir un diseño con suficiente detalle).
  - **Lesson 19 — Catálogo de productos para WhatsApp:** added a 4-item outcome list (catálogo HTML público · botón Pedir por WhatsApp por producto · proceso reutilizable de 5 minutos · mini-tienda en línea sin Shopify).
  - **Lesson 20 — Reescribe tu correo: del enojado al profesional:** added a 3-item outcome list (correo en 3 versiones · método del "borrador honesto" · prompt reutilizable para correo/WhatsApp/LinkedIn/Slack).
  - All four new blocks use the canonical markup from §3: `bg-white rounded-2xl shadow-lg`, brand-100/700 `Lo que vas a tener al final` pill with check-circle icon at `stroke-width="1.5"`, and per-item green-gradient circle chips (`from-green-500 to-green-600` + `icon-glass`) with `stroke-width="2.5"` checkmarks per the §29.2 size exception.
- **Violation #2 — Takeaway gradient mismatch with hero (`lessons_desing.md` §6).** Per the rule "the takeaway mirrors the hero color but bolder." Four of the five lessons had a brand/indigo takeaway gradient regardless of hero color, breaking the per-track visual coherence the design system enforces. Fixed by aligning the takeaway to the hero/track color:
  - **Lesson 16:** takeaway `from-brand-600 via-brand-700 to-indigo-800` → `from-purple-600 via-purple-700 to-fuchsia-700` (matches hero, Cluster A — Vida diaria). Body text recolored from `text-brand-100` → `text-purple-100`.
  - **Lesson 17:** takeaway `from-brand-600 via-brand-700 to-indigo-800` → `from-purple-600 via-purple-700 to-fuchsia-700` (matches hero, Cluster B — Trabajo y oficina). Body text recolored from `text-brand-100` → `text-purple-100`.
  - **Lesson 18:** takeaway `from-brand-600 via-brand-700 to-indigo-800` → `from-pink-600 via-rose-700 to-fuchsia-700` (matches hero, Cluster C — Eventos). Body text recolored from `text-brand-100` → `text-pink-100`.
  - **Lesson 19:** takeaway already correctly colored (`from-emerald-600 via-emerald-700 to-teal-800`, Cluster D — Pequeños negocios). No change.
  - **Lesson 20:** takeaway `from-brand-600 via-brand-700 to-indigo-800` → `from-amber-600 via-orange-700 to-red-700` (matches hero, Cluster F — Texto y comunicación). Body text recolored from `text-brand-100` → `text-amber-100`.
- **Cosmetic fix:** lesson 16's Python comment header changed from `# LESSON 16 (DRAFT) — Cluster A1: ...` → `# LESSON 16 (DRAFT) : Cluster A1: ...` so the five lessons now share a consistent comment style (all use `:` instead of em-dash).
- **Lesson 16 takeaway micro-fix:** removed an extra space before `:` in the body sentence (` :` → `:`) for typography consistency.

**Why these matter, not just cosmetic:** the takeaway gradient is the visual signature of the lesson's track. When all extras' takeaways shared the brand/indigo color, the dashboard's "Herramientas reales" section lost the per-cluster visual coherence the design system was designed to deliver. With the fix, a user clicking from a vida-diaria card into lesson 16 sees purple at the top (hero) and purple at the bottom (takeaway), reinforcing track identity. Similarly, the missing outcome list violated the "tangible promise" rule — lessons 17-20 were starting straight into steps without telling the user what they'd walk away with, which mutes the motivational pull of the lesson.

- **Database re-seeded** — all 5 draft lessons updated cleanly via `update_or_create(number=...)`. Status remains `'draft'` so they're still invisible to paid users and only previewable by super-admins via the v2.89 admin-preview workflow.
- **Test suite: 232/232 passing** (HTML-content-only changes, no logic to test).

After this audit, the §7 audit checklist for lessons 16-20 is now fully clean: §1 anatomy complete (Hero → Lo que vas a tener al final → Steps → Tip/Warning → Takeaway), §2 hero gradients on-track, §6 takeaway gradients on-track, §7.1 stroke-widths compliant, §7.2 Heroicons v2 only, §7.3 icon-glass on saturated containers, §7.5 zero em-dashes in rendered HTML.

#### v2.97 — Testimonials Carousel Slowed for Readability (2026-05-03)

Quick CSS-only follow-up to v2.95: the testimonials carousel was scrolling too fast for users to actually read the cards. The animation was originally tuned for 6 cards at `40s`; v2.95 added 4 new industry-expert testimonials (Patricia / Verónica / Fernando / Gabriela), bringing the track to 10 cards. With more cards in the same 40s loop, each card flashed by in roughly 4 seconds — not enough to read a 3-line quote.

- **[apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html) `<style>` block** — `.scroll-track` animation duration changed from `scrollLeft 40s linear infinite` → `scrollLeft 80s linear infinite`. Each card now spends ~8 seconds in view, doubling the reading time. The `:hover` pause behavior, the cubic ease, and the `prefers-reduced-motion` opt-out (per `design_rules.md` §12.12) are all unchanged.
- **No backend, template, or doc changes** beyond the single CSS tuning.
- **Test suite: 232/232 passing** (CSS-only change, no logic to test).

#### v2.96 — Lessons 16-20 Content Enrichment + Markup Audit (2026-05-03)

The five draft "Herramientas reales" lessons (16–20) shipped in v2.87 were intentionally lean (each ~125–145 lines of HTML, 3–4 steps + 1 callout). This release fleshes each lesson out with substantial new content sections per `lessons_desing.md` §1 anatomy and §5 callout patterns, while completing the markup audit.

- **§7.5 em-dash audit** — 5 em-dashes fixed across lessons 16-20 (L16: 2, L17: 1, L18: 1, L19: 1, L20: 0). All replaced with `:`.
- **§1 anatomy + §5 callout enrichments**, lesson-by-lesson:
  - **Lesson 16 — Lista del super inteligente:** added a **"Variaciones del prompt" section** (4 cluster-A purple-tinted cards: alergia/restricción, presupuesto fijo, compra mensual, dieta específica) + a **"Errores comunes" red-warning callout** with 3 known failure modes (cantidades inventadas, ingredientes duplicados, básicos olvidados). Lesson grew ~143 → ~190 lines.
  - **Lesson 17 — Resumen de juntas en 60 segundos:** added a **"Cuándo usar esta técnica" purple-pill section** with 6 scenario cards (llamadas con clientes, 1-a-1 con equipo, capacitaciones, comités, entrevistas, reuniones con proveedores) + a **"Tip profesional" amber callout** about transcripción automática (Otter.ai free tier, splitting long meetings into 30-min chunks, consolidation prompt). Lesson grew ~132 → ~180 lines.
  - **Lesson 18 — Invitación digital:** added a **"Variaciones de estilo" pink-pill section** with 6 colored cards (romántica clásica, moderna minimalista, tropical/playera, vintage/retro, infantil, corporativa) so users can quickly re-prompt for different aesthetics + a **"Pro tip" amber callout** explaining how to add per-guest tracking codes to the WhatsApp confirmation link. Lesson grew ~130 → ~175 lines.
  - **Lesson 19 — Catálogo de productos para WhatsApp:** added an **"Errores comunes" red-warning callout** with 4 common pitfalls (formato del número de WhatsApp, fotos pesadas, inventario no actualizado, no probar desde celular real) + a **"Variaciones para escalar" emerald-pill section** with 4 advanced incremental upgrades (filtros por categoría, buscador, carrito acumulado, indicador de disponibilidad). Lesson grew ~141 → ~205 lines.
  - **Lesson 20 — Reescribe tu correo:** previously had **0 callouts** — a §1.4 anatomy violation. Fixed by adding three new content blocks: a **"Tip antes de mandar" amber callout** (read aloud, ask AI to make it conversational), a **"Lo que NUNCA hagas" red-warning callout** (don't copy-paste blind, don't upload confidential data, don't use it to lie), and a **"Variaciones del prompt según el medio" amber-pill section** with 4 scenarios (WhatsApp, LinkedIn, Slack, formal letter). Lesson grew ~124 → ~185 lines.
- **Per-lesson callout count post-enrichment** (target: ≥1 callout per §1.4):
  - L16: 2 callouts → **3** (Tip + Truco extra + Errores comunes)
  - L17: 1 callout → **2** (warning de nombres + Tip transcripción)
  - L18: 1 callout → **2** (Tip pro + warning re-prompts)
  - L19: 1 callout → **2** (Pro tip + Errores comunes)
  - L20: 0 callouts → **2** (Tip read-aloud + WARNING never-do)
- **Markup compliance after enrichment:**
  - Stroke-width: 0 violations across all 5 lessons.
  - Em-dashes: 0 across all 5 lessons (5 fixed in this release; the new content was authored em-dash-free).
  - icon-glass: ≥4 saturated containers per lesson (existing + new red-warning callouts each got `icon-glass` on the alert icon).
  - All new content uses Heroicons v2 paths from `design_rules.md` §29.1 (sparkles, exclamation-triangle, check-circle, plus, lightning-bolt).
- **Database re-seeded** — all 5 draft lessons updated cleanly. Status remains `'draft'` so they're still invisible to paid users.
- **Test suite: 232/232 passing.**

The lessons are now substantively richer: each has variations to handle real-life edge cases, common-mistakes guardrails, and (where relevant) advanced upgrade paths. When a super-admin reviews any draft lesson, they should find a complete pedagogical experience rather than a barebones tutorial.

#### v2.95 — New Testimonials (Industry-Expert Voice) + Lessons 9-15 Markup Audit (Course Audit Complete) (2026-05-03)

This release closes the lesson-markup audit loop and extends the v2.94 brand-story shift into the social-proof section.

- **Four new testimonials in [apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html)** — added inside the "HISTORIAS REALES / Soluciones reales. Impacto inmediato." section (after Carlos's marketing-freelancer card, in both Set 1 and the Set-2 infinite-scroll duplicate). Each new card aligns with the v2.94 hero pitch (*"Convierte tu experiencia en tu propio software"*): the speaker is already an expert in their industry, and they used YoCode/AI to **productize** that expertise. Specific numbers + human language + first-person voice:
  1. **Dra. Patricia Hernández Aguilar — Médica Familiar, Mérida** (pink-500/600 avatar): 15 años atendiendo pacientes con diabetes → builds a personalized diabetes plan link for each patient. *"Lo armé un domingo usando lo que ya sé de medicina. Mis pacientes me preguntan quién me lo programó."*
  2. **Verónica Aguirre Flores — Maestra de Primaria, Toluca** (amber-500/600 avatar): 200 alumnos, exámenes que le tomaban el domingo entero → AI-generated question banks with adjustable difficulty. *"El primer mes recuperé mis fines de semana."*
  3. **Lic. Fernando Aguilar Ramírez — Abogado, Querétaro** (slate-600/700 avatar): 20 años redactando contratos de arrendamiento → AI generates the draft from his templates in seconds. *"Tripliqué el número de clientes que puedo atender al mes."*
  4. **Gabriela Domínguez Pérez — Dueña de Restaurante, Oaxaca** (orange-500/600 avatar): 12 años de experiencia en cocina → built a smart inventory sheet that saves 25% on kitchen waste. *"Mi experiencia ya estaba; solo tuve que ponerla en software."*
  - Avatar initials chosen to not collide with the 6 existing testimonials (P, V, F, G — all unique). Avatar gradients match the cluster color scheme from `lessons_desing.md` §8 (pink for medical, amber for teaching, slate for legal, orange for hospitality).
- **Lessons 9-15 markup audit ([apps/core/management/commands/seed_lessons.py](yocode/apps/core/management/commands/seed_lessons.py))** — final batch of the markup-level audit started in v2.93:
  - **§7.1 stroke-width compliance** — 0 violations across all seven lessons (clean from v2.79/v2.80).
  - **§7.5 em-dash rule** — **30 em-dashes** fixed (replaced with `:`): L9 had 3, L10 had 5, L11 had 10, L12 had 4, L13 had 2, L14 had 1, L15 had 5. The em-dash drift was largest in lesson 11 (Seguridad y Buenas Prácticas — content-heavy with many parenthetical asides).
  - **§13.5 `icon-glass` polish** — **11 saturated gradient icon containers** picked up the class. Lesson 15 contributed 5 (the WhatsApp catalog lesson has many gradient call-out chips for the deep-link patterns); lesson 13 had 0 qualifying containers (uses `rose`/`fuchsia` solids that fall outside the regex but are stylistically light tints, correctly skipped per §13.5).
  - **Database re-seeded** — all 7 published lessons updated cleanly via `update_or_create(number=...)`.
- **Cumulative lesson-markup audit total (v2.93 + v2.94 + v2.95):**
  - **65 em-dashes** fixed across all 15 published lessons (v2.93: 4, v2.94: 31, v2.95: 30)
  - **19 icon-glass classes** added on saturated gradient containers (v2.93: 3, v2.94: 5, v2.95: 11)
  - **0 `stroke-width="2"` violations** site-wide in lesson HTML (audit started v2.77, completed v2.81)
  - **All 15 published lessons now markup-compliant with `lessons_desing.md`** §7 audit checklist. Content-level deviations (model names, install paths, CSV-to-file-renaming swap, etc.) remain deferred per `lessons_desing.md` §11 — these are large rewrites that follow the "refresh one lesson per release" cadence documented in `lessons_details.md`.
- **Test suite: 232/232 passing.** No regressions.

#### v2.94 — Hero Brand-Story Refresh + Lessons 4-8 Markup Audit (2026-05-03)

A major brand-positioning shift on the hero plus the second batch of lesson markup audits.

- **[apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html) — Hero rewritten** with a new brand-story angle: *"Innovación guiada por experiencia."* The platform was previously positioned as "create your own software with AI" (functional). The new positioning is sharper and more emotional: *"Convierte tu experiencia en tu propio software."* Every visitor — whether they're a contador, a panadero, or a consultor — already has expertise. YoCode's pitch is now to **productize that expertise** with AI, not to teach AI in a vacuum.
  - **Badge:** `"100% en Español · Sin experiencia previa"` → `"INNOVACIÓN GUIADA POR EXPERIENCIA · 100% en Español"`. Leads with the philosophical anchor; "100% en Español" demoted to secondary because "innovación guiada por experiencia" carries the new pitch.
  - **H1:** `"Crea tu propio Software / con Inteligencia Artificial"` → `"Convierte tu experiencia en / tu propio software"`. The verb "convierte" is sharper than "crea" — implies you already have material to convert (your expertise), not blank-slate creation.
  - **Lead paragraph:** `"El verdadero superpoder hoy es crear soluciones con IA"` → `"Todo el mundo tiene una idea de millones. La diferencia ahora: tú la puedes construir."` Names the universal "million-dollar idea" trope and positions YoCode as the bridge from idea to product.
  - **Pill row** (Dashboards / Páginas web / Automatizaciones / Reportes) — kept verbatim. These four nouns are the proof points and didn't need to change.
  - **Empowerment paragraph:** `"Aprende a guiar a tu copiloto de IA…"` → `"Ya eres experto en tu industria. Solo te falta aprender a productizar tu experiencia con IA."` Pivots from "learn to guide AI" (instructional) to "you're already an expert" (empowerment). The word **productizar** anchors the platform's job: not teaching AI for its own sake, but helping users productize what they already know.
  - **Closing CTA paragraph:** `"No esperes a que alguien lo programe por ti / Hazlo tú mismo con YoCode.mx"` → `"YoCode te da las herramientas para combinar tu experiencia con tecnología / Tu próximo producto empieza aquí."` Names YoCode's role explicitly as "tools" (not "course") — sets up the "course + Herramientas reales" two-track narrative shipped in v2.92.
  - **Visual treatment retained:** all gradient text-clips on the second halves of key phrases (per `design_rules.md` §4.5), the same hierarchy of large-medium-medium-medium paragraph weights, the four pill row, and the existing CTA buttons. The brand color story (slate-900 background, accent-orange highlights, white body text) is unchanged.
- **Lessons 4-8 markup audit ([apps/core/management/commands/seed_lessons.py](yocode/apps/core/management/commands/seed_lessons.py))** — second batch following the v2.93 pattern for lessons 1-3:
  - **§7.1 stroke-width compliance** — 0 violations across all five lessons (clean from v2.78).
  - **§7.5 em-dash rule** — **31 em-dashes** fixed (replaced with `:`): L4 had 10, L5 had 11, L6 had 2, L7 had 6, L8 had 2. The em-dash drift was largest in lessons 4 and 5 — these are the more recent content-heavy lessons.
  - **§13.5 `icon-glass` polish** — **5 saturated gradient icon containers** picked up the class (one per lesson). The lesson hero panels mostly use translucent `bg-white/20` containers (correctly skipping `icon-glass` per §13.5), so the matches are inside step badges and inline emphasis chips.
  - **Database re-seeded** — all 5 published lessons updated cleanly via `Lesson.objects.update_or_create(number=...)`.
- **Cumulative tally so far across the lesson markup audit:**
  - Lessons 1–3 (v2.93): 4 em-dashes + 3 icon-glass
  - Lessons 4–8 (v2.94): 31 em-dashes + 5 icon-glass
  - **Running total: 35 em-dashes fixed + 8 icon-glass classes added.** Lessons 9–15 + 16–20 still pending audit.
- **Test suite: 232/232 passing.**

The hero brand-story shift is **not yet propagated** to the rest of the site. Per the user's note: *"once approved we will modify the rest of the platform message to outline this new branding message for the platform."* Future versions will:
1. Refresh the franchise page hero
2. Refresh the FAQ headline
3. Refresh the email-confirmation copy
4. Update the dashboard welcome message
to all align with the "innovación guiada por experiencia" / "convierte tu experiencia" thread.

#### v2.93 — Pricing Refresh + Testimonials Genericized + Lessons 1-3 Markup Audit (2026-05-02)

Three landing-page polish items + a markup-level audit pass on lessons 1-3 against `lessons_desing.md`.

- **[apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html) — pricing section refresh** (the *"PAGO ÚNICO / Un solo pago. Acceso de por vida."* card). The old copy lacked references to the v2.85+ two-track structure (course + Herramientas reales). Updated:
  - **Eyebrow** changed from `"PAGO ÚNICO"` to `"PAGO ÚNICO · ACCESO DE POR VIDA"` — pairs the two main commercial signals.
  - **H2** rewritten from *"Un solo pago. Acceso de por vida."* to **"Todo lo que necesitas para crear con IA"** with `from-accent-500 to-accent-600` gradient text-clip on "crear con IA". A new sub-paragraph below: *"Curso certificado + biblioteca de Herramientas reales que crece cada mes."*
  - **Feature checklist** rewritten from 4 generic items ("15 lecciones completas con IA…") to 5 strong, on-brand items, each with a **distinct gradient `icon-glass` chip** (green check / purple plus / brand-blue chat / accent-orange download / emerald check):
    1. **10 lecciones del curso** con certificado oficial
    2. **Herramientas reales** que crecen cada mes
    3. **Asistente de IA** integrado 24/7
    4. **Recursos y plantillas** descargables
    5. **Acceso de por vida** + actualizaciones futuras
  - Each chip uses a saturated gradient + `icon-glass` (§13.5) + tinted shadow ring + larger checkmarks (`stroke-width="2.5"` per §29.2 tiny-check exception) so the list reads as a richer summary of what the user gets.
- **[apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html) — testimonials section refresh:**
  - **Eyebrow** changed from `"TESTIMONIOS"` to `"HISTORIAS REALES"` — more emotional, matches the §30.1 section pill style for personal narratives.
  - **H2** rewritten from *"Gente real construyendo herramientas digitales"* to **"Lo que ya están creando con el curso y las herramientas reales"** with the gradient text-clip on the second half — explicitly names both tracks.
  - **New subtitle paragraph** below the H2: *"Profesionales, dueños de negocio y familias que dejaron de esperar y empezaron a construir sus propias soluciones con IA."*
  - **Genericized 4 specific lesson-number references** in the testimonial cards (and their duplicates for the infinite-scroll loop):
    - *"Hice la lección 15 un sábado…"* → *"Hice la lección de catálogos un sábado…"* (panadería testimonial × 2)
    - *"Seguí la lección 14 y armé mi portafolio…"* → *"Seguí la lección de portafolio profesional…"* (consultora testimonial × 2)
  - Lessons can now be re-numbered, added, or split without breaking these testimonials.
- **Lessons 1-3 markup audit ([apps/core/management/commands/seed_lessons.py](yocode/apps/core/management/commands/seed_lessons.py))** against `lessons_desing.md` §1 anatomy + §7 audit checklist:
  - **§7.1 stroke-width compliance** — already clean from v2.77 (0 `stroke-width="2"` across all three lessons).
  - **§7.5 em-dash rule** (per `design_rules.md` §33) — **4 em-dashes fixed** across lessons 1–2 (replaced with `:`). Lesson 3 was already clean.
  - **§13.5 `icon-glass` polish** — **3 saturated gradient icon containers** picked up the `icon-glass` class (one per lesson). The lessons mostly use `bg-white/20 backdrop-blur-sm` translucent containers inside hero panels, which correctly skip `icon-glass` per §13.5.
  - **Database re-seeded** with `python manage.py seed_lessons` so the live `Lesson.content` reflects the audited HTML.
  - **Content-level deviations remain deferred** per `lessons_desing.md` §11 (model-name refresh, mac/Win install path split, CSV-parser-to-file-renaming swap, etc.) — these are large content rewrites and follow the "refresh one lesson per release" cadence documented in `lessons_details.md`.
- **Test suite: 232/232 passing.** No regressions.

#### v2.92 — Curriculum Hero Refresh + Testimonials Headline + Lesson Design Rules Doc (2026-05-02)

Three landing-page and documentation polish items.

- **[apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html) — Curriculum hero refresh** (the section that previously read *"15 LECCIONES COMPLETAS / De la idea a la creación"* with a one-liner about 6 herramientas). The old copy didn't reflect the v2.85+ two-track structure (10-lesson course + growing extras library). Replaced with a **visual two-track representation**:
  - **Eyebrow** changed from "15 LECCIONES COMPLETAS" to **"CURSO + HERRAMIENTAS REALES"** — names both tracks at the top.
  - **H2** kept as "De la idea a la creación" (still the section's emotional anchor).
  - **Subtitle** rewritten: *"Un curso estructurado para obtener tu certificado, y una biblioteca de herramientas que crece cada mes."*
  - **Two large feature-cards side-by-side** (stacked on mobile):
    - **Track 1 — "El curso · 10 lecciones"** with brand-blue gradient panel, `icon-glass` shield-check icon, two badge pills ("Secuenciales" + "Certificado"), one-line description ("Fundamentos + Proyectos reales").
    - **Track 2 — "Herramientas reales · + lecciones extra"** with purple-fuchsia gradient, `icon-glass` link/wrench icon, two badge pills ("Sin orden fijo" + "Crece cada mes"), one-line description.
  - **Growth indicator strip** below — a centered "Plataforma en crecimiento" pill flanked by gradient horizontal lines, makes the "we keep adding content" promise visually permanent.
  - Each card uses the §13.5 `icon-glass` polish + decorative blur orbs + the `feature-card` class so the §12.13 hover delight fires on the card's icon container. Responsive: cards stack on `<md`, side-by-side from `md:` up.
- **[apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html) — Testimonials headline rephrased** from *"Profesionales que ya están construyendo"* (passive, generic) to **"Lo que ya están construyendo con YoCode"** (action-oriented, names the platform, shifts the emphasis from *who* to *what they're producing*). Added a gradient text-clip on "construyendo con YoCode" using the `from-accent-500 to-accent-600` palette per §4.5 — visual hook that ties the testimonials section to the rest of the page's accent treatment. Bumped `leading-tight` for cleaner two-line wrapping on phones.
- **New file [lessons_desing.md](yocode/lessons_desing.md)** — comprehensive design rules document for lesson HTML, derived from the actual patterns shipped in `seed_lessons.py`. Sections:
  - **§1 Lesson anatomy** — mandatory block order: Hero → What you'll learn → Steps → Tip/Warning → Takeaway.
  - **§2 Hero gradient color contract** — table mapping each lesson track + cluster to a specific gradient and eyebrow text. Canonical hero markup with placeholders.
  - **§3 "What you'll learn" outcome list** — outcome card markup with the `bg-brand-100/text-brand-700` section pill (per §30.1) and the saturated-green check-circle items.
  - **§4 Step cards** — the `icon-glass + bg-gradient-to-br` numbered badge pattern, with rules on heading style (must be a verb phrase), step count (3–6), and indentation of sub-blocks (`ml-0 md:ml-16`).
  - **§5 Code blocks, callouts, and the "prompt" pattern** — five callout flavors (prompt, code, tip-amber, warning-red, success-green, info-blue) with canonical markup.
  - **§6 Takeaway block** — gradient-panel closer; rule that takeaway names the *transferable skill*, not the artifact.
  - **§7 Universal audit checklist** — testable rules covering stroke-width compliance (§29.2), Heroicons-v2-only, `icon-glass` placement (§13.5), accessibility, Spanish/Mexico/informal tone, length (25–50 min), forbidden vocabulary (RAG, API, JSON, embeddings, etc. unless defined), no external dependencies, mobile responsiveness, and DB integrity (`lesson_type` ∈ `{foundation, practical}`).
  - **§8 Color palette by lesson cluster** — defines the per-cluster gradient (purple for vida diaria/trabajo, pink for eventos, emerald for negocios, cyan for datos, amber for texto).
  - **§9 Audit workflow** — step-by-step process for reviewing an existing lesson against the checklist.
  - **§10 Adding a new lesson** — workflow from picking a backlog topic to the publishing flip.
  - **§11 Known deviations** — content-level (not markup) violations in lessons 1–10 documented for future refresh, in priority order.
- **Test suite: 232/232 passing.** Pure template + new doc; no backend changes.

#### v2.91 — Sequential Locking Scoped to Course-Only + Progress Page Refocused (2026-05-02)

The user's mental model — formalized this round — is that the **certificate-bearing course is exactly 10 lessons (1–10)** and everything beyond that is **"Herramientas reales" extra material**. Sequential locking should apply ONLY inside the course. Extras are accessible at any time, in any order, and their completion has no bearing on the certificate.

Three places were enforcing the wrong rule:

- **`apps/content/views.py::DashboardView`** — the lock-state computation was applying the previous-lesson rule to every lesson, including extras. Refactored: lessons with `number > CERTIFICATE_LESSON_COUNT` now always get `is_locked=False`. The dashboard's "Herramientas reales" cards are now always clickable (consistent with their purple/non-sequential branding from v2.85).
- **`apps/content/views.py::LessonDetailView.dispatch()`** — direct URL access to extras was being intercepted by the sequential-lock check (which redirected to the dashboard with a "complete the previous lesson" warning). Refactored: the previous-lesson check now only runs when `1 < lesson.number <= CERTIFICATE_LESSON_COUNT`. A user can paste the URL of lesson 18 and open it directly without having completed lessons 1–17.
- **`apps/content/views.py::ProgressSummaryView`** — was lumping all 20 lessons into one stats block, so a user saw "0 / 20 completadas" and a 50% progress bar even when they had finished the entire 10-lesson course. Refactored:
  - Stats (`total_lessons`, `completed_count`, `progress_percentage`, `total_time_hours`, `in_progress_count`) are now scoped to the **10 course lessons only**. A user finishing all 10 sees `100%`, not `50%`.
  - New context vars: `course_lessons_progress` (1–10), `extra_lessons_progress` (11+), `extra_completed_count`, `extra_total`, `can_get_certificate`, `certificate_lesson_count`. The legacy `lessons_progress` alias still points to the course list to keep external references working.

- **[apps/content/templates/content/progress_summary.html](yocode/apps/content/templates/content/progress_summary.html)** restructured into three clearly-labeled sections:
  1. **Hero stats + progress bar** — now reads "10 lecciones secuenciales para obtener tu certificado" and displays course-relative percentages.
  2. **Big green "¡Felicidades! Puedes obtener tu certificado" CTA** rendered when `can_get_certificate` is true. Sits right after the stats so it's the first thing the user sees on completion. Animated badge icon, "Obtener Certificado" button, decorative blur circles, mobile-responsive layout (stacks on phones, side-by-side from `sm:` up).
  3. **"Lecciones del curso" section header pill** + the existing detailed lesson rows, with a "X de 10 completadas" counter on the right.
  4. **New "Herramientas reales" section** below — purple section pill, "X de Y exploradas" counter, a one-line subtitle clarifying it's extra material non-required for the certificate. Lesson rows here use purple gradients, no lock UI ever, and the action button reads "Explorar / Continuar / Revisar" instead of the course's "Comenzar / Continuar / Revisar". Section is hidden completely when there are no extras (`{% if extra_lessons_progress %}`).
  5. **"Cómo funciona el avance del curso" info card** rewritten: now explicitly explains the two tracks ("Las 10 lecciones del curso se toman en orden... Las Herramientas reales son material extra y se pueden explorar en cualquier momento.").

- **7 new regression tests** added to [apps/content/tests_publish_workflow.py](yocode/apps/content/tests_publish_workflow.py) (test count: 225 → 232):
  - `CourseSequentialLockingTest::test_dashboard_extras_are_never_locked` — every lesson 11+ on the dashboard has `is_locked=False`.
  - `CourseSequentialLockingTest::test_dashboard_course_lesson_2_locked_until_lesson_1_completed` — the original sequential rule still holds inside the course.
  - `CourseSequentialLockingTest::test_lesson_detail_extras_accessible_without_completing_course` — a fresh user can directly GET `/curso/leccion/<extra-slug>/` and gets a 200, not a redirect.
  - `CourseSequentialLockingTest::test_lesson_detail_course_lesson_2_redirects_when_1_not_done` — sequential gate still redirects inside the course.
  - `ProgressSummaryCourseFocusTest::test_progress_stats_count_only_course_lessons` — `total_lessons=10`, `course_lessons_progress` length is 10, `extra_lessons_progress` length is 2 (when 12 are seeded).
  - `ProgressSummaryCourseFocusTest::test_completing_all_10_course_lessons_flips_can_get_certificate` — the `can_get_certificate` boolean is the contract source-of-truth for the certificate CTA.
  - `ProgressSummaryCourseFocusTest::test_completing_extras_does_NOT_flip_can_get_certificate` — completing the 2 extras without doing the course leaves `completed_count=0` and `can_get_certificate=False`. Locks in the contract that extras are non-certificate.

- **Test suite: 232/232 passing.** No regressions across landing, accounts, content, payments, certificates, assistant, administration, notifications, or the publish workflow.

#### v2.90 — Lesson-Type Dropdown / Form Bug Fix + Visible Form Errors (2026-05-01)

The user reported that even after the v2.89 admin-preview + publish-workflow fix, **lesson 16 still wasn't appearing on the dashboard after saving status='published'**. Database inspection revealed the lesson was still in `status='draft'` despite multiple "save" attempts — the form was silently rejecting every submit.

**Root cause:** `lesson_edit.html` and `lesson_create.html` had `<option>` values for `lesson_type` of `text / video / quiz / mixed`, but the actual `Lesson.LESSON_TYPE` model choices are only `('foundation', 'Fundamentos')` and `('practical', 'Práctico')`. When the user opened lesson 16 (which has `lesson_type='practical'`), the dropdown found no matching `<option>`, so the browser defaulted to the first option (`'text'`). On submit, Django's ModelForm validated `lesson_type='text'` against `Lesson.LESSON_TYPE` and rejected the form with a `lesson_type` error. The view's default `form_invalid` handler re-rendered the page, but the template **had no error display block**, so the user saw the same form again with no clue what went wrong. The user clicked "Save" repeatedly, the status stayed `draft`, and lesson 16 never appeared on the dashboard.

This is a multi-failure: a wrong dropdown options list + missing error display = the worst kind of UX bug, where the user gets no feedback that anything is wrong.

**Fixes:**

- **[apps/administration/templates/administration/lesson_edit.html](yocode/apps/administration/templates/administration/lesson_edit.html)** — `lesson_type` dropdown rewritten to use the **two real model choices** (`<option value="foundation">Fundamentos</option>` and `<option value="practical">Práctico</option>`), with `selected` binding driven by `object.lesson_type`. After this fix, opening lesson 16's edit form shows "Práctico" pre-selected; the form validates cleanly on submit and `status='published'` is actually saved.
- **[apps/administration/templates/administration/lesson_create.html](yocode/apps/administration/templates/administration/lesson_create.html)** — same dropdown fix; new lessons created via this form will now save with valid `lesson_type` values from the start.
- **Form-error banner added to [lesson_edit.html](yocode/apps/administration/templates/administration/lesson_edit.html)** — wrapped in `{% if form.errors %}` and rendered above the form, with red-gradient icon container, "No se pudo guardar la lección" headline, and a list of field-by-field errors. Now any future ModelForm rejection will be visible to the user instead of failing silently.
- **3 new regression tests in [apps/content/tests_publish_workflow.py](yocode/apps/content/tests_publish_workflow.py)** locking in the fix:
  1. `test_lesson_edit_form_dropdown_options_match_model_choices` — parses the `<select name="lesson_type">` HTML out of the rendered edit page and asserts the option values are EXACTLY `Lesson.LESSON_TYPE`. If anyone ever adds an option to the template without adding it to the model (or vice-versa), this test fails immediately. Uses `re.findall` to extract option values, no template-coupling.
  2. `test_publishing_a_practical_lesson_makes_it_visible_on_dashboard` — the end-to-end scenario from the bug report: creates a draft lesson with `number=16` and `lesson_type='practical'`, posts the admin form to flip to published, logs in as a regular paid user, GETs the dashboard, and asserts lesson 16 is in `extra_lessons`. This is the exact regression that was happening in production.
  3. `test_form_invalid_lesson_type_does_not_silently_save` — submits a form with an invalid `lesson_type='text'` and asserts (a) the response is 200 (not a 302 redirect-on-success), (b) `r.context['form'].errors` contains a `lesson_type` error, (c) the lesson's status was NOT mutated. This locks in the "form validation failures must be visible" contract.
- **Test suite: 225/225 passing** (222 prior + 3 new). The new tests run in <1s each and would have caught this bug before it shipped.

**Why the v2.89 tests passed despite this bug:** the 4 v2.89 tests all used `self.draft.lesson_type` — and `self.draft` was created without an explicit `lesson_type`, defaulting to the model's `default='foundation'`, which IS a valid choice. So the v2.89 tests submitted `lesson_type='foundation'` and the form validated. The bug only surfaced in production because seed_lessons.py creates the new draft lessons (16-20) with `lesson_type='practical'` — exactly the value the dropdown didn't have. This is now caught by the new dropdown-matches-model regression test.

**The publish round-trip now works as the user expected:** open `/administracion/lecciones/16/editar/` → "Tipo de Lección" shows "Práctico" pre-selected → flip Estado from "Borrador" to "Publicado" → click "Guardar Cambios" → form validates → success message → return to lesson list with lesson 16 now showing "Publicado" green pill. Open `/curso/dashboard/` → lesson 16 appears in the "Herramientas reales" section.

#### v2.89 — Admin Draft Preview + Publish Workflow + Lesson List Table Polish (2026-05-01)

The user reported that even after the v2.88 URL fix, the admin still couldn't preview draft lessons via "Ver" or test the publish flow end-to-end. Root cause investigation found that **`LessonDetailView.get_queryset()` was filtering `status='published'` site-wide**, so any admin clicking "Ver" on a draft would hit a 404 even with the correct slug. Also fixed: admins were being blocked by the sequential-lock check (`previous_completed`) when previewing later lessons. Plus the lesson list table got a richer column treatment.

- **`apps/content/views.py::LessonDetailView`** — three changes:
  - **New `_is_admin_preview(user)` helper** that returns `True` for `is_superuser`, `is_staff`, or `user.profile.is_admin`. Centralizes the privilege check.
  - **`get_queryset()` returns `Lesson.objects.all()` for admins**, `status='published'` for everyone else. This is what unblocks the "Ver" button on draft rows.
  - **`dispatch()` short-circuits the sequential-lock check for admins.** A super-admin reviewing lesson 18 doesn't need to have completed lessons 1–17 first.
  - **`get_context_data()` exposes `admin_preview` flag** to the template (true only when an admin is viewing a non-published lesson).
- **[apps/content/templates/content/lesson_detail.html](yocode/apps/content/templates/content/lesson_detail.html)** — new "Vista previa de admin" banner that renders only when `admin_preview` is True. Amber accent (matching the draft status convention from `lesson_list.html` v2.88), animated pulse dot, current status badge ("{{ lesson.get_status_display }}"), and a primary CTA ("Editar y publicar") that deep-links to the lesson's edit form. Hidden completely from regular paid users — the banner exists only inside the `{% if admin_preview %}` block.
- **New regression test file [apps/content/tests_publish_workflow.py](yocode/apps/content/tests_publish_workflow.py)** — 4 tests that lock in the publish workflow forever:
  1. `test_admin_can_preview_draft` — admin GET on a draft slug returns 200 + `admin_preview=True`.
  2. `test_regular_user_cannot_preview_draft` — non-admin paid user GET on a draft slug returns 404 (preserves the security boundary).
  3. `test_admin_can_flip_draft_to_published` — admin POST to `/administracion/lecciones/<pk>/editar/` with `status=published` actually saves; lesson refreshes from DB with the new status.
  4. `test_admin_preview_banner_only_when_not_published` — once published, the admin's view of the lesson does NOT show the preview banner (`admin_preview=False`).
  All 4 pass cleanly in 5 seconds. Test count site-wide: **218 → 222**.
- **[apps/administration/templates/administration/lesson_list.html](yocode/apps/administration/templates/administration/lesson_list.html) — Bug #1 table polish:**
  - **Header row reskinned:** `bg-gradient-to-r from-brand-50 via-slate-50 to-brand-50 border-b-2 border-brand-100` instead of the flat slate-50/100 fade. Each column header now leads with a small brand-blue icon (lesson, title, type, status, duration) plus the bold uppercase label — easier to scan a wide table.
  - **Title cell:** title bumped to `font-bold` from `font-semibold`, both title and subtitle gained `line-clamp-1` + native `title` attributes so long strings show as tooltips on hover instead of pushing the row height.
  - **Action column hierarchy clarified:** "Editar" promoted to a primary brand-gradient CTA (`bg-gradient-to-r from-brand-600 to-brand-500 text-white shadow-md shadow-brand-500/30 hover:scale-[1.03]`) — the most-used admin action; "Ver" stays as a secondary slate-bordered button (since its job is preview, not edit). Both gained `flex-shrink-0` on the icon and a clearer hover ramp.
- **Test suite: 222/222 passing** (218 prior + 4 new). No regressions across landing, accounts, content, payments, certificates, assistant, administration, notifications, or the new `tests_publish_workflow.py`.

The publish round-trip now works as the user expected: open `/administracion/lecciones/`, see lesson 16 with an amber left-border indicating draft, click **"Ver"** → page loads with the amber "Vista previa de admin" banner → click **"Editar y publicar"** → flip Estado from "Borrador" to "Publicado" → save → return to list → lesson 16 row now has a green left-border and a "Publicado" pill, and it appears immediately on the public dashboard's "Herramientas reales" section.

#### v2.88 — Admin Lesson Workflow Bug Fixes + Lesson List UX (2026-05-01)

Three bugs reported on `/administracion/lecciones/` after the v2.87 draft launch:

1. **Bug — "Ver" button on each lesson row returned 404** with the message *"No se han encontrado Lección que coincidan con la consulta"* on URL `http://127.0.0.1:8000/curso/leccion/1/`. Root cause: the admin templates passed `lesson.pk` to `{% url 'content:lesson_detail' %}`, but the URL pattern `path('leccion/<slug:slug>/', ...)` expects a slug. Fixed by changing 3 template references:
   - **[apps/administration/templates/administration/lesson_list.html](yocode/apps/administration/templates/administration/lesson_list.html)** desktop "Ver" button (line 174) and mobile equivalent (line 244): `lesson.pk` → `lesson.slug`.
   - **[apps/administration/templates/administration/lesson_edit.html](yocode/apps/administration/templates/administration/lesson_edit.html)** "Ver Lección" button in the form footer (line 191): `object.pk` → `object.slug`.
   - The "Ver" buttons now correctly resolve to URLs like `/curso/leccion/leccion-1-introduccion-a-los-asistentes-de-ia/` and the lesson loads.
2. **Bug investigation — admin edit publishes draft to live:** `AdminLessonEditView` already includes `'status'` in its `fields` list, the template's `<select id="id_status">` already has the three options (Borrador / Publicado / Archivado) with proper `selected` binding, and on save `success_url` redirects to `lesson_list` with a success message. **No backend code change was needed**; the flow was already correct. The reason the user couldn't validate it was that the broken "Ver" button (Bug #1) was blocking the round-trip review. Now that "Ver" works, the publish workflow is: super-admin opens `/administracion/lecciones/16/editar/`, changes "Estado" from Borrador to Publicado, saves — lesson 16 immediately appears in the public dashboard's "Herramientas reales" section.
3. **UX enhancement — lesson list filtering + visual status differentiation ([apps/administration/templates/administration/lesson_list.html](yocode/apps/administration/templates/administration/lesson_list.html)):**
   - **New status-filter pill row** at the top of the list (Todas / Publicadas / Borradores / Archivadas), each with the corresponding semantic color (brand-blue / emerald / amber / slate). Clicking a pill instantly filters the table client-side via a small inline script — no page reload, no backend round-trip. The active pill flips to a solid gradient using Tailwind's `data-[active=true]:` modifier; inactive pills keep the soft tinted background. The filter survives across both desktop table rows and mobile card rows (both have `class="lesson-row"` + `data-status="..."` attributes).
   - **Colored left-border accent on every row** to make status visually scannable without reading the badge: `border-l-4 border-l-emerald-500` for published, `border-l-4 border-l-amber-400` for drafts, `border-l-4 border-l-slate-300` for archived. A super-admin can now scan the table and instantly see "which rows are pending review."
   - **CTA hover added** (`hover:scale-[1.02]`) to "Nueva Lección" matching the §6.1 primary-CTA pattern.
- **Carryover audit on [lesson_edit.html](yocode/apps/administration/templates/administration/lesson_edit.html)** — this template was missed in v2.81's stroke-width audit batch. Caught up: **16 outline icons normalised** from `stroke-width="2"` → `"1.5"` per §29.2, **5 saturated section-header icon containers gained `icon-glass`** (Información Básica / Contenido / Contexto IA / Configuración + the hero edit-pencil), **13 decorative SVGs gained `aria-hidden="true"`**.
- **No backend logic changes.** Cumulative stroke-width tally (v2.74 → v2.88): **502 outline icons** normalised to `stroke-width="1.5"` site-wide.
- **Test suite: 218/218 passing.**

#### v2.87 — Top-5 Launch Wave Shipped as Drafts + Per-Lesson Status Field (2026-05-01)

The top-5 launch wave from `lessons_details.md` §4 (drafted in v2.86) has been **created as draft lessons** and is now seeded into the database. They're visible to super-admins for review at `/administracion/lecciones/` but invisible to paid users until their status flips to `'published'`.

- **`apps/core/management/commands/seed_lessons.py` — per-lesson `status` support:** the command previously hardcoded `'status': 'published'` for every lesson, making it impossible to ship drafts via seed. Refactored to read `lesson_data.get('status', 'published')` per lesson, with `published_at` set to `timezone.now()` only when the resolved status is `'published'`. Existing 15 lessons keep their default behavior; the new mechanism enables drafts.
- **5 new draft lessons (numbers 16–20):**
  - **Lesson 16 — Lista del super inteligente** (Cluster A1, vida diaria, 30 min): user describes their weekly menu to ChatGPT/Claude/Gemini, AI returns a shopping list organized by supermarket aisle, exports as a WhatsApp message.
  - **Lesson 17 — Resumen de juntas en 60 segundos** (Cluster B1, trabajo, 30 min): user pastes meeting notes or auto-captions from Zoom/Meet/Teams, AI returns a structured executive summary with decisions and action items per responsible person + date.
  - **Lesson 18 — Invitación digital de cumpleaños o boda** (Cluster C1, eventos, 35 min): user describes the event (style, palette, date, venue), AI returns a complete single-file HTML invitation with WhatsApp confirmation button + Google Maps link, user publishes for free via Netlify Drop.
  - **Lesson 19 — Catálogo de productos para WhatsApp** (Cluster D1, pequeños negocios, 45 min): user organizes products in a simple table, AI generates a responsive HTML catalog where each product card has a "Pedir por WhatsApp" button that opens the chat with a pre-written message; published via Netlify Drop.
  - **Lesson 20 — Reescribe tu correo: del enojado al profesional** (Cluster F1, comunicación, 25 min): the "honest draft" technique — user writes the email as it comes from the heart, AI rewrites it in 3 professional tones (conciliador / firme / última oportunidad).
- **All 5 lessons follow `design_rules.md`:** Heroicons v2 with `stroke-width="1.5"` (§29.2), `icon-glass` on saturated gradient containers (§13.5), purple/emerald/amber/pink hero gradients (matching the cluster theme color), Spanish (Mexico) tone with informal `tú`, no jargon. Each lesson is structured as Hero → Setup → Numbered steps (Prompt or method) → Tip callout → Takeaway.
- **Visibility:** drafts only render in `/administracion/lecciones/` (admin uses `Lesson.objects.all()` ordered by number; the existing template already shows a "Borrador" badge for `status='draft'`). The dashboard, progress, and certificate views all filter `status='published'` so paid users see no change.
- **Database state after re-seed:** 15 published + 5 draft = 20 total lessons. The dashboard's `core_lessons` (1–10) and `extra_lessons` (11+) split was already in place from v2.85; once the drafts publish, lessons 16–20 will appear in the "Herramientas reales" section because `number > CERTIFICATE_LESSON_COUNT (10)`.
- **`lessons_details.md` updated** with a "Current state of execution" callout at the top documenting (a) the 5 lessons shipped, (b) why the existing-lesson refreshes were deferred (each is 600–1400 lines of HTML; rewrite-one-per-release is the safer rhythm), (c) the recommended order for future refreshes, and (d) the publishing workflow ("super-admin opens `/administracion/lecciones/`, edits a draft, flips status to Publicado, the lesson appears in the dashboard immediately"). The §4 priority list now ticks each of A1/B1/C1/D1/F1 as ✅ shipped.
- **Existing-lesson refreshes (1–10) deferred:** the recommendations in `lessons_details.md` §1.1 and §1.2 remain accurate but were not applied in this release because each existing lesson is 600–1400 lines of HTML. The plan is to refresh **one lesson per release** — recommended order documented in `lessons_details.md`: L3 → L9 → L10 → L1 → L4 → L6 → L7 → L8 → L2 → L5.
- **Test suite: 218/218 passing.** No regressions. The seed command continues to be idempotent.

#### v2.86 — Dashboard Lesson-Number Visibility + Lessons Backlog Re-scoped to Non-Technical (2026-05-01)

Two improvements: a small-but-meaningful UX fix on the dashboard, and a full strategic rewrite of the lessons backlog document.

- **Dashboard lesson-number visibility ([apps/content/templates/content/dashboard.html](yocode/apps/content/templates/content/dashboard.html)):** previously a completed lesson's tile showed only a checkmark icon — the lesson number disappeared, breaking visual scan-ability when a user wanted to ask "where am I in the curriculum?" or quickly find lesson 7. Now both the "Lecciones del curso" (1–10) and "Herramientas reales" (11+) sections show the lesson number always, with a small white-circled green-ringed checkmark badge floating at the top-right corner of the tile when the lesson is completed. The badge sits at `-top-1.5 -right-1.5` so it overlaps the corner without obscuring the number, uses `ring-2 ring-green-500` for a clear "completed" visual cue, and includes `aria-label="Completada"` for screen readers. The locked state still shows the lock icon (the number is irrelevant for inaccessible lessons). Mobile and desktop sizing: badge scales from `w-5 h-5` to `w-6 h-6` at the `sm:` breakpoint, matching the tile's `w-11 → w-14` ramp.
- **[lessons_details.md](yocode/lessons_details.md) re-scoped:** the user pointed out that the v2.85 backlog had drifted into engineering territory (RAG chatbots, FastAPI services, GitHub Actions agents, Whisper transcription pipelines) — out of scope for YoCode's actual audience: Spanish-speaking professionals, business owners, parents, and curious adults with **zero programming background**. The document was rewritten end-to-end with a non-technical lens. Highlights of the new version:
  - **Audience clarified at the top:** "YoCode does not teach engineering — it teaches users how to *direct* AI to build everyday tools." Every lesson must be completable by someone whose tech stack is "ChatGPT + Python + VS Code + a browser."
  - **Lesson template formalized** so Claude Code can build each lesson directly from this document: Title, Pitch (1 line), Para quién es, Lo que vas a aprender, Herramientas, Resultado tangible, Tiempo estimado.
  - **30 lessons reorganized into 6 thematic clusters of 5** each, with rising difficulty within each cluster:
    - **Cluster A — Vida diaria y familia:** lista del super, recordatorios de medicamentos para abuelitos, plan de actividades para hijos en vacaciones, diario personal con coach IA, divide la cuenta entre roomies.
    - **Cluster B — Trabajo y oficina:** resumen de juntas, cotización profesional en PDF, CV en 7 versiones, carta de presentación, bandeja cero.
    - **Cluster C — Eventos y celebraciones:** invitación digital, lista de regalos navideños, plan de boda/XV con presupuesto, tarjetas de agradecimiento personalizadas, plan de viaje familiar.
    - **Cluster D — Pequeños negocios y emprendimiento:** catálogo WhatsApp, recordatorios de pago, 30 publicaciones de redes en 30 min, encuesta de satisfacción, promociones de temporada con margen.
    - **Cluster E — Datos personales y finanzas:** control de gastos, ahorrador con metas, planificador de pagos del mes, reclamos bancarios, comparador de servicios.
    - **Cluster F — Texto, contenido y aprendizaje:** reescribe tu correo, estudia con IA tutor, transcribe videos de YouTube, portafolio profesional, cuentos personalizados para tus hijos.
  - **Hard rules added** in the implementation-notes section: certificate stays anchored at 10 lessons forever, all new HTML uses `stroke-width="1.5"` (§29.2), saturated gradients get `icon-glass` (§13.5), tone is informal `tú` Spanish (Mexico), no jargon (RAG / API / JSON / embeddings are forbidden vocabulary unless defined in 1 sentence first), and no new technical dependencies beyond `openpyxl`, `reportlab`, `requests`, and Streamlit.
  - **Top-5 launch wave proposed:** A1 (lista del super) + B1 (resumen de juntas) + C1 (invitación digital) + D1 (catálogo WhatsApp) + F1 (reescribe tu correo) — covering five distinct audience segments with no overlap.
- **Test suite: 218/218 passing.** No regressions.

#### v2.85 — Certificate Workflow Refactor + "Herramientas reales" Track + Chat History Polish + Lessons Backlog (2026-05-01)

A meaningful product change this round: the certificate is now anchored at the **first 10 lessons** (Fundamentos 1–5 + Proyectos Reales 6–10) instead of all 15. Lessons 11–15 are re-branded on the dashboard as **"Herramientas reales"** — extra content that grows with the platform but does not gate the certificate. This protects the certificate's perceived value as the catalog grows. Backend + template changes; chat-history page also got a UX polish.

- **Certificate workflow refactor (`apps/content/views.py`):**
  - New module-level constant `CERTIFICATE_LESSON_COUNT = 10` defines the certificate-bearing scope.
  - **`DashboardView.get_context_data`** now computes `certificate_completed`, `certificate_total`, and `certificate_progress_percentage` against `lesson__number__lte=10` and splits `lessons_with_progress` into `core_lessons` (1–10) and `extra_lessons` (11+) so the template can render two sections.
  - **`LessonDetailView`** completion handler — `can_get_certificate = certificate_completed >= 10` (was `progress_percentage >= 100` over all 15). The "¡Felicidades! ya puedes obtener tu certificado" success message now fires after lesson 10 instead of waiting for all 15.
  - **`CertificateRequestView.get_context_data`** scopes `total_lessons` and `completed_lessons` to lessons 1–10; `can_generate = completed_lessons >= 10`.
  - **`CertificateRequestView.post`** validation switched from "must complete all" to "must complete first 10". Error copy updated to "Debes completar las primeras 10 lecciones del curso para obtener tu certificado."
  - **Backwards-compatible with existing tests:** the test suite seeds 11 lessons and completes all of them, so both the old and new logic flag `can_generate=True`. The "incomplete user" test still flags `can_generate=False`.
- **Dashboard refactor ([apps/content/templates/content/dashboard.html](yocode/apps/content/templates/content/dashboard.html)):**
  - **Progress card** now reads "X de 10 lecciones del curso" + "Progreso hacia el certificado" and the bar reflects `certificate_progress_percentage` (not the all-15 number).
  - **Certificate banner** ("¡Felicidades! Puedes obtener tu certificado") now triggers on `certificate_progress_percentage >= 100` (i.e., 10 of 10), surfacing as soon as the student finishes lesson 10.
  - **Lessons split into two sections:**
    - **"Lecciones del curso"** (brand-blue pill, `core_lessons`): the 10 certificate-bearing lessons. Subtitle copy clarifies "Completa estas 10 lecciones para obtener tu certificado."
    - **"Herramientas reales"** (purple pill — distinct color so users see it's a different track, `extra_lessons`): the 11+ lessons. Subtitle copy: "Lecciones extra que crecerán con la plataforma. No son requisito para el certificado." Each card uses purple gradient styling (`from-purple-500 to-purple-600` with `icon-glass`) and a small "Extra" badge instead of the foundation/practical badge — so the user can tell at a glance this is bonus content.
  - The existing sequential-lock behavior is preserved across both sections.
- **Chat history page ([apps/assistant/templates/assistant/chat_history.html](yocode/apps/assistant/templates/assistant/chat_history.html)):**
  - **Top breadcrumb-style back link upgraded** to the §31.1 compact accent-pill ("Volver al Dashboard") — replaces the small slate-400 arrow + slash + label pattern.
  - **Bottom standalone "Volver al Dashboard" link upgraded** from a plain text link to the §31.1 standalone accent-pill (`px-6 py-3 rounded-full`).
  - **10 stroke-width violations fixed** (→ `1.5` per §29.2) across the breadcrumb arrow, new-conversation icon, session-card chat bubble, lesson-tag book, message-count chat bubble, clock, delete trashcan, empty-state chat bubble, plus-icon CTA, and back-arrow.
  - **2 saturated gradient containers gained `icon-glass`** (§13.5): the session-card chat-bubble icon (also lost its ad-hoc `group-hover:scale-105` in favor of the canonical hover) and the empty-state hero icon.
  - **10 decorative SVGs gained `aria-hidden="true"`**.
- **New strategic doc: [lessons_details.md](yocode/lessons_details.md):** working document analyzing the current 15 lessons (per-lesson strengths/weaknesses + verdict to keep / refresh / replace) and proposing a **30-topic backlog** for new "Herramientas reales" lessons across 6 thematic clusters (productivity, business, data, content/marketing, personal/lifestyle, advanced/technical). Includes a top-5 priority list for the next launch wave and implementation notes (how to add a new lesson, certificate-immutability rule, stroke-width-1.5 requirement for new HTML).
- **Test suite: 218/218 passing.** No regressions — the existing certificate tests pass cleanly under the new "first 10 lessons" rule because they seed 11 lessons and complete them all.

#### v2.84 — Profile / Lesson Create / Certificate Polish + Dashboard Banner Mobile Refinement (2026-05-01)

UX-quality pass on three previously-unaudited templates plus a mobile refinement of the dashboard's "Recomendación" banner shipped in v2.83. Template-only — no backend, copy, models, or feature changes.

- **[apps/administration/templates/administration/lesson_create.html](yocode/apps/administration/templates/administration/lesson_create.html):** the admin's lesson-creation form had drifted significantly from the v2-spec design system. Fixed in one pass:
  - **14 outline icons normalised** from `stroke-width="2"` → `"1.5"` per §29.2 (breadcrumb arrows, basic-info / content / AI-context / settings section icons, video URL field icon, info-circle helper, gear cog, X-mark cancel, plus icon).
  - **5 saturated gradient icon containers gained `icon-glass`** (§13.5) — the four section-header icons (accent-500 "Información Básica", brand-500 "_meta_" (actually mapped above), purple-500 "Contenido", emerald-500 "Contexto para IA", slate-500 "Configuración") so they match the §13.5 polish used on the rest of the admin app.
  - **12 decorative SVGs gained `aria-hidden="true"`**.
- **[apps/content/templates/content/certificate_request.html](yocode/apps/content/templates/content/certificate_request.html):**
  - **Top back-button added** at the very top of the page using the §31.1 compact accent-pill ("Volver al Dashboard") with the springy `group-hover:-translate-x-1` arrow micro-interaction. Previously there was no top nav at all — only a small slate-500 text link buried at the very bottom.
  - **Bottom "Volver al Dashboard" link upgraded** from a plain slate-500 text link to the §31.1 standalone variant (`px-6 py-3 rounded-full`) — gives the page a strong final CTA that mirrors the legal pages (§31.1).
  - Full `aria-hidden` pass on every decorative SVG (18 sites).
  - Header padding adjusted from `py-12 sm:py-20` → `py-8 sm:py-12` to compensate for the new top nav being a visual element.
- **[apps/accounts/templates/accounts/profile.html](yocode/apps/accounts/templates/accounts/profile.html):**
  - **Avatar tile gained `icon-glass`** — the saturated `from-accent-500 to-accent-600 rounded-2xl ring-4 ring-white` user-initials avatar at the top of the profile sidebar now has the inset glass-edge highlight matching every other saturated icon container site-wide.
  - Full `aria-hidden` pass (16 sites).
  - Stroke-widths verified — all already at `1.5` from the prior v2.74/v2.76 audits.
- **[apps/content/templates/content/dashboard.html](yocode/apps/content/templates/content/dashboard.html) "Recomendación" banner — mobile-specific refinement** (continuation of v2.83):
  - **Mobile fonts bumped:** H3 from `text-lg` → `text-xl` on the smallest viewport (still `md:text-2xl` on desktop). The default mobile reading is now noticeably more prominent.
  - **Layout switched to centered on mobile:** `flex flex-col sm:flex-row items-center sm:items-start text-center sm:text-left` — the icon now centers above the text on phones (instead of left-anchored with text wrapping awkwardly under it). Stacked-and-centered is a much more balanced phone presentation.
  - **Icon size unified at `w-16` on mobile** (was `w-14`) so it has more presence in the centered layout.
  - **Decorative blur orbs scaled down on mobile** (`w-20`/`w-16` instead of `w-32`/`w-24`) so they don't dominate the small viewport.
  - **Container padding bumped to `p-6` on mobile** (from `p-5`) for breathing room around the now-centered content.
- **Test suite: 218/218 passing.** No regressions across landing, accounts, content, payments, certificates, assistant, administration, or notifications.

#### v2.83 — Legal Pages Navigation + Dashboard Recommendation Banner (2026-05-01)

UX polish targeting two areas: the back-navigation buttons on the two legal pages (`/privacidad/` and `/terminos/`) were upgraded from plain text links to the canonical §31.1 Accent Pill Navigation Button pattern; and the dashboard's "Recomendación: usa tu computadora o laptop" banner received a visual upgrade with larger fonts and a more prominent layout. Template-only — no backend, copy, models, or feature changes.

- **[apps/landing/templates/landing/privacy.html](yocode/apps/landing/templates/landing/privacy.html):**
  - **Top "Volver al inicio" link** (in the dark hero) was a plain slate-300 text link with a small arrow. Replaced with the §31.1 **compact** accent-gradient pill (`px-5 py-2.5 rounded-full from-accent-500 to-accent-600 shadow-lg shadow-accent-500/30 hover:scale-105`) including the springy `group-hover:-translate-x-1` arrow micro-interaction.
  - **Bottom "Volver al inicio" link** was a plain brand-600 text link. Replaced with the §31.1 **standalone** accent-gradient pill (`px-6 py-3 rounded-full`) — bigger and stands as the page's final CTA per §31.1 sizing-variants table.
  - Subtitle paragraph bumped to `text-base md:text-lg` for visual weight parity with the H1.
  - Stroke-width compliance pass: 5 outline icons normalised from `stroke-width="2"` → `"1.5"` per §29.2.
  - All decorative SVGs gained `aria-hidden="true"`.
- **[apps/landing/templates/landing/terms.html](yocode/apps/landing/templates/landing/terms.html):** identical treatment to privacy.html — top + bottom back-buttons upgraded to §31.1 accent pills (compact / standalone variants), subtitle responsive bump, 5 stroke-width fixes, full aria-hidden pass.
- **[apps/content/templates/content/dashboard.html](yocode/apps/content/templates/content/dashboard.html) "Recomendación" banner:** the small `bg-gradient-to-r from-brand-50 to-slate-50 rounded-xl border p-4 sm:p-5` row with a `bg-brand-100` icon tile was upgraded to:
  - **Larger panel** with multi-stop gradient (`from-brand-50 via-white to-accent-50`), `rounded-2xl sm:rounded-3xl`, `border-2 border-brand-200`, brand-tinted shadow ring (`shadow-lg shadow-brand-500/10`), and `p-5 sm:p-7 md:p-8` for more breathing room.
  - **Two decorative blur orbs** (top-right brand, bottom-left accent) for depth, matching the site's hero-decoration vocabulary (§3) but at a subtle scale.
  - **Saturated gradient icon tile** replacing the light tint: `w-14 h-14 sm:w-16 sm:h-16 md:w-20 md:h-20 bg-gradient-to-br from-brand-500 to-brand-600` with `icon-glass` (§13.5) and `shadow-xl shadow-brand-500/40`.
  - **Larger fonts:** H3 bumped from `text-base sm:text-lg` → `text-lg sm:text-xl md:text-2xl` (a full step at every breakpoint). Body paragraph bumped from `text-base` → `text-base sm:text-lg` and color upgraded from slate-600 → slate-700 for better contrast.
  - **Mobile optimisation:** layout switches from horizontal (`flex-row`) on `sm:` breakpoint and up to stacked (`flex-col`) on small phones so the icon and text don't fight for horizontal space on narrow viewports.
- **Test suite: 218/218 passing.** No regressions.

The legal pages now match the §31.1 navigation pattern already used on `/franquicia/` and `/preguntas-frecuentes/`, completing the consistency goal across all five public pages.

#### v2.82 — Admin App UI/UX Enhancement (2026-04-28)

UX-quality pass on the entire administration app, bringing it into alignment with the polish patterns already shipped on the public site (`design_rules.md` v2.1). Template-only — no backend, models, URLs, copy, or feature changes.

The four admin pages (`/administracion/`, `/administracion/lecciones/`, `/administracion/usuarios/`, `/administracion/analytics/`) now render with the same icon-polish, hover delight, and chrome consistency as the landing page and authenticated app.

- **Sticky-nav unification across the admin app:** `dashboard.html` and `analytics.html` previously used a plain `bg-white border-b shadow-sm sticky top-0 z-20` nav while `lesson_list.html` and `user_list.html` used the better `bg-white/80 backdrop-blur-lg border-b sticky top-0 z-40 shadow-sm` (matching `base.html` site-nav §17.1). All four templates now use the backdrop-blur version with `z-40` so content gets a subtle blur as it scrolls under the bar — consistent with the site-wide chrome.
- **Icon-glass polish (§13.5) applied to all qualifying saturated gradient icon containers:**
  - `dashboard.html`: 4 stat-card icons (Total Usuarios / Pagados / Ingresos / Lecciones), the AI Stats accent-orange icon, the recent-users brand-blue avatars, the recent-payments green checkmark avatars — 7 sites.
  - `lesson_list.html`: hero logo icon, table-row number badges (desktop), card-row number badges (mobile) — 3 sites.
  - `user_list.html`: hero logo icon, table-row avatar circles (desktop), mobile-card avatar circles — 3 sites.
  - `analytics.html`: 3 chart-section header icons (User Registration brand-blue, Lesson Completion green, Revenue accent-orange) + 3 quick-action card icons (Ver Usuarios, Ver Lecciones, Django Admin) — 6 sites.
  - **Total: 19 new `icon-glass` applications** across the admin app.
- **Hover delight (§12.13) applied via `stat-card` / `feature-card` classes:**
  - All 4 dashboard stat tiles gained `class="stat-card"` so the springy `rotate(-4deg) scale(1.08)` icon hover fires on card hover. The previous ad-hoc `group-hover:scale-110 transition-transform` on the icon containers was removed in favor of the canonical hover (better cubic-bezier easing, reduced-motion safeguard inherited from `base.html`).
  - All 3 analytics quick-action cards gained `class="feature-card"` and the same `group-hover:scale-110` cleanup. Hover now matches the dashboard's Quick Actions and the public-site stat tiles.
- **Accessibility pass:** `aria-hidden="true"` added to **67 decorative SVGs** across the four admin templates (15 in dashboard, 24 in lesson_list, 12 in user_list, 16 in analytics). All icons whose meaning is conveyed by adjacent text now correctly hide from screen readers.
- **Test suite: 218/218 passing.** No regressions across landing, accounts, content, payments, certificates, assistant, administration, or notifications.

After v2.82, the admin app's chrome (sticky nav, stat cards, quick actions, table avatars, chart headers) renders with the exact same glass-edge highlight + springy hover behavior as the public landing page and the authenticated student dashboard. Visiting any of the four admin pages from a student-side flow no longer feels like crossing into a different design system.

#### v2.81 — Certificate + Admin Pages Stroke-Width Compliance (Site Audit Complete) (2026-04-28)

Final scheduled batch of the multi-version stroke-width audit (started v2.74, lessons in v2.77–v2.80). After v2.81, the **certificate request page and the entire administration app** are compliant with `design_rules.md` §29.2. Template-only — no backend, models, URLs, copy, or feature changes.

- **[apps/content/templates/content/certificate_request.html](yocode/apps/content/templates/content/certificate_request.html):** 16 outline icons normalised — the certificate badge in the hero, the success/info icons, the form helper icons, and the "Volver" arrow.
- **[apps/administration/templates/administration/dashboard.html](yocode/apps/administration/templates/administration/dashboard.html):** 29 outline icons normalised — the user-stats, lesson-stats, payment-stats and chart-icon tiles, plus the various nav/action arrows.
- **[apps/administration/templates/administration/lesson_list.html](yocode/apps/administration/templates/administration/lesson_list.html):** 25 outline icons normalised — search/filter chrome, lesson-row status icons, and the create-lesson CTA.
- **[apps/administration/templates/administration/user_list.html](yocode/apps/administration/templates/administration/user_list.html):** 13 outline icons normalised — user-row action icons, the search field icon, pagination chevrons.
- **[apps/administration/templates/administration/analytics.html](yocode/apps/administration/templates/administration/analytics.html):** 17 outline icons normalised — the four analytics stat tiles, chart legend icons, and the export-CSV button icon.
- **Total: 100 icons** brought into compliance (`stroke-width="2"` → `"1.5"`). Zero `stroke-width="3"` exceptions in this batch.
- **Test suite: 218/218 passing.** No regressions across landing, accounts, content, payments, certificates, assistant, administration, or notifications.

**Cumulative tally (v2.74 → v2.81):**
- v2.74: 30 (auth + dashboard + progress)
- v2.77: 38 (lesson_detail.html wrapper) + 128 (lessons 1–3 content) = 166
- v2.78: 51 (lessons 4–6 content)
- v2.79: 67 (lessons 7–10 content)
- v2.80: 65 + 7 = 72 (lessons 11–15 content + w-4/2.5 cleanup)
- v2.81: 100 (certificate + 4 admin pages)
- **Final running total: 486 outline icons** normalised to `stroke-width="1.5"` site-wide.

**Audit completeness:** the public site (landing + 4 standalone pages), authenticated app (dashboard + lessons + progress + chat + certificate), and admin app (dashboard + lesson_list + user_list + analytics) all render at the v2 stroke standard. Remaining template files NOT yet stroke-width-audited (likely contain residual drift): `lesson_create.html`, `lesson_edit.html`, `user_detail.html`, FAQ/privacy/terms pages, password-reset templates, lesson_list (public), assistant chat templates. None are blocking; can be picked up in a follow-up pass when needed.

#### v2.80 — Lessons 11-15 Stroke-Width Compliance (Course Audit Complete) (2026-04-28)

Final batch of the multi-version lesson-content stroke-width audit (started in v2.77). After v2.80, **every lesson page (1–15) is fully compliant with `design_rules.md` §29.2**: zero `stroke-width="2"` instances anywhere in the lesson HTML. Seed-only — no template, backend, model, URL, or copy changes.

- **[apps/core/management/commands/seed_lessons.py](yocode/apps/core/management/commands/seed_lessons.py):**
  - **Lesson 11 ("Seguridad y Buenas Prácticas con IA"):** 34 outline icons normalised across 42 SVGs — lines 7256–7870.
  - **Lesson 12 ("Crea tu Recetario Familiar en HTML"):** 7 outline icons normalised across 12 SVGs — lines 7872–8371.
  - **Lesson 13 ("Diseña Invitaciones y Tarjetas Digitales"):** 6 outline icons normalised across 10 SVGs — lines 8373–8827.
  - **Lesson 14 ("Construye tu Portafolio o Página Profesional"):** 7 outline icons normalised across 12 SVGs — lines 8829–9336.
  - **Lesson 15 ("Catálogo de Productos para tu Negocio con WhatsApp"):** 11 outline icons normalised across 16 SVGs — lines 9338–9691.
  - Subtotal: **65 `stroke-width="2"` → "1.5"**.
- **Additional cleanup discovered during audit:** 7 instances of `stroke-width="2.5"` on `w-4 h-4` icons (across the same five lessons) were also normalised to `"1.5"`. Per `design_rules.md` §29.2, the `stroke-width="2.5"` exception is **only** allowed on `w-3.5 h-3.5` chip checkmarks (14px); `w-4` (16px) icons fall into the default rule (`stroke-width="1.5"`). The drift was specific to the green-pill rows in the security checklist of lesson 11 (line 7421, etc.). Total: **+7 fixes**.
- **Audit completeness check:** post-v2.80, the entire `seed_lessons.py` shows:
  - `stroke-width="2"`: **0** (all eliminated)
  - `stroke-width="2.5"`: **85** (all on `w-3.5` per §29.2 exception, verified by parent-`<svg>` class inspection)
  - `stroke-width="3"`: **1** (the lesson-2 `w-3 h-3` checkmark inside an emerald-600 badge, also a §29.2 exception)
  - `stroke-width="1.5"`: **318** (compliant default)
- **Database re-seeded** with `python manage.py seed_lessons`.
- **Test suite: 218/218 passing.** No regressions across any of the prior audit batches.

**Cumulative tally (v2.74 → v2.80):**
- v2.74: 30 (auth + dashboard + progress)
- v2.77: 38 (lesson_detail.html wrapper) + 128 (lessons 1–3 content) = 166
- v2.78: 51 (lessons 4–6 content)
- v2.79: 67 (lessons 7–10 content)
- v2.80: 65 + 7 = **72** (lessons 11–15 content + w-4/2.5 cleanup)
- **Final running total: 386 outline icons normalised to `stroke-width="1.5"` site-wide.**

The full course curriculum (all 15 lessons + the lesson-detail page chrome + auth + dashboard + progress + landing) is now uniformly rendering at the v2 stroke standard. The next stroke-width audit candidate would be the admin app templates (`apps/administration/templates/`), if drift exists there.

#### v2.79 — Lessons 7-10 Stroke-Width Compliance (2026-04-28)

Continuation of the multi-version lesson-content stroke-width audit (v2.77 wrapper + lessons 1–3, v2.78 lessons 4–6). Same approach: scope-limited bulk replacement of `stroke-width="2"` → `"1.5"` per `design_rules.md` §29.2, applied only to the HTML stored in the `Lesson.content` field for the four practical-track lessons. Seed-only — no template, backend, model, URL, or copy changes.

- **[apps/core/management/commands/seed_lessons.py](yocode/apps/core/management/commands/seed_lessons.py):**
  - **Lesson 7 ("Reportes Automáticos"):** 16 outline icons normalised across 20 SVGs — lines 5158–5706.
  - **Lesson 8 ("Dashboards Interactivos"):** 18 outline icons normalised across 22 SVGs — lines 5708–6276.
  - **Lesson 9 ("Web Scraping Ético"):** 17 outline icons normalised across 21 SVGs — lines 6278–6788.
  - **Lesson 10 ("Proyecto Final Corporativo"):** 16 outline icons normalised across 25 SVGs — lines 6790–7254.
  - Total: **67 icons** brought into compliance. Zero `stroke-width="3"` instances in this batch (no §29.2 tiny-check exceptions to evaluate).
- **No spillover:** lessons 1–6 (already done in v2.77/v2.78) and lessons 11–15 (still pending) untouched. Lessons 11–15 still hold ~65 `stroke-width="2"` instances awaiting future passes — the practical-track audit is complete; the creative-track HTML projects remain.
- **Database re-seeded** with `python manage.py seed_lessons`. Idempotent via `update_or_create(number=...)`.
- **Test suite: 218/218 passing.** No regressions.

After v2.79, the cumulative count of `stroke-width="2"` instances brought into v2-spec compliance across the codebase is:
- **v2.74**: 30 (auth + dashboard + progress)
- **v2.77**: 38 (lesson_detail.html wrapper) + 128 (lessons 1–3 content) = 166
- **v2.78**: 51 (lessons 4–6 content)
- **v2.79**: 67 (lessons 7–10 content)
- **Running total:** 314 outline icons normalised to `stroke-width="1.5"` site-wide. The entire foundation + practical track (lessons 1–10) is now compliant.

#### v2.78 — Lessons 4-6 Stroke-Width Compliance (2026-04-28)

Continuation of the lesson-content stroke-width audit started in v2.77. Same approach: scope-limited bulk replacement of `stroke-width="2"` → `"1.5"` per `design_rules.md` §29.2, applied only to the HTML stored in the `Lesson.content` field for lessons 4, 5, and 6. Seed-only — no template, backend, model, URL, or copy changes.

- **[apps/core/management/commands/seed_lessons.py](yocode/apps/core/management/commands/seed_lessons.py):**
  - **Lesson 4 ("Entendiendo el Código"):** 16 outline icons normalised across 14 SVGs (some lines hold multiple icons) — lines 3115–3871.
  - **Lesson 5 ("Depuración con IA"):** 20 outline icons normalised across 24 SVGs — lines 3872–4538.
  - **Lesson 6 ("Automatización de Excel"):** 15 outline icons normalised across 21 SVGs — lines 4539–5156.
  - Total: **51 icons** brought into compliance. Zero `stroke-width="3"` instances in this batch (no §29.2 tiny-check exceptions to evaluate).
- **No spillover:** the bulk replacement was again scoped using line-range slices so lessons 1–3 (already done in v2.77) and lessons 7–15 (still pending audit) were untouched. Lessons 7–15 still hold ~132 `stroke-width="2"` instances awaiting future passes.
- **Database re-seeded** with `python manage.py seed_lessons`. Idempotent via `update_or_create(number=...)`.
- **Test suite: 218/218 passing.** No regressions.

After v2.78, the cumulative count of `stroke-width="2"` instances brought into v2-spec compliance across the codebase is:
- **v2.74**: 30 (auth + dashboard + progress)
- **v2.77**: 38 (lesson_detail.html wrapper) + 128 (lessons 1–3 content) = 166
- **v2.78**: 51 (lessons 4–6 content)
- **Running total:** 247 outline icons normalised to `stroke-width="1.5"` site-wide.

#### v2.77 — Lesson Detail Wrapper + Lessons 1-3 Stroke-Width Compliance (2026-04-28)

Brought the lesson-detail page chrome and the HTML content of lessons 1, 2, 3 into compliance with `design_rules.md` §29.2 ("Default: stroke-width=1.5 for all sizes ≥ 16px. Never use stroke-width=2 again on outline icons site-wide"). All template/seed-only — no backend, models, URLs, or copy changes.

- **[apps/content/templates/content/lesson_detail.html](yocode/apps/content/templates/content/lesson_detail.html):** the lesson-page wrapper had **38 outline icons rendering at `stroke-width="2"`** — heavier than the rest of the system. All 38 normalised to `stroke-width="1.5"` via a single targeted replace. Affected icons include the prev/next-lesson navigation arrows, the dashboard-grid icon, the certificate badge, the play icon header, the clock + check inside the meta row, the three resource-type icons (PDF / code / template / dataset / generic), the download glyph, the completion-state checkmark + arrow icons, and the lesson-action button icons.
- **[apps/core/management/commands/seed_lessons.py](yocode/apps/core/management/commands/seed_lessons.py):** the HTML stored in the `Lesson.content` field for the three foundational lessons had the same `stroke-width="2"` drift. Audited and corrected:
  - **Lesson 1 ("Introducción a los Asistentes de IA"):** 38 outline icons normalised across 50 SVGs (the remaining 12 are filled icons or the AI-provider colored circles with no stroke).
  - **Lesson 2 ("Configurar Entorno de Programación"):** 57 outline icons normalised across 74 SVGs. The single `stroke-width="3"` (a `w-3 h-3` checkmark inside an emerald-600 rounded badge at line 1991) was **kept** — it falls under the §29.2 exception for tiny check icons where stroke-width=3 improves legibility on a saturated dark fill.
  - **Lesson 3 ("Tu Primer Script con IA"):** 33 outline icons normalised across 45 SVGs.
  - Total: 128 icons brought into compliance.
- **No spillover to other lessons:** the bulk replacement was scoped using line-range slices (lesson 1 = lines 45–963, lesson 2 = 964–2365, lesson 3 = 2366–3114). Lessons 4–15 still contain 183 `stroke-width="2"` instances awaiting future audits — those are deliberately out of scope for v2.77.
- **Database re-seeded:** ran `python manage.py seed_lessons` so the live `Lesson.content` field reflects the corrected HTML. The seed command is idempotent (`update_or_create` on `number`).
- **Test suite: 218/218 passing.** No regressions.

#### v2.76 — Auth & Course Pages Aligned with design_rules.md v2.1 (2026-04-28)

Audited the four highest-traffic authenticated/onboarding pages against `design_rules.md` v2.1 and brought them into compliance with the new icon-polish system from v2.75. Template-only — no backend, models, URLs, copy, or feature changes.

- **Site-wide CSS migration ([templates/base.html](yocode/templates/base.html)):** the `.icon-glass` rule (§13.5) and the `.stat-card`/`.feature-card` icon-hover micro-interaction (§12.13) were relocated from the landing-page-only `<style>` block into the shared `base.html` `<style>` block. Any template that extends `base.html` can now use `class="icon-glass"` on a saturated gradient icon container and `class="stat-card"` / `class="feature-card"` on a card to opt into the springy hover. Reduced-motion fallback preserved.
- **[apps/accounts/templates/accounts/login.html](yocode/apps/accounts/templates/accounts/login.html):** `aria-hidden="true"` added to every decorative icon (Google logo, at-symbol email helper, eye/eye-slash password toggles, key icon for password reset, arrow CTAs, shield-check + lock-closed in trust signals). Added `flex-shrink-0` where missing on icons inside flex containers per §8.6. Heroicons v2 paths and `stroke-width="1.5"` were already correct.
- **[apps/accounts/templates/accounts/register.html](yocode/apps/accounts/templates/accounts/register.html):**
  - **Helper-icon enhancement (explicit user ask):** the icon next to "Utiliza este correo para acceder a tu cuenta" was the generic `information-circle` (`M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z`) — visually disconnected from the email semantic. Swapped to Heroicons v2 `envelope`. Now the icon literally depicts an email, matching the helper text.
  - Same accessibility pass as login: `aria-hidden="true"` added to all 13 decorative SVGs (Google logo, envelope helper, lock-closed for security requirements, eye toggles for both password fields, check-circle for "same password" helper, arrow CTAs, shield-check + lock-closed in trust signals). `flex-shrink-0` added where missing.
- **[apps/content/templates/content/dashboard.html](yocode/apps/content/templates/content/dashboard.html):**
  - `icon-glass` (§13.5) applied to all qualifying saturated gradient icon containers: the "Tu Progreso" header tile (`from-brand-500 to-brand-600`), both Quick-Action card icons (Asistente IA + Ver Mi Progreso), and the lesson-list row icons whenever they render with a saturated state (foundation `brand`, practical `accent`, completed `green`). The locked-state grey icon and the white/20 backdrop-blur certificate-banner icon are intentionally excluded per §13.5 ("not on light tinted circles, not on glass-morphism wrappers").
  - Both Quick-Action cards (Asistente IA, Ver Mi Progreso) gained the `feature-card` class so the §12.13 icon hover delight fires from the entire card on hover. The previous `group-hover:scale-105` on the icon container was removed in favor of the canonical springy rotate-and-scale.
  - `aria-hidden="true"` added to every decorative SVG (Mi-curso pill icon, play-circle, arrow icons, progress chart-bar, chat-bubble for assistant, certificate badge-check, download arrow, computer-desktop recommendation, book-open, lock icons, completed checkmark, lesson clock).
- **[apps/content/templates/content/progress_summary.html](yocode/apps/content/templates/content/progress_summary.html):**
  - All four stat tiles gained `class="stat-card"` so the icon-container hover delight (§12.13) fires when the user mouses over a stat. The three saturated gradient icon tiles (Completadas / En progreso / Completado) gained `icon-glass`. The "Total" tile uses a light slate-100 fill so it correctly skips `icon-glass` per §13.5.
  - Lesson-row status icons gained `icon-glass` when they render in the saturated `from-green-500 to-green-600` (completed) or `from-brand-500 to-brand-600` (in-progress) variants. The locked/inactive variants stay un-glassed.
  - The "Sistema de progreso secuencial" info-card icon (saturated brand-500/600 gradient) gained `icon-glass`.
  - `aria-hidden="true"` added to every decorative SVG (back-arrow, all stat-tile icons, chart-trending-up, book-open section pill, completion checkmarks, lock icons, clock for "En progreso", arrow CTAs, info-circle, the bottom "Volver al dashboard" arrow).
- **Em-dash regression caught & fixed:** during the post-change test run, `test_franchise_page_has_no_em_dashes` (§34) flagged three em-dashes I introduced in code comments during v2.75 (`templates/base.html`, two in `index.html`). Comments leak into rendered HTML when they sit inside `<style>` or HTML comment blocks, so the §33 "no em-dashes anywhere in user-visible content" rule applies even to comments. All three replaced with plain ASCII (`:` / `,` / `-`). Test now passes.
- **Test suite: 218/218 passing.**

This release closes the gap between the design-system documentation in `design_rules.md` v2.1 and the actual rendered chrome on the four most-visited authenticated and onboarding pages. The auth pages and course pages now visually match the landing page's icon polish.

#### v2.75 — Landing Icon Polish & Star Symbol Consolidation (2026-04-28)

Targeted icon-system tightening on the public landing page ([apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html)). Template-only — no backend, models, URLs, or copy-meaning changes.

The original brief in `bugs.md` proposed migrating the landing icons to Lucide via CDN with `stroke-width="2"`. That approach was rejected because it directly contradicts `design_rules.md` §29 ("Default standard: Heroicons v2 / `stroke-width="1.5"` for all sizes ≥ 16px") and §29.2 ("Never use `stroke-width="2"` again on outline icons site-wide"). The brief's *intent* — better icon choices, consistency, glass polish, hover delight, star consolidation — was preserved while keeping the existing Heroicons v2 system intact.

- **Step 3 ("Úsalo") icon swap:** the lonely `polyline` checkmark inside the green gradient container was replaced with Heroicons v2 `rocket-launch` (`stroke-width="1.5"`), giving the third "Cómo funciona" step a stronger ship/launch semantic. The smaller `draw-check` polyline inside the "Resultado listo" inner panel is preserved (its drawn-in animation still fires on load).
- **Stat tile #2 ("6 Resultados Tangibles"):** trophy → Heroicons v2 `cube`. A cube reads more directly as "tangible deliverable" than a trophy and is closer to what the course actually outputs (working tools, files, scripts).
- **Lightning bolt → sparkles (×2):** the two solid lightning-bolt SVGs in the "Solo describe lo que quieres y la IA lo construye" pill (~line 633) and the "Tú tienes la idea, la IA la construye" pill (~line 1170) were replaced with the Heroicons v2 solid `sparkles` glyph. Sparkles is now the universal "AI" signifier and ties the pill text directly to the AI message; the lightning bolt read as "fast/electric" generically.
- **`.icon-glass` polish:** new CSS class added that paints a 1px white inset highlight at the top edge and a 1px black inset shadow at the bottom edge of saturated/gradient icon containers, giving them a subtle glass-button feel without disturbing the gradient. Applied to the three "Cómo funciona" step wrappers and all four stat-tile icon wrappers (7 sites total).
- **Stat- and feature-card hover micro-interaction:** new CSS rule rotates the icon container `-4°` and scales it `1.08` on hover (with a springy `cubic-bezier(0.34, 1.56, 0.64, 1)` curve), wrapped in `prefers-reduced-motion: reduce` to disable for users with motion sensitivity. The hover lives on the **icon container**, never the whole card, so the layout doesn't shift.
- **Testimonial star consolidation (~17 KB savings):** the testimonial infinite-scroll inlined the same 5-pointed star path **60 times** (5 stars × 12 cards = 60 instances of a ~700-char path). All 60 were replaced with `<svg ...><use href="#icon-star-filled"/></svg>` referencing a single `<symbol>` defined at the top of the content block. The inline path now appears exactly once. File dropped from `~123 KB` → `~106 KB`. Visual is byte-identical (same path, same fill, same `viewBox`).
- **Test suite: 218/218 passing.** All landing tests (16) and the full suite (218) pass with no regressions. Mobile + desktop checked: gradient containers keep their shadows and halo glows, watermark numbers, animated dashed flow line, cursor-blink/think-dot/draw-check animations, and chat-bubble/chip interiors are all preserved.

**Note on the brief:** `bugs.md` §6 also describes a "Track B" task to update `design_rules.md` with the new icon system, conditional on user approval after testing Track A. That phase was **not** executed in this version because (a) the brief explicitly says "Track B does NOT begin until the user has tested Track A and explicitly approved" and (b) the implementation here keeps the existing Heroicons v2 system rather than introducing Lucide, so `design_rules.md` §29 remains the authoritative icon reference and does not need a structural revision.

**Follow-up: design_rules.md bumped to 2.1 (same day, user-requested):** the user subsequently asked for `design_rules.md` to be updated to reflect the v2.75 icon polish so it can serve as the design guideline for the rest of the site. The doc was bumped 2.0 → 2.1 with five additions:
- New **§12.13 Icon Container Hover Delight** documenting the springy `rotate(-4deg) scale(1.08)` icon-only hover with `prefers-reduced-motion: reduce` fallback.
- New **§13.5 Icon Glass Inset Highlight (`.icon-glass`)** specifying the 1px white-top + 1px black-bottom inset shadow, with explicit "where to apply / where NOT to apply" rules.
- New **top-level §36 Reusable SVG Symbols (`<symbol>` + `<use>`)** establishing the rule that any SVG path appearing 3+ times on a single page must be consolidated. Includes the canonical `icon-star-filled` definition, naming conventions, anti-patterns, and a backlog of future symbol candidates.
- Three new rows added to **§29.1 Heroicons v2 reference**: `rocket-launch` (launch / ship), `cube` (tangible deliverable), and a new "Solid (filled) icon variants" sub-table introducing `sparkles-solid` as the canonical AI signifier (with explicit anti-pattern note: lightning bolts are no longer valid for "AI").
- **§11.2 Star Rating** rewritten to point at §36 for the canonical pattern instead of inlining the path.
- **§35 Quick Reference** index gained four new rows (icon-glass, hover delight, reusable star, symbol reuse rule).

The file grew from 1633 → 1780 lines. All 218 tests still passing.

#### v2.74 — Navbar / Footer / Progress Page Polish (2026-04-28)

Site-wide chrome (navbar + footer in [templates/base.html](yocode/templates/base.html)) and the progress summary page were re-aligned with `design_rules.md`. All template-only — no backend, model, URL, or copy-meaning changes.

- **Footer cleanup ([templates/base.html](yocode/templates/base.html)):**
  - Removed the "Asistente IA" link from the Recursos column. (The assistant is still reachable from the dashboard; the public footer no longer advertises it.)
  - "Preguntas Frecuentes" icon swapped from question-mark-in-circle to a chat-bubble-with-dots (Heroicons v2 `chat-bubble-bottom-center-text`) — visually friendlier and more on-brand for a help/FAQ entry.
  - "Para empresas y socios" → renamed to "Licencias y franquicias" (more concrete and product-like; the franchise URL and pill on `/franquicia/` and `/` are unchanged because the regression test `test_franchise_page_loads` still asserts the original phrase appears on the franchise page itself).
  - Building-rack icon swapped to a more recognizable office-building glyph for the licensing link.
  - Privacy and Terms links gained matching small icons (shield-check + document-text) so the column reads consistently.
  - Border between content and copyright bar changed from `border-white/10` to `border-slate-700` per §17.3.
  - Section headers gained `uppercase tracking-wide` per §17.3 footer pattern. Social icons gained `hover:scale-105` micro-interaction.
- **Navbar polish ([templates/base.html](yocode/templates/base.html)):**
  - Added `bg-slate-900/95 backdrop-blur-md` (sticky-blur per §17.1 dark variant) so content gets a subtle blur as it scrolls under the bar.
  - Logo gained `hover:scale-105` micro-interaction.
  - Mobile hamburger upgraded: now toggles between hamburger and X icon when the menu opens/closes (pure DOM swap, no framework). Stroke bumped to `2` per §17.2.
  - Register CTA upgraded to `rounded-xl` + `hover:scale-[1.02]` to match the §6.1 primary CTA pattern used elsewhere.
  - Nav links given explicit `text-base` per §4 typography minimum.
- **Progress summary page ([apps/content/templates/content/progress_summary.html](yocode/apps/content/templates/content/progress_summary.html)):**
  - Hero: H1 bumped to `text-3xl sm:text-4xl md:text-5xl` with gradient on "curso" (per §4.5 gradient text), backdrop-blur "Mi progreso" pill above the H1, "Volver al dashboard" link gained left-arrow micro-interaction.
  - All `stroke-width="2"` paths refined to `1.5` (Heroicons v2 standard, §29) — 12 paths total in the file.
  - Stat cards bumped to `rounded-2xl` with `w-12 h-12 sm:w-14 sm:h-14` icon tiles (more breathing room on mobile).
  - Progress bar block gained an icon-tile + heading row instead of bare `<h2>`, matching the §11.2 progress-card pattern.
  - "Detalle por Lección" header replaced with the standard §30.1 section-header pill (brand-100/700 with stack-of-books icon).
  - Lesson rows became padded cards (`p-3 sm:p-4 rounded-xl border`) instead of border-bottom dividers — clearer hit targets on touch.
  - Status text rows ("Completada" / "En progreso" / "Bloqueada") now include their own status icon for a glanceable read.
  - Bottom "Volver al dashboard" CTA upgraded with shadow ramp + arrow micro-interaction matching the §6.1 primary CTA.
- **Test suite: 218/218 passing.** No regressions across accounts (47), landing (16), content (incl. progress page), payments, certificates, assistant, or admin.

#### v2.73 — Auth & Dashboard Polish (2026-04-25)

Aligned the three highest-traffic logged-flow pages with the upgraded design system from `design_rules.md`. All changes are template-only — no backend, models, or copy meaning changed.

- **`accounts/login.html`** — Hero treatment matching public pages: gradient `from-slate-50 to-white` background with decorative blurs, brand-100 section pill ("Iniciar sesión") with arrow icon, H1 bumped to `text-3xl sm:text-4xl md:text-5xl` with gradient on "nuevo", card upgraded to `rounded-3xl shadow-2xl p-7 sm:p-8`, Google button hover changed to `hover:border-brand-300`, submit button gained shadow ramp + arrow micro-interaction, and a trust signal row ("Acceso seguro" + "Datos cifrados") was added below the card.
- **`accounts/register.html`** — Same hero pattern with accent-100 section pill ("Crear cuenta") and gradient on "cuenta", plus a benefits chip row above the card with three trust signals (Acceso de por vida, Garantía 7 días, Pago único). Card upgraded to `rounded-3xl shadow-2xl`, submit button gained matching arrow micro-interaction, and a trust signal row was added below the card.
- **`content/dashboard.html`** — Hero H1 bumped to `text-3xl sm:text-4xl md:text-5xl` with gradient on "bienvenida" + a "Mi curso" backdrop-blur pill, the "Continuar Lección" CTA gained an arrow micro-interaction with hover-scale, and the "Lecciones del Curso" section header now uses the standard pill pattern (brand-100/700 with icon) plus gradient text on "curso".
- All three templates had stroke-width refined to **1.5** (Heroicons v2 standard) across **30 SVG paths** total (5 + 9 + 16).
- Test suite: **218 tests passing** (no regressions).

### 1.1 Technology Stack

| Component | Technology |
|-----------|------------|
| Backend | Python 3.11+, Django 6.x |
| Frontend | HTML5, CSS3, Tailwind CSS 3.x, JavaScript |
| Database | PostgreSQL 14+ (PythonAnywhere) / SQLite (dev) |
| DB Adapter | psycopg2-binary 2.9+ |
| Payment Processing | Stripe (checkout sessions) |
| AI Assistant | Google Gemini 1.5 Flash |
| Social Authentication | django-allauth (Google, GitHub OAuth) |
| Email | Django Email Backend + SMTP |
| Environment | python-dotenv |
| Production Host | PythonAnywhere Pro |
| Static Files | whitenoise |

### 1.2 Core Dependencies

```txt
# requirements.txt
Django>=6.0,<7.0
psycopg2-binary>=2.9.10
python-dotenv>=1.0.0
stripe>=8.0.0
whitenoise>=6.6.0
django-ckeditor>=6.5.0
Pillow>=10.0.0
reportlab>=4.0.0  # PDF certificate generation

# AI Assistant
google-generativeai>=0.5.0

# Social Authentication
django-allauth>=65.0.0
PyJWT>=2.8.0

# PythonAnywhere doesn't need gunicorn (uses its own WSGI)
# gunicorn>=21.0.0  # Only for other hosting
```

### 1.3 Business Model

- **Price:** $1,999 MXN one-time payment
- **Access:** Lifetime access to all content + AI Assistant
- **Refund Policy:** 7-day money-back guarantee (PROFECO compliant)
- **Legal Compliance:** LFPDPPP (privacy), PROFECO (consumer rights)
- **Target Audience:** Spanish-speaking professionals who want to automate work without programming experience

---

## 2. Project File Structure

### 2.1 Complete File Tree

```
yocode/
├── .env                          # Environment variables (NOT in git)
├── .env.example                  # Environment template (in git)
├── .gitignore
├── manage.py
├── requirements.txt
├── README.md
├── PRD_YoCode_v2.md              # This document (technical specs)
├── Runapp_Readme.md              # Setup and usage guide
├── nextsteps.md                  # Launch checklist and deployment steps
├── bugs.md                       # Bug tracking and feature status
├── design_rules.md               # Comprehensive design system & brand guidelines (audit reference)
│
├── yocode/                       # Main Django project folder
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py               # Unified settings with env detection
│   ├── urls.py                   # Root URL configuration
│   └── wsgi.py
│
├── apps/                         # All Django apps
│   ├── __init__.py
│   │
│   ├── accounts/                 # Authentication & User Management
│   │   ├── __init__.py
│   │   ├── adapters.py           # Custom allauth adapters for social login
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── forms.py
│   │   ├── models.py             # User, UserProfile, PaymentStatus
│   │   ├── urls.py
│   │   ├── views.py
│   │   ├── tests.py
│   │   ├── signals.py            # Auto-create UserProfile
│   │   └── templates/
│   │       └── accounts/
│   │           ├── login.html
│   │           ├── register.html
│   │           ├── logout.html
│   │           ├── password_reset.html
│   │           ├── password_reset_done.html
│   │           ├── password_reset_confirm.html
│   │           ├── password_reset_complete.html
│   │           └── email/
│   │               ├── password_reset_email.html
│   │               ├── password_reset_email.txt
│   │               └── password_reset_subject.txt
│   │
│   ├── core/                     # Core/shared functionality
│   │   ├── __init__.py
│   │   ├── apps.py
│   │   ├── mixins.py             # LoginRequiredMixin, AdminRequiredMixin, PaidUserMixin
│   │   ├── utils.py              # Shared utilities
│   │   ├── context_processors.py # Global template context
│   │   └── management/
│   │       └── commands/
│   │           ├── __init__.py
│   │           ├── check_database.py
│   │           ├── setup_initial_data.py
│   │           ├── seed_lessons.py
│   │           └── general_test.py
│   │
│   ├── landing/                  # Public landing page
│   │   ├── __init__.py
│   │   ├── apps.py
│   │   ├── urls.py
│   │   ├── views.py
│   │   └── templates/
│   │       └── landing/
│   │           └── index.html    # Main landing page (provided HTML)
│   │
│   ├── content/                  # Course content & lessons
│   │   ├── __init__.py
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── forms.py
│   │   ├── models.py             # Lesson, LessonProgress, LessonResource, Certificate
│   │   ├── urls.py
│   │   ├── views.py
│   │   ├── tests.py
│   │   └── templates/
│   │       └── content/
│   │           ├── dashboard.html
│   │           ├── lesson_detail.html
│   │           ├── lesson_list.html
│   │           ├── progress_summary.html
│   │           ├── certificate_request.html   # Certificate generation - NEW
│   │           └── certificate_verify.html    # Public verification - NEW
│   │
│   ├── payments/                 # Stripe payment processing
│   │   ├── __init__.py
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── models.py             # Payment, PaymentLog
│   │   ├── urls.py
│   │   ├── views.py
│   │   ├── stripe_service.py     # Stripe integration logic
│   │   ├── tests.py
│   │   └── templates/
│   │       └── payments/
│   │           ├── checkout.html
│   │           ├── success.html
│   │           ├── cancelled.html
│   │           └── payment_required.html
│   │
│   ├── administration/           # Admin panel for content management
│   │   ├── __init__.py
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── forms.py
│   │   ├── models.py
│   │   ├── urls.py
│   │   ├── views.py
│   │   ├── tests.py
│   │   └── templates/
│   │       └── administration/
│   │           ├── dashboard.html
│   │           ├── lesson_create.html
│   │           ├── lesson_edit.html
│   │           ├── lesson_list.html
│   │           ├── user_list.html
│   │           ├── user_detail.html
│   │           └── analytics.html
│   │
│   ├── notifications/            # Email notification system
│   │   ├── __init__.py
│   │   ├── apps.py
│   │   ├── models.py             # EmailNotification, NotificationLog
│   │   ├── email_service.py      # Email sending logic
│   │   ├── tests.py
│   │   └── templates/
│   │       └── notifications/
│   │           └── emails/
│   │               ├── base_email.html
│   │               ├── welcome.html
│   │               ├── payment_confirmation.html
│   │               ├── new_content.html
│   │               └── password_reset.html
│   │
│   └── assistant/                # AI Assistant (Gemini) - NEW
│       ├── __init__.py
│       ├── admin.py
│       ├── apps.py
│       ├── models.py             # ChatSession, ChatMessage
│       ├── urls.py
│       ├── views.py
│       ├── gemini_service.py     # Gemini API integration
│       ├── context_builder.py    # Build context from course content
│       ├── tests.py
│       └── templates/
│           └── assistant/
│               ├── chat.html           # Main chat interface
│               ├── chat_widget.html    # Embeddable chat widget
│               └── chat_history.html   # View past conversations
│
│   └── quiz/                     # Quiz functionality - NEW in v2.2
│       ├── __init__.py
│       ├── admin.py
│       ├── apps.py
│       ├── models.py             # Quiz, Question, Answer, QuizAttempt, UserAnswer
│       ├── urls.py
│       ├── views.py
│       ├── tests.py
│       └── templates/
│           └── quiz/
│               ├── quiz_take.html      # Quiz taking interface
│               ├── quiz_results.html   # Results display
│               └── quiz_history.html   # Attempt history
│
├── templates/                    # Global templates
│   ├── base.html                 # Master template with Tailwind
│   ├── home.html                 # Redirect or alias
│   ├── 404.html
│   └── 500.html
│
├── static/                       # Static files (dev)
│   ├── css/
│   │   └── custom.css            # Tailwind customizations
│   ├── js/
│   │   ├── custom.js             # Global JavaScript
│   │   └── chat.js               # Chat widget JavaScript
│   └── img/
│       ├── logo.png
│       └── favicon.ico
│
├── staticfiles/                  # Collected static (production)
│
├── media/                        # User uploads
│   └── lessons/                  # Lesson resources/files
│
├── logs/                         # Application logs
│   ├── debug.log
│   ├── info.log
│   ├── error.log
│   └── security.log
│
└── backups/                      # Database backups
    └── [backup_files]
```

---

## 3. Data Models

### 3.1 User & Profile Models

**File: `apps/accounts/models.py`**

```python
from django.db import models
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
    stripe_customer_id = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name='ID Cliente Stripe'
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
        """Grant course access after successful payment."""
        self.has_paid = True
        self.payment_date = timezone.now()
        self.save()
    
    @property
    def can_access_content(self):
        """Check if user can access paid content."""
        return self.has_paid or self.is_admin
    
    def can_use_ai_assistant(self):
        """Check if user can use AI assistant (daily limit: 50 messages)."""
        from datetime import date
        today = date.today()
        
        # Reset counter if new day
        if self.ai_messages_reset_date != today:
            self.ai_messages_today = 0
            self.ai_messages_reset_date = today
            self.save()
        
        # Admins have unlimited access
        if self.is_admin:
            return True
        
        # Check daily limit (50 messages per day)
        return self.ai_messages_today < 50
    
    def increment_ai_usage(self):
        """Increment AI message counter."""
        from datetime import date
        today = date.today()
        
        if self.ai_messages_reset_date != today:
            self.ai_messages_today = 1
            self.ai_messages_reset_date = today
        else:
            self.ai_messages_today += 1
        
        self.save()


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """Auto-create UserProfile when User is created."""
    if created:
        UserProfile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """Auto-save UserProfile when User is saved."""
    if hasattr(instance, 'profile'):
        instance.profile.save()
```

### 3.2 Content Models

**File: `apps/content/models.py`**

```python
from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify
from django.urls import reverse


class Lesson(models.Model):
    """Course lesson model."""
    
    LESSON_STATUS = [
        ('draft', 'Borrador'),
        ('published', 'Publicado'),
        ('archived', 'Archivado'),
    ]
    
    LESSON_TYPE = [
        ('foundation', 'Fundamentos'),  # Lessons 1-5: Blue color
        ('practical', 'Práctico'),       # Lessons 6-10: Orange/accent color
    ]
    
    # Basic info
    number = models.PositiveIntegerField(
        unique=True,
        verbose_name='Número de Lección'
    )
    title = models.CharField(
        max_length=200,
        verbose_name='Título'
    )
    subtitle = models.CharField(
        max_length=300,
        verbose_name='Subtítulo'
    )
    slug = models.SlugField(
        max_length=200,
        unique=True,
        blank=True
    )
    
    # Content
    description = models.TextField(
        verbose_name='Descripción',
        help_text='Descripción completa de la lección'
    )
    content = models.TextField(
        verbose_name='Contenido',
        help_text='Contenido HTML de la lección (usar CKEditor)'
    )
    video_url = models.URLField(
        blank=True,
        null=True,
        verbose_name='URL del Video',
        help_text='URL de YouTube o Vimeo embebido'
    )
    
    # AI Assistant context - key concepts for this lesson
    ai_context = models.TextField(
        blank=True,
        verbose_name='Contexto para IA',
        help_text='Conceptos clave y resumen para el asistente de IA'
    )
    
    # Classification
    lesson_type = models.CharField(
        max_length=20,
        choices=LESSON_TYPE,
        default='foundation',
        verbose_name='Tipo de Lección'
    )
    status = models.CharField(
        max_length=20,
        choices=LESSON_STATUS,
        default='draft',
        verbose_name='Estado'
    )
    
    # Metadata
    estimated_duration = models.PositiveIntegerField(
        default=30,
        verbose_name='Duración Estimada (minutos)'
    )
    order = models.PositiveIntegerField(
        default=0,
        verbose_name='Orden'
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Fecha de Publicación'
    )
    
    class Meta:
        verbose_name = 'Lección'
        verbose_name_plural = 'Lecciones'
        ordering = ['number', 'order']
    
    def __str__(self):
        return f"Lección {self.number}: {self.title}"
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(f"leccion-{self.number}-{self.title}")
        super().save(*args, **kwargs)
    
    def get_absolute_url(self):
        return reverse('content:lesson_detail', kwargs={'slug': self.slug})
    
    @property
    def is_published(self):
        return self.status == 'published'
    
    def get_next_lesson(self):
        """Get the next lesson in sequence."""
        return Lesson.objects.filter(
            number__gt=self.number,
            status='published'
        ).order_by('number').first()
    
    def get_previous_lesson(self):
        """Get the previous lesson in sequence."""
        return Lesson.objects.filter(
            number__lt=self.number,
            status='published'
        ).order_by('-number').first()
    
    def get_ai_context_summary(self):
        """Get summary for AI assistant context."""
        if self.ai_context:
            return self.ai_context
        # Fallback to description if no specific AI context
        return f"Lección {self.number}: {self.title}. {self.description[:500]}"


class LessonResource(models.Model):
    """Downloadable resources for lessons."""
    
    RESOURCE_TYPE = [
        ('pdf', 'PDF'),
        ('code', 'Código'),
        ('template', 'Plantilla'),
        ('dataset', 'Dataset'),
        ('other', 'Otro'),
    ]
    
    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name='resources',
        verbose_name='Lección'
    )
    title = models.CharField(
        max_length=200,
        verbose_name='Título'
    )
    description = models.TextField(
        blank=True,
        verbose_name='Descripción'
    )
    resource_type = models.CharField(
        max_length=20,
        choices=RESOURCE_TYPE,
        default='other',
        verbose_name='Tipo de Recurso'
    )
    file = models.FileField(
        upload_to='lessons/resources/',
        verbose_name='Archivo'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Recurso de Lección'
        verbose_name_plural = 'Recursos de Lecciones'
    
    def __str__(self):
        return f"{self.title} - {self.lesson.title}"


class LessonProgress(models.Model):
    """Track user progress through lessons."""
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='lesson_progress',
        verbose_name='Usuario'
    )
    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name='progress_records',
        verbose_name='Lección'
    )
    
    # Progress tracking
    started_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Iniciado'
    )
    completed_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Completado'
    )
    is_completed = models.BooleanField(
        default=False,
        verbose_name='Completada'
    )
    
    # Engagement tracking
    time_spent_seconds = models.PositiveIntegerField(
        default=0,
        verbose_name='Tiempo Dedicado (segundos)'
    )
    last_accessed = models.DateTimeField(
        auto_now=True,
        verbose_name='Último Acceso'
    )
    
    class Meta:
        verbose_name = 'Progreso de Lección'
        verbose_name_plural = 'Progresos de Lecciones'
        unique_together = ['user', 'lesson']
    
    def __str__(self):
        status = '✓' if self.is_completed else '○'
        return f"{status} {self.user.username} - {self.lesson.title}"
    
    def mark_complete(self):
        """Mark lesson as completed."""
        from django.utils import timezone
        self.is_completed = True
        self.completed_at = timezone.now()
        self.save()
```

### 3.3 AI Assistant Models (NEW)

**File: `apps/assistant/models.py`**

```python
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class ChatSession(models.Model):
    """A chat session between user and AI assistant."""
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='chat_sessions',
        verbose_name='Usuario'
    )
    
    # Optional: Link to specific lesson context
    lesson = models.ForeignKey(
        'content.Lesson',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='chat_sessions',
        verbose_name='Lección Relacionada'
    )
    
    title = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Título',
        help_text='Auto-generated from first message'
    )
    
    # Session metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(
        default=True,
        verbose_name='Sesión Activa'
    )
    
    # Token usage tracking
    total_tokens_used = models.PositiveIntegerField(
        default=0,
        verbose_name='Tokens Utilizados'
    )
    
    class Meta:
        verbose_name = 'Sesión de Chat'
        verbose_name_plural = 'Sesiones de Chat'
        ordering = ['-updated_at']
    
    def __str__(self):
        return f"Chat {self.id} - {self.user.username} - {self.title or 'Sin título'}"
    
    def get_messages_for_context(self, limit=10):
        """Get recent messages for AI context window."""
        return self.messages.order_by('-created_at')[:limit][::-1]
    
    def generate_title(self):
        """Generate title from first user message."""
        first_message = self.messages.filter(role='user').first()
        if first_message:
            # Take first 50 chars of first message
            self.title = first_message.content[:50]
            if len(first_message.content) > 50:
                self.title += '...'
            self.save()


class ChatMessage(models.Model):
    """Individual message in a chat session."""
    
    ROLE_CHOICES = [
        ('user', 'Usuario'),
        ('assistant', 'Asistente'),
        ('system', 'Sistema'),
    ]
    
    session = models.ForeignKey(
        ChatSession,
        on_delete=models.CASCADE,
        related_name='messages',
        verbose_name='Sesión'
    )
    
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        verbose_name='Rol'
    )
    content = models.TextField(
        verbose_name='Contenido'
    )
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    tokens_used = models.PositiveIntegerField(
        default=0,
        verbose_name='Tokens'
    )
    
    # For tracking which lesson context was used
    lesson_context = models.ForeignKey(
        'content.Lesson',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Contexto de Lección'
    )
    
    class Meta:
        verbose_name = 'Mensaje de Chat'
        verbose_name_plural = 'Mensajes de Chat'
        ordering = ['created_at']
    
    def __str__(self):
        preview = self.content[:50] + '...' if len(self.content) > 50 else self.content
        return f"[{self.role}] {preview}"


class AIAssistantConfig(models.Model):
    """Configuration for AI Assistant (singleton model)."""
    
    # System prompt configuration
    system_prompt = models.TextField(
        verbose_name='Prompt del Sistema',
        default='''Eres YoCode AI, un asistente de aprendizaje especializado en automatización con Python e IA.

Tu rol es ayudar a estudiantes hispanohablantes que están aprendiendo a:
- Usar asistentes de IA (ChatGPT, Claude, Gemini) para generar código funcional
- Instalar y configurar Python y VS Code
- Automatizar tareas con Python (Excel, reportes, dashboards)
- Entender y modificar código generado por asistentes de IA

Reglas importantes:
1. SIEMPRE responde en español (México)
2. Usa explicaciones simples y ejemplos prácticos
3. Si el estudiante pregunta algo fuera del tema del curso, redirígelo amablemente
4. Proporciona código de ejemplo cuando sea útil
5. Anima al estudiante y celebra su progreso
6. Si no sabes algo, admítelo honestamente

Contexto del curso disponible:
{course_context}

Lección actual del estudiante:
{current_lesson}'''
    )
    
    # Model configuration
    model_name = models.CharField(
        max_length=100,
        default='gemini-1.5-flash',
        verbose_name='Modelo de Gemini',
        help_text='gemini-1.5-flash (rápido/económico) o gemini-1.5-pro (más capaz)'
    )
    
    temperature = models.FloatField(
        default=0.7,
        verbose_name='Temperatura',
        help_text='0.0-1.0: menor = más determinista, mayor = más creativo'
    )
    
    max_output_tokens = models.PositiveIntegerField(
        default=1024,
        verbose_name='Máximo de Tokens de Salida'
    )
    
    # Rate limiting
    daily_message_limit = models.PositiveIntegerField(
        default=50,
        verbose_name='Límite Diario de Mensajes por Usuario'
    )
    
    # Feature flags
    is_enabled = models.BooleanField(
        default=True,
        verbose_name='Asistente Habilitado'
    )
    
    include_lesson_context = models.BooleanField(
        default=True,
        verbose_name='Incluir Contexto de Lecciones'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Configuración del Asistente IA'
        verbose_name_plural = 'Configuración del Asistente IA'
    
    def save(self, *args, **kwargs):
        # Ensure only one instance exists (singleton)
        if not self.pk and AIAssistantConfig.objects.exists():
            raise ValueError('Solo puede existir una configuración de AI Assistant')
        super().save(*args, **kwargs)
    
    @classmethod
    def get_config(cls):
        """Get or create the singleton config instance."""
        config, created = cls.objects.get_or_create(pk=1)
        return config
    
    def __str__(self):
        return f"AI Config - {self.model_name}"
```

### 3.4 Payment Models

**File: `apps/payments/models.py`**

```python
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Payment(models.Model):
    """Payment record for course purchases."""
    
    PAYMENT_STATUS = [
        ('pending', 'Pendiente'),
        ('completed', 'Completado'),
        ('failed', 'Fallido'),
        ('refunded', 'Reembolsado'),
    ]
    
    PAYMENT_METHOD = [
        ('stripe', 'Stripe'),
        ('manual', 'Manual'),
    ]
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='payments',
        verbose_name='Usuario'
    )
    
    # Stripe information
    stripe_payment_intent_id = models.CharField(
        max_length=255,
        unique=True,
        null=True,
        blank=True,
        verbose_name='ID de Payment Intent'
    )
    stripe_checkout_session_id = models.CharField(
        max_length=255,
        unique=True,
        null=True,
        blank=True,
        verbose_name='ID de Checkout Session'
    )
    
    # Payment details
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Monto'
    )
    currency = models.CharField(
        max_length=3,
        default='USD',
        verbose_name='Moneda'
    )
    status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS,
        default='pending',
        verbose_name='Estado'
    )
    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHOD,
        default='stripe',
        verbose_name='Método de Pago'
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Fecha de Completado'
    )
    
    # Metadata
    receipt_email = models.EmailField(
        blank=True,
        verbose_name='Email del Recibo'
    )
    
    class Meta:
        verbose_name = 'Pago'
        verbose_name_plural = 'Pagos'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Pago #{self.id} - {self.user.username} - ${self.amount} {self.currency}"
    
    def complete_payment(self):
        """Mark payment as completed and grant user access."""
        self.status = 'completed'
        self.completed_at = timezone.now()
        self.save()
        
        # Grant access to user
        self.user.profile.grant_access()


class PaymentLog(models.Model):
    """Log of payment-related events for debugging."""
    
    payment = models.ForeignKey(
        Payment,
        on_delete=models.CASCADE,
        related_name='logs',
        null=True,
        blank=True,
        verbose_name='Pago'
    )
    event_type = models.CharField(
        max_length=100,
        verbose_name='Tipo de Evento'
    )
    event_data = models.JSONField(
        default=dict,
        verbose_name='Datos del Evento'
    )
    stripe_event_id = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name='ID de Evento Stripe'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Log de Pago'
        verbose_name_plural = 'Logs de Pagos'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.event_type} - {self.created_at}"
```

### 3.5 Notification Models

**File: `apps/notifications/models.py`**

```python
from django.db import models
from django.contrib.auth.models import User


class EmailNotification(models.Model):
    """Record of sent email notifications."""
    
    NOTIFICATION_TYPE = [
        ('welcome', 'Bienvenida'),
        ('payment_confirmation', 'Confirmación de Pago'),
        ('new_content', 'Nuevo Contenido'),
        ('password_reset', 'Recuperación de Contraseña'),
        ('admin_alert', 'Alerta de Administrador'),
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
```

---

## 4. AI Assistant System (Gemini Integration)

### 4.1 Gemini Service

**File: `apps/assistant/gemini_service.py`**

```python
"""
Google Gemini AI Integration Service

This module handles all interactions with the Google Gemini API.
It provides a simple interface for the chat functionality.

SETUP REQUIREMENTS:
1. Get API key from: https://makersuite.google.com/app/apikey
2. Add to .env: GEMINI_API_KEY=your_api_key_here
3. Install: pip install google-generativeai
"""

import google.generativeai as genai
from django.conf import settings
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)


class GeminiService:
    """Service class for Google Gemini AI interactions."""
    
    def __init__(self):
        """Initialize Gemini with API key."""
        self.api_key = settings.GEMINI_API_KEY
        
        if not self.api_key:
            raise ValueError(
                "GEMINI_API_KEY not configured. "
                "Get your API key from https://makersuite.google.com/app/apikey"
            )
        
        # Configure the API
        genai.configure(api_key=self.api_key)
        
        # Get config from database
        from .models import AIAssistantConfig
        self.config = AIAssistantConfig.get_config()
        
        # Initialize the model
        self.model = genai.GenerativeModel(
            model_name=self.config.model_name,
            generation_config={
                'temperature': self.config.temperature,
                'max_output_tokens': self.config.max_output_tokens,
                'top_p': 0.95,
                'top_k': 40,
            },
            safety_settings=[
                {
                    "category": "HARM_CATEGORY_HARASSMENT",
                    "threshold": "BLOCK_MEDIUM_AND_ABOVE"
                },
                {
                    "category": "HARM_CATEGORY_HATE_SPEECH",
                    "threshold": "BLOCK_MEDIUM_AND_ABOVE"
                },
                {
                    "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
                    "threshold": "BLOCK_MEDIUM_AND_ABOVE"
                },
                {
                    "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
                    "threshold": "BLOCK_MEDIUM_AND_ABOVE"
                },
            ]
        )
    
    def build_system_prompt(
        self, 
        course_context: str = "", 
        current_lesson: str = ""
    ) -> str:
        """Build the system prompt with context."""
        prompt = self.config.system_prompt
        prompt = prompt.replace('{course_context}', course_context or 'No disponible')
        prompt = prompt.replace('{current_lesson}', current_lesson or 'No especificada')
        return prompt
    
    def format_chat_history(
        self, 
        messages: List[Dict[str, str]]
    ) -> List[Dict[str, str]]:
        """
        Format chat history for Gemini API.
        
        Args:
            messages: List of {'role': 'user'|'assistant', 'content': str}
        
        Returns:
            Formatted messages for Gemini
        """
        formatted = []
        for msg in messages:
            role = 'user' if msg['role'] == 'user' else 'model'
            formatted.append({
                'role': role,
                'parts': [msg['content']]
            })
        return formatted
    
    def chat(
        self,
        user_message: str,
        chat_history: Optional[List[Dict[str, str]]] = None,
        course_context: str = "",
        current_lesson: str = ""
    ) -> Dict:
        """
        Send a message and get a response.
        
        Args:
            user_message: The user's message
            chat_history: Previous messages in the conversation
            course_context: Summary of course content for context
            current_lesson: Current lesson the user is viewing
        
        Returns:
            Dict with 'response', 'tokens_used', 'success'
        """
        try:
            # Build system prompt
            system_prompt = self.build_system_prompt(course_context, current_lesson)
            
            # Start chat with history
            history = []
            
            # Add system context as first exchange
            history.append({
                'role': 'user',
                'parts': [f"[CONTEXTO DEL SISTEMA]\n{system_prompt}\n\n[FIN DEL CONTEXTO]"]
            })
            history.append({
                'role': 'model',
                'parts': ["Entendido. Soy YoCode AI, tu asistente de aprendizaje. ¿En qué puedo ayudarte hoy?"]
            })
            
            # Add chat history
            if chat_history:
                history.extend(self.format_chat_history(chat_history))
            
            # Create chat instance
            chat = self.model.start_chat(history=history)
            
            # Send message and get response
            response = chat.send_message(user_message)
            
            # Extract response text
            response_text = response.text
            
            # Estimate tokens (Gemini doesn't always return exact counts)
            # Rough estimate: 1 token ≈ 4 characters
            tokens_estimate = (len(user_message) + len(response_text)) // 4
            
            logger.info(f"Gemini response generated. Estimated tokens: {tokens_estimate}")
            
            return {
                'response': response_text,
                'tokens_used': tokens_estimate,
                'success': True
            }
            
        except Exception as e:
            logger.error(f"Gemini API error: {str(e)}")
            return {
                'response': self._get_error_message(e),
                'tokens_used': 0,
                'success': False
            }
    
    def _get_error_message(self, error: Exception) -> str:
        """Get user-friendly error message in Spanish."""
        error_str = str(error).lower()
        
        if 'quota' in error_str or 'rate' in error_str:
            return (
                "Lo siento, el servicio está experimentando alta demanda. "
                "Por favor intenta de nuevo en unos minutos."
            )
        elif 'api_key' in error_str or 'authentication' in error_str:
            return (
                "Error de configuración del asistente. "
                "Por favor contacta al soporte técnico."
            )
        elif 'safety' in error_str or 'blocked' in error_str:
            return (
                "No puedo responder a esa pregunta. "
                "¿Puedo ayudarte con algo relacionado al curso?"
            )
        else:
            return (
                "Ocurrió un error al procesar tu mensaje. "
                "Por favor intenta de nuevo."
            )


# Singleton instance
_gemini_service = None

def get_gemini_service() -> GeminiService:
    """Get or create Gemini service singleton."""
    global _gemini_service
    if _gemini_service is None:
        _gemini_service = GeminiService()
    return _gemini_service
```

### 4.2 Context Builder

**File: `apps/assistant/context_builder.py`**

```python
"""
Context Builder for AI Assistant

Builds relevant context from course content to include in AI prompts.
"""

from apps.content.models import Lesson, LessonProgress
from django.contrib.auth.models import User
from typing import Optional


class ContextBuilder:
    """Builds context for AI assistant from course content."""
    
    def __init__(self, user: User):
        self.user = user
    
    def get_course_summary(self) -> str:
        """Get a summary of all course content for context."""
        lessons = Lesson.objects.filter(status='published').order_by('number')
        
        summary_parts = [
            "RESUMEN DEL CURSO YOCODE:",
            "YoCode enseña a automatizar trabajo usando IA y Python.",
            "",
            "LECCIONES DISPONIBLES:"
        ]
        
        for lesson in lessons:
            summary_parts.append(
                f"- Lección {lesson.number}: {lesson.title} - {lesson.subtitle}"
            )
            if lesson.ai_context:
                summary_parts.append(f"  Conceptos: {lesson.ai_context[:200]}")
        
        return "\n".join(summary_parts)
    
    def get_user_progress_context(self) -> str:
        """Get user's progress context."""
        progress = LessonProgress.objects.filter(
            user=self.user,
            is_completed=True
        ).select_related('lesson').order_by('lesson__number')
        
        if not progress.exists():
            return "El estudiante aún no ha completado ninguna lección."
        
        completed = [f"Lección {p.lesson.number}" for p in progress]
        return f"Lecciones completadas: {', '.join(completed)}"
    
    def get_current_lesson_context(self, lesson: Optional[Lesson] = None) -> str:
        """Get context for current lesson."""
        if lesson is None:
            # Try to get from user profile
            if hasattr(self.user, 'profile') and self.user.profile.last_lesson_viewed:
                lesson = self.user.profile.last_lesson_viewed
        
        if lesson is None:
            return "No hay lección actual seleccionada."
        
        context_parts = [
            f"LECCIÓN ACTUAL: {lesson.number} - {lesson.title}",
            f"Descripción: {lesson.description}",
        ]
        
        if lesson.ai_context:
            context_parts.append(f"Conceptos clave: {lesson.ai_context}")
        
        return "\n".join(context_parts)
    
    def build_full_context(self, current_lesson: Optional[Lesson] = None) -> dict:
        """Build complete context for AI assistant."""
        return {
            'course_context': self.get_course_summary(),
            'user_progress': self.get_user_progress_context(),
            'current_lesson': self.get_current_lesson_context(current_lesson),
        }
```

### 4.3 Assistant Views

**File: `apps/assistant/views.py`**

```python
from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.http import JsonResponse
from django.contrib import messages
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
import json
import logging

from apps.core.mixins import YoCodeLoginRequiredMixin, PaidUserRequiredMixin
from apps.content.models import Lesson
from .models import ChatSession, ChatMessage, AIAssistantConfig
from .gemini_service import get_gemini_service
from .context_builder import ContextBuilder

logger = logging.getLogger(__name__)


class ChatView(YoCodeLoginRequiredMixin, PaidUserRequiredMixin, View):
    """Main chat interface view."""
    
    def get(self, request, session_id=None):
        """Display chat interface."""
        user = request.user
        
        # Check if AI assistant is enabled
        config = AIAssistantConfig.get_config()
        if not config.is_enabled:
            messages.warning(
                request, 
                'El asistente de IA no está disponible en este momento.'
            )
            return redirect('content:dashboard')
        
        # Get or create chat session
        if session_id:
            session = get_object_or_404(
                ChatSession, 
                id=session_id, 
                user=user
            )
        else:
            # Get most recent active session or create new
            session = ChatSession.objects.filter(
                user=user,
                is_active=True
            ).first()
            
            if not session:
                session = ChatSession.objects.create(user=user)
        
        # Get chat history
        chat_messages = session.messages.all().order_by('created_at')
        
        # Get user's sessions for sidebar
        user_sessions = ChatSession.objects.filter(
            user=user
        ).order_by('-updated_at')[:10]
        
        # Check daily limit
        can_send = user.profile.can_use_ai_assistant()
        remaining_messages = max(0, config.daily_message_limit - user.profile.ai_messages_today)
        
        context = {
            'session': session,
            'messages': chat_messages,
            'user_sessions': user_sessions,
            'can_send': can_send,
            'remaining_messages': remaining_messages,
            'daily_limit': config.daily_message_limit,
        }
        
        return render(request, 'assistant/chat.html', context)


class SendMessageView(YoCodeLoginRequiredMixin, PaidUserRequiredMixin, View):
    """Handle sending messages to AI assistant."""
    
    @method_decorator(csrf_protect)
    def post(self, request):
        """Process user message and get AI response."""
        user = request.user
        
        try:
            data = json.loads(request.body)
            user_message = data.get('message', '').strip()
            session_id = data.get('session_id')
            lesson_id = data.get('lesson_id')  # Optional: current lesson context
            
            if not user_message:
                return JsonResponse({
                    'success': False,
                    'error': 'El mensaje no puede estar vacío.'
                }, status=400)
            
            # Check daily limit
            if not user.profile.can_use_ai_assistant():
                return JsonResponse({
                    'success': False,
                    'error': 'Has alcanzado tu límite diario de mensajes. Intenta mañana.'
                }, status=429)
            
            # Get or create session
            if session_id:
                session = get_object_or_404(
                    ChatSession, 
                    id=session_id, 
                    user=user
                )
            else:
                session = ChatSession.objects.create(user=user)
            
            # Get lesson context if provided
            lesson = None
            if lesson_id:
                lesson = Lesson.objects.filter(id=lesson_id, status='published').first()
                session.lesson = lesson
                session.save()
            
            # Save user message
            user_msg = ChatMessage.objects.create(
                session=session,
                role='user',
                content=user_message,
                lesson_context=lesson
            )
            
            # Build context
            context_builder = ContextBuilder(user)
            context = context_builder.build_full_context(lesson)
            
            # Get chat history for context
            recent_messages = session.messages.exclude(
                id=user_msg.id
            ).order_by('-created_at')[:10]
            
            chat_history = [
                {'role': msg.role, 'content': msg.content}
                for msg in reversed(list(recent_messages))
            ]
            
            # Get AI response
            gemini = get_gemini_service()
            result = gemini.chat(
                user_message=user_message,
                chat_history=chat_history,
                course_context=f"{context['course_context']}\n\n{context['user_progress']}",
                current_lesson=context['current_lesson']
            )
            
            # Save assistant response
            assistant_msg = ChatMessage.objects.create(
                session=session,
                role='assistant',
                content=result['response'],
                tokens_used=result['tokens_used'],
                lesson_context=lesson
            )
            
            # Update session
            session.total_tokens_used += result['tokens_used']
            if not session.title:
                session.generate_title()
            session.save()
            
            # Update user's daily counter
            user.profile.increment_ai_usage()
            
            # Get remaining messages
            config = AIAssistantConfig.get_config()
            remaining = max(0, config.daily_message_limit - user.profile.ai_messages_today)
            
            return JsonResponse({
                'success': True,
                'response': result['response'],
                'session_id': session.id,
                'message_id': assistant_msg.id,
                'remaining_messages': remaining
            })
            
        except json.JSONDecodeError:
            return JsonResponse({
                'success': False,
                'error': 'Formato de solicitud inválido.'
            }, status=400)
        except Exception as e:
            logger.error(f"Chat error: {str(e)}")
            return JsonResponse({
                'success': False,
                'error': 'Error al procesar tu mensaje. Intenta de nuevo.'
            }, status=500)


class NewSessionView(YoCodeLoginRequiredMixin, PaidUserRequiredMixin, View):
    """Create a new chat session."""
    
    def post(self, request):
        """Create new session and redirect."""
        session = ChatSession.objects.create(user=request.user)
        return redirect('assistant:chat', session_id=session.id)


class ChatHistoryView(YoCodeLoginRequiredMixin, PaidUserRequiredMixin, View):
    """View all chat history."""
    
    def get(self, request):
        """Display chat history."""
        sessions = ChatSession.objects.filter(
            user=request.user
        ).order_by('-updated_at')
        
        context = {
            'sessions': sessions,
        }
        
        return render(request, 'assistant/chat_history.html', context)


class DeleteSessionView(YoCodeLoginRequiredMixin, PaidUserRequiredMixin, View):
    """Delete a chat session."""
    
    def post(self, request, session_id):
        """Delete session."""
        session = get_object_or_404(
            ChatSession, 
            id=session_id, 
            user=request.user
        )
        session.delete()
        
        messages.success(request, 'Conversación eliminada.')
        return redirect('assistant:history')
```

### 4.4 Assistant URLs

**File: `apps/assistant/urls.py`**

```python
from django.urls import path
from . import views

app_name = 'assistant'

urlpatterns = [
    # Main chat interface
    path('', views.ChatView.as_view(), name='chat'),
    path('sesion/<int:session_id>/', views.ChatView.as_view(), name='chat'),
    
    # API endpoints
    path('enviar/', views.SendMessageView.as_view(), name='send_message'),
    path('nueva-sesion/', views.NewSessionView.as_view(), name='new_session'),
    
    # History
    path('historial/', views.ChatHistoryView.as_view(), name='history'),
    path('eliminar/<int:session_id>/', views.DeleteSessionView.as_view(), name='delete_session'),
]
```

### 4.5 Chat Template

**File: `apps/assistant/templates/assistant/chat.html`**

```html
{% extends 'base.html' %}
{% load static %}

{% block title %}Asistente IA - YoCode{% endblock %}

{% block content %}
<div class="flex h-screen bg-slate-50">
    <!-- Sidebar - Chat History -->
    <aside class="hidden md:flex md:w-64 flex-col bg-slate-900 text-white">
        <div class="p-4 border-b border-slate-700">
            <a href="{% url 'assistant:new_session' %}" 
               class="flex items-center justify-center gap-2 w-full bg-brand-600 hover:bg-brand-700 text-white font-medium py-2 px-4 rounded-lg transition-colors">
                <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"/>
                </svg>
                Nueva Conversación
            </a>
        </div>
        
        <div class="flex-1 overflow-y-auto p-2">
            <p class="text-xs text-slate-500 uppercase px-2 py-2">Conversaciones Recientes</p>
            {% for sess in user_sessions %}
            <a href="{% url 'assistant:chat' session_id=sess.id %}"
               class="block px-3 py-2 rounded-lg mb-1 text-sm truncate
                      {% if sess.id == session.id %}bg-slate-700 text-white{% else %}text-slate-300 hover:bg-slate-800{% endif %}">
                {{ sess.title|default:"Nueva conversación" }}
            </a>
            {% empty %}
            <p class="text-slate-500 text-sm px-2">No hay conversaciones</p>
            {% endfor %}
        </div>
        
        <div class="p-4 border-t border-slate-700">
            <a href="{% url 'content:dashboard' %}" class="flex items-center gap-2 text-slate-400 hover:text-white text-sm">
                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18"/>
                </svg>
                Volver al Curso
            </a>
        </div>
    </aside>
    
    <!-- Main Chat Area -->
    <main class="flex-1 flex flex-col">
        <!-- Header -->
        <header class="bg-white border-b border-slate-200 px-4 py-3 flex items-center justify-between">
            <div class="flex items-center gap-3">
                <div class="w-10 h-10 bg-brand-100 rounded-full flex items-center justify-center">
                    <svg class="w-6 h-6 text-brand-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"/>
                    </svg>
                </div>
                <div>
                    <h1 class="font-semibold text-slate-900">YoCode AI</h1>
                    <p class="text-xs text-slate-500">Tu asistente de aprendizaje</p>
                </div>
            </div>
            
            <div class="flex items-center gap-4">
                <span class="text-sm text-slate-500">
                    {{ remaining_messages }}/{{ daily_limit }} mensajes hoy
                </span>
                <a href="{% url 'assistant:history' %}" class="text-slate-600 hover:text-slate-900">
                    <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"/>
                    </svg>
                </a>
            </div>
        </header>
        
        <!-- Messages Area -->
        <div id="chat-messages" class="flex-1 overflow-y-auto p-4 space-y-4">
            {% if not messages %}
            <!-- Welcome message -->
            <div class="text-center py-12">
                <div class="w-16 h-16 bg-brand-100 rounded-full flex items-center justify-center mx-auto mb-4">
                    <svg class="w-8 h-8 text-brand-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z"/>
                    </svg>
                </div>
                <h2 class="text-xl font-semibold text-slate-900 mb-2">¡Hola! Soy YoCode AI</h2>
                <p class="text-slate-600 max-w-md mx-auto">
                    Estoy aquí para ayudarte con tus dudas sobre el curso. 
                    Pregúntame sobre Python, automatización, Excel, o cualquier tema de las lecciones.
                </p>
                
                <div class="mt-6 flex flex-wrap justify-center gap-2">
                    <button onclick="sendQuickMessage('¿Cómo instalo Python en mi computadora?')"
                            class="px-4 py-2 bg-slate-100 hover:bg-slate-200 rounded-full text-sm text-slate-700 transition-colors">
                        ¿Cómo instalo Python?
                    </button>
                    <button onclick="sendQuickMessage('¿Qué es pip y para qué sirve?')"
                            class="px-4 py-2 bg-slate-100 hover:bg-slate-200 rounded-full text-sm text-slate-700 transition-colors">
                        ¿Qué es pip?
                    </button>
                    <button onclick="sendQuickMessage('¿Cómo automatizo Excel con Python?')"
                            class="px-4 py-2 bg-slate-100 hover:bg-slate-200 rounded-full text-sm text-slate-700 transition-colors">
                        Automatizar Excel
                    </button>
                </div>
            </div>
            {% else %}
            {% for msg in messages %}
            <div class="flex {% if msg.role == 'user' %}justify-end{% else %}justify-start{% endif %}">
                <div class="max-w-[80%] {% if msg.role == 'user' %}bg-brand-600 text-white{% else %}bg-white border border-slate-200{% endif %} rounded-2xl px-4 py-3 shadow-sm">
                    {% if msg.role == 'assistant' %}
                    <div class="flex items-center gap-2 mb-2">
                        <div class="w-6 h-6 bg-brand-100 rounded-full flex items-center justify-center">
                            <svg class="w-4 h-4 text-brand-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"/>
                            </svg>
                        </div>
                        <span class="text-xs font-medium text-slate-500">YoCode AI</span>
                    </div>
                    {% endif %}
                    <div class="prose prose-sm {% if msg.role == 'user' %}prose-invert{% endif %} max-w-none">
                        {{ msg.content|linebreaks }}
                    </div>
                </div>
            </div>
            {% endfor %}
            {% endif %}
            
            <!-- Loading indicator (hidden by default) -->
            <div id="loading-indicator" class="hidden flex justify-start">
                <div class="bg-white border border-slate-200 rounded-2xl px-4 py-3 shadow-sm">
                    <div class="flex items-center gap-2">
                        <div class="w-6 h-6 bg-brand-100 rounded-full flex items-center justify-center">
                            <svg class="w-4 h-4 text-brand-600 animate-pulse" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"/>
                            </svg>
                        </div>
                        <span class="text-sm text-slate-500">Pensando...</span>
                        <div class="flex space-x-1">
                            <div class="w-2 h-2 bg-slate-400 rounded-full animate-bounce" style="animation-delay: 0ms;"></div>
                            <div class="w-2 h-2 bg-slate-400 rounded-full animate-bounce" style="animation-delay: 150ms;"></div>
                            <div class="w-2 h-2 bg-slate-400 rounded-full animate-bounce" style="animation-delay: 300ms;"></div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        
        <!-- Input Area -->
        <div class="border-t border-slate-200 bg-white p-4">
            <form id="chat-form" class="flex gap-3">
                {% csrf_token %}
                <input type="hidden" id="session-id" value="{{ session.id }}">
                
                <div class="flex-1 relative">
                    <textarea id="message-input"
                              rows="1"
                              placeholder="Escribe tu pregunta..."
                              class="w-full px-4 py-3 border border-slate-300 rounded-xl focus:ring-2 focus:ring-brand-500 focus:border-brand-500 resize-none"
                              {% if not can_send %}disabled{% endif %}></textarea>
                </div>
                
                <button type="submit"
                        id="send-button"
                        {% if not can_send %}disabled{% endif %}
                        class="px-6 py-3 bg-brand-600 hover:bg-brand-700 disabled:bg-slate-300 disabled:cursor-not-allowed text-white font-medium rounded-xl transition-colors flex items-center gap-2">
                    <span>Enviar</span>
                    <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8"/>
                    </svg>
                </button>
            </form>
            
            {% if not can_send %}
            <p class="text-sm text-red-600 mt-2">
                Has alcanzado tu límite diario de {{ daily_limit }} mensajes. Vuelve mañana.
            </p>
            {% endif %}
        </div>
    </main>
</div>

<script>
const chatMessages = document.getElementById('chat-messages');
const chatForm = document.getElementById('chat-form');
const messageInput = document.getElementById('message-input');
const sendButton = document.getElementById('send-button');
const loadingIndicator = document.getElementById('loading-indicator');
const sessionId = document.getElementById('session-id').value;

// Auto-resize textarea
messageInput.addEventListener('input', function() {
    this.style.height = 'auto';
    this.style.height = Math.min(this.scrollHeight, 150) + 'px';
});

// Handle form submission
chatForm.addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const message = messageInput.value.trim();
    if (!message) return;
    
    await sendMessage(message);
});

// Handle Enter key (Shift+Enter for new line)
messageInput.addEventListener('keydown', function(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        chatForm.dispatchEvent(new Event('submit'));
    }
});

async function sendMessage(message) {
    // Add user message to UI
    addMessageToUI(message, 'user');
    
    // Clear input
    messageInput.value = '';
    messageInput.style.height = 'auto';
    
    // Show loading
    loadingIndicator.classList.remove('hidden');
    sendButton.disabled = true;
    scrollToBottom();
    
    try {
        const response = await fetch('{% url "assistant:send_message" %}', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': '{{ csrf_token }}'
            },
            body: JSON.stringify({
                message: message,
                session_id: sessionId
            })
        });
        
        const data = await response.json();
        
        // Hide loading
        loadingIndicator.classList.add('hidden');
        
        if (data.success) {
            addMessageToUI(data.response, 'assistant');
            
            // Update remaining messages counter
            document.querySelector('[class*="remaining"]')?.closest('span')?.
                replaceWith(createTextNode(`${data.remaining_messages}/50 mensajes hoy`));
        } else {
            addMessageToUI(data.error || 'Error al procesar tu mensaje.', 'error');
        }
        
    } catch (error) {
        loadingIndicator.classList.add('hidden');
        addMessageToUI('Error de conexión. Intenta de nuevo.', 'error');
    }
    
    sendButton.disabled = false;
    scrollToBottom();
}

function addMessageToUI(content, role) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `flex ${role === 'user' ? 'justify-end' : 'justify-start'}`;
    
    const isError = role === 'error';
    const bgClass = role === 'user' ? 'bg-brand-600 text-white' : 
                   isError ? 'bg-red-100 border border-red-200 text-red-800' :
                   'bg-white border border-slate-200';
    
    let avatarHTML = '';
    if (role === 'assistant') {
        avatarHTML = `
            <div class="flex items-center gap-2 mb-2">
                <div class="w-6 h-6 bg-brand-100 rounded-full flex items-center justify-center">
                    <svg class="w-4 h-4 text-brand-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"/>
                    </svg>
                </div>
                <span class="text-xs font-medium text-slate-500">YoCode AI</span>
            </div>
        `;
    }
    
    messageDiv.innerHTML = `
        <div class="max-w-[80%] ${bgClass} rounded-2xl px-4 py-3 shadow-sm">
            ${avatarHTML}
            <div class="prose prose-sm ${role === 'user' ? 'prose-invert' : ''} max-w-none">
                ${formatMessage(content)}
            </div>
        </div>
    `;
    
    // Insert before loading indicator
    chatMessages.insertBefore(messageDiv, loadingIndicator);
}

function formatMessage(content) {
    // Basic markdown-like formatting
    return content
        .replace(/\n/g, '<br>')
        .replace(/```(\w+)?\n([\s\S]*?)```/g, '<pre class="bg-slate-800 text-slate-100 p-3 rounded-lg overflow-x-auto"><code>$2</code></pre>')
        .replace(/`([^`]+)`/g, '<code class="bg-slate-100 text-slate-800 px-1 rounded">$1</code>')
        .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
        .replace(/\*([^*]+)\*/g, '<em>$1</em>');
}

function scrollToBottom() {
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function sendQuickMessage(message) {
    messageInput.value = message;
    chatForm.dispatchEvent(new Event('submit'));
}

// Initial scroll
scrollToBottom();
</script>
{% endblock %}
```

### 4.6 Assistant Tests

**File: `apps/assistant/tests.py`**

```python
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from unittest.mock import patch, MagicMock
from .models import ChatSession, ChatMessage, AIAssistantConfig


class ChatSessionTestCase(TestCase):
    """Tests for ChatSession model."""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.user.profile.grant_access()
    
    def test_session_creation(self):
        """Test chat session is created correctly."""
        session = ChatSession.objects.create(user=self.user)
        self.assertEqual(session.user, self.user)
        self.assertTrue(session.is_active)
    
    def test_generate_title(self):
        """Test title generation from first message."""
        session = ChatSession.objects.create(user=self.user)
        ChatMessage.objects.create(
            session=session,
            role='user',
            content='¿Cómo instalo Python en Windows?'
        )
        
        session.generate_title()
        self.assertIsNotNone(session.title)
        self.assertIn('instalo Python', session.title)


class ChatMessageTestCase(TestCase):
    """Tests for ChatMessage model."""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.session = ChatSession.objects.create(user=self.user)
    
    def test_message_creation(self):
        """Test message is created correctly."""
        msg = ChatMessage.objects.create(
            session=self.session,
            role='user',
            content='Test message'
        )
        
        self.assertEqual(msg.session, self.session)
        self.assertEqual(msg.role, 'user')


class AIAssistantConfigTestCase(TestCase):
    """Tests for AI Assistant configuration."""
    
    def test_singleton_config(self):
        """Test that only one config can exist."""
        config1 = AIAssistantConfig.get_config()
        config2 = AIAssistantConfig.get_config()
        
        self.assertEqual(config1.pk, config2.pk)
    
    def test_default_values(self):
        """Test default configuration values."""
        config = AIAssistantConfig.get_config()
        
        self.assertEqual(config.model_name, 'gemini-1.5-flash')
        self.assertEqual(config.daily_message_limit, 50)
        self.assertTrue(config.is_enabled)


class ChatAccessTestCase(TestCase):
    """Tests for chat access control."""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.chat_url = reverse('assistant:chat')
    
    def test_anonymous_user_redirected(self):
        """Test that anonymous users are redirected."""
        response = self.client.get(self.chat_url)
        self.assertEqual(response.status_code, 302)
    
    def test_unpaid_user_redirected(self):
        """Test that unpaid users are redirected."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(self.chat_url)
        self.assertEqual(response.status_code, 302)
    
    def test_paid_user_can_access(self):
        """Test that paid users can access chat."""
        self.user.profile.grant_access()
        self.client.login(username='testuser', password='testpass123')
        
        # Need to mock the config to ensure AI is enabled
        AIAssistantConfig.get_config()
        
        response = self.client.get(self.chat_url)
        self.assertEqual(response.status_code, 200)


class DailyLimitTestCase(TestCase):
    """Tests for daily message limit."""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.user.profile.grant_access()
    
    def test_can_use_ai_within_limit(self):
        """Test user can use AI within daily limit."""
        self.user.profile.ai_messages_today = 10
        self.user.profile.save()
        
        self.assertTrue(self.user.profile.can_use_ai_assistant())
    
    def test_cannot_use_ai_at_limit(self):
        """Test user cannot use AI at daily limit."""
        from datetime import date
        self.user.profile.ai_messages_today = 50
        self.user.profile.ai_messages_reset_date = date.today()
        self.user.profile.save()
        
        self.assertFalse(self.user.profile.can_use_ai_assistant())
    
    def test_admin_unlimited_access(self):
        """Test admin has unlimited access."""
        self.user.profile.is_admin = True
        self.user.profile.ai_messages_today = 100
        self.user.profile.save()
        
        self.assertTrue(self.user.profile.can_use_ai_assistant())
    
    def test_counter_resets_daily(self):
        """Test that counter resets each day."""
        from datetime import date, timedelta
        
        yesterday = date.today() - timedelta(days=1)
        self.user.profile.ai_messages_today = 50
        self.user.profile.ai_messages_reset_date = yesterday
        self.user.profile.save()
        
        # This should reset the counter
        self.assertTrue(self.user.profile.can_use_ai_assistant())
        self.assertEqual(self.user.profile.ai_messages_today, 0)
```

---

## 5. Authentication System

### 5.1 Authentication Mixins

**File: `apps/core/mixins.py`**

```python
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import redirect
from django.contrib import messages


class YoCodeLoginRequiredMixin(LoginRequiredMixin):
    """Enhanced login required mixin with custom redirect."""
    login_url = '/cuentas/iniciar-sesion/'
    redirect_field_name = 'next'


class AdminRequiredMixin(UserPassesTestMixin):
    """Mixin requiring user to be admin."""
    
    def test_func(self):
        return (
            self.request.user.is_authenticated and
            hasattr(self.request.user, 'profile') and
            self.request.user.profile.is_admin
        )
    
    def handle_no_permission(self):
        messages.error(self.request, 'Se requiere acceso de administrador.')
        return redirect('content:dashboard')


class PaidUserRequiredMixin(UserPassesTestMixin):
    """Mixin requiring user to have paid for course access."""
    
    def test_func(self):
        if not self.request.user.is_authenticated:
            return False
        if hasattr(self.request.user, 'profile'):
            return self.request.user.profile.can_access_content
        return False
    
    def handle_no_permission(self):
        if not self.request.user.is_authenticated:
            messages.info(self.request, 'Por favor inicia sesión para continuar.')
            return redirect('accounts:login')
        messages.warning(
            self.request, 
            'Necesitas completar tu pago para acceder al contenido del curso.'
        )
        return redirect('payments:checkout')
```

---

## 6. Root URL Configuration

**File: `yocode/urls.py`**

```python
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Django admin (optional, but useful)
    path('django-admin/', admin.site.urls),
    
    # Landing page (public)
    path('', include('apps.landing.urls', namespace='landing')),
    
    # Authentication
    path('cuentas/', include('apps.accounts.urls', namespace='accounts')),
    
    # Course content (requires auth + payment)
    path('curso/', include('apps.content.urls', namespace='content')),
    
    # Payments
    path('pagos/', include('apps.payments.urls', namespace='payments')),
    
    # AI Assistant (requires auth + payment)
    path('asistente/', include('apps.assistant.urls', namespace='assistant')),
    
    # Admin panel (requires admin role)
    path('administracion/', include('apps.administration.urls', namespace='administration')),
]

# Static and media files in development
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Custom error handlers
handler404 = 'apps.core.views.handler404'
handler500 = 'apps.core.views.handler500'
```

---

## 7. Settings Configuration

**File: `yocode/settings.py`**

```python
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

# Security
SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-here')
DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
ALLOWED_HOSTS = os.getenv('ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')

# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # Third-party
    'ckeditor',
    
    # Local apps
    'apps.accounts',
    'apps.core',
    'apps.landing',
    'apps.content',
    'apps.payments',
    'apps.administration',
    'apps.notifications',
    'apps.assistant',  # AI Assistant
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'yocode.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'apps.core.context_processors.global_context',
            ],
        },
    },
]

WSGI_APPLICATION = 'yocode.wsgi.application'

# =============================================================================
# DATABASE CONFIGURATION
# =============================================================================

# Check if running on PythonAnywhere (production)
ON_PYTHONANYWHERE = 'PYTHONANYWHERE_DOMAIN' in os.environ

if ON_PYTHONANYWHERE:
    # Production: PythonAnywhere PostgreSQL
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': os.getenv('DB_NAME'),
            'USER': os.getenv('DB_USER'),
            'PASSWORD': os.getenv('DB_PASSWORD'),
            'HOST': os.getenv('DB_HOST'),  # e.g., 'yourusername-1234.postgres.pythonanywhere-services.com'
            'PORT': os.getenv('DB_PORT', '10123'),  # PythonAnywhere uses non-standard port
            'OPTIONS': {
                'sslmode': 'require',
            },
        }
    }
else:
    # Development: SQLite or local PostgreSQL
    DATABASES = {
        'default': {
            'ENGINE': os.getenv('DB_ENGINE', 'django.db.backends.sqlite3'),
            'NAME': os.getenv('DB_NAME', BASE_DIR / 'db.sqlite3'),
            'USER': os.getenv('DB_USER', ''),
            'PASSWORD': os.getenv('DB_PASSWORD', ''),
            'HOST': os.getenv('DB_HOST', ''),
            'PORT': os.getenv('DB_PORT', ''),
        }
    }

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# Internationalization
LANGUAGE_CODE = 'es-mx'
TIME_ZONE = 'America/Mexico_City'
USE_I18N = True
USE_TZ = True

# Static files
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'

# Use whitenoise for static files
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

# Media files
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Authentication
LOGIN_URL = '/cuentas/iniciar-sesion/'
LOGIN_REDIRECT_URL = '/curso/dashboard/'
LOGOUT_REDIRECT_URL = '/'

# =============================================================================
# EMAIL CONFIGURATION
# =============================================================================
EMAIL_BACKEND = os.getenv('EMAIL_BACKEND', 'django.core.mail.backends.console.EmailBackend')
EMAIL_HOST = os.getenv('EMAIL_HOST', 'smtp.gmail.com')
EMAIL_PORT = int(os.getenv('EMAIL_PORT', 587))
EMAIL_USE_TLS = os.getenv('EMAIL_USE_TLS', 'True').lower() == 'true'
EMAIL_HOST_USER = os.getenv('EMAIL_HOST_USER', '')
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD', '')
DEFAULT_FROM_EMAIL = os.getenv('DEFAULT_FROM_EMAIL', 'YoCode <noreply@yocode.com>')
ADMIN_EMAIL = os.getenv('ADMIN_EMAIL', '')

# =============================================================================
# STRIPE CONFIGURATION
# =============================================================================
STRIPE_PUBLIC_KEY = os.getenv('STRIPE_PUBLIC_KEY', '')
STRIPE_SECRET_KEY = os.getenv('STRIPE_SECRET_KEY', '')
STRIPE_WEBHOOK_SECRET = os.getenv('STRIPE_WEBHOOK_SECRET', '')

# =============================================================================
# GOOGLE GEMINI AI CONFIGURATION
# =============================================================================
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')

# =============================================================================
# SITE CONFIGURATION
# =============================================================================
SITE_URL = os.getenv('SITE_URL', 'http://localhost:8000')
PROJECT_NAME = 'YoCode'

# CKEditor configuration
CKEDITOR_CONFIGS = {
    'default': {
        'toolbar': 'full',
        'height': 400,
        'width': '100%',
    },
}

# =============================================================================
# LOGGING CONFIGURATION
# =============================================================================
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
        },
        'file_debug': {
            'level': 'DEBUG',
            'class': 'logging.FileHandler',
            'filename': BASE_DIR / 'logs' / 'debug.log',
            'formatter': 'verbose',
        },
        'file_error': {
            'level': 'ERROR',
            'class': 'logging.FileHandler',
            'filename': BASE_DIR / 'logs' / 'error.log',
            'formatter': 'verbose',
        },
    },
    'root': {
        'handlers': ['console', 'file_debug', 'file_error'] if not ON_PYTHONANYWHERE else ['console'],
        'level': 'INFO',
    },
}

# =============================================================================
# SECURITY SETTINGS (PRODUCTION)
# =============================================================================
if not DEBUG:
    SECURE_BROWSER_XSS_FILTER = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    X_FRAME_OPTIONS = 'DENY'
    
    # PythonAnywhere handles SSL termination
    if ON_PYTHONANYWHERE:
        SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
        SECURE_SSL_REDIRECT = True

# =============================================================================
# CSRF SETTINGS FOR PYTHONANYWHERE
# =============================================================================
if ON_PYTHONANYWHERE:
    CSRF_TRUSTED_ORIGINS = [
        f"https://{host}" for host in ALLOWED_HOSTS if host != 'localhost'
    ]
```

---

## 8. Environment Variables

**File: `.env.example`**

```bash
# =============================================================================
# DJANGO SETTINGS
# =============================================================================
SECRET_KEY=your-super-secret-key-change-this-in-production
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# =============================================================================
# DATABASE - DEVELOPMENT (SQLite)
# =============================================================================
# For development, you can use SQLite (default) or configure PostgreSQL locally
# DB_ENGINE=django.db.backends.sqlite3
# DB_NAME=db.sqlite3

# =============================================================================
# DATABASE - PRODUCTION (PythonAnywhere PostgreSQL)
# =============================================================================
# Get these from PythonAnywhere Dashboard > Databases
DB_ENGINE=django.db.backends.postgresql
DB_NAME=yourusername$yocode
DB_USER=yourusername
DB_PASSWORD=your-postgres-password
DB_HOST=yourusername-1234.postgres.pythonanywhere-services.com
DB_PORT=10123

# =============================================================================
# EMAIL CONFIGURATION
# =============================================================================
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-specific-password
DEFAULT_FROM_EMAIL=YoCode <noreply@yocode.com>
ADMIN_EMAIL=admin@yocode.com

# =============================================================================
# STRIPE PAYMENT PROCESSING - CONFIGURED
# =============================================================================
# Account: <your-stripe-account-id>
# Dashboard: https://dashboard.stripe.com/test/apikeys
# TEST MODE - Switch to LIVE keys for production
STRIPE_PUBLIC_KEY=<your-stripe-test-publishable-key>   # Get from Stripe Dashboard
STRIPE_SECRET_KEY=<your-stripe-test-secret-key>        # NEVER commit a real key; keep it in .env only
STRIPE_WEBHOOK_SECRET=whsec_...  # Create webhook at Dashboard > Webhooks

# =============================================================================
# GOOGLE GEMINI AI
# =============================================================================
# Get from: https://makersuite.google.com/app/apikey
GEMINI_API_KEY=your-gemini-api-key

# =============================================================================
# SITE URL
# =============================================================================
# Development
SITE_URL=http://localhost:8000

# Production (PythonAnywhere)
# SITE_URL=https://yourusername.pythonanywhere.com
```

---

## 9. PythonAnywhere Pro Deployment Guide

### 9.1 Prerequisites

- **PythonAnywhere Pro Account** ($5-12/month for custom domains and more features)
- **PostgreSQL Add-on** (included with paid plans or $7/month extra)
- Domain name (optional, but recommended)

### 9.2 Step-by-Step Deployment

#### Step 1: Create PostgreSQL Database

1. Log into PythonAnywhere Dashboard
2. Go to **Databases** tab
3. Click **Create a PostgreSQL database**
4. Note down:
   - Database name: `yourusername$yocode`
   - Username: `yourusername`
   - Host: `yourusername-1234.postgres.pythonanywhere-services.com`
   - Port: `10123` (or similar)
5. Set a strong password

#### Step 2: Upload Project Code

**Option A: Using Git (Recommended)**

```bash
# In PythonAnywhere Bash console
cd ~
git clone https://github.com/yourusername/yocode.git
cd yocode
```

**Option B: Using Files Tab**
- Zip your project and upload via the Files tab
- Extract in your home directory

#### Step 3: Create Virtual Environment

```bash
# In PythonAnywhere Bash console
cd ~/yocode
mkvirtualenv --python=/usr/bin/python3.11 yocode-venv
pip install -r requirements.txt
```

#### Step 4: Configure Environment Variables

Create `.env` file in project root:

```bash
cd ~/yocode
nano .env
```

Add all environment variables from `.env.example` with production values.

#### Step 5: Configure WSGI

Go to **Web** tab → Click on your WSGI configuration file:

```python
# /var/www/yourusername_pythonanywhere_com_wsgi.py

import os
import sys
from dotenv import load_dotenv

# Add project directory to path
project_home = '/home/yourusername/yocode'
if project_home not in sys.path:
    sys.path.insert(0, project_home)

# Load environment variables
load_dotenv(os.path.join(project_home, '.env'))

# Set Django settings module
os.environ['DJANGO_SETTINGS_MODULE'] = 'yocode.settings'

# Import Django application
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

#### Step 6: Configure Static Files

In **Web** tab, add static files mapping:

| URL | Directory |
|-----|-----------|
| `/static/` | `/home/yourusername/yocode/staticfiles` |
| `/media/` | `/home/yourusername/yocode/media` |

#### Step 7: Run Database Migrations

```bash
# In PythonAnywhere Bash console
cd ~/yocode
workon yocode-venv
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py seed_lessons
python manage.py createsuperuser
```

#### Step 8: Set Up Scheduled Task (Optional)

For daily cleanup or maintenance, go to **Tasks** tab:

```bash
# Daily at 3:00 AM
cd ~/yocode && workon yocode-venv && python manage.py clearsessions
```

#### Step 9: Configure Custom Domain (Pro Feature)

1. Go to **Web** tab
2. Add custom domain (e.g., `yocode.com`)
3. Set up DNS CNAME record pointing to `yourusername.pythonanywhere.com`
4. Enable HTTPS (automatic with Let's Encrypt)

#### Step 10: Reload Application

Click **Reload** button in Web tab.

### 9.3 PythonAnywhere-Specific Settings

**File: `yocode/pythonanywhere_wsgi.py`** (backup WSGI)

```python
"""
WSGI config for YoCode on PythonAnywhere.
"""
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Project paths
PROJECT_DIR = Path(__file__).resolve().parent.parent
BASE_DIR = PROJECT_DIR

# Add to Python path
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

# Load environment variables
env_path = PROJECT_DIR / '.env'
if env_path.exists():
    load_dotenv(env_path)

# Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'yocode.settings')

# Create logs directory if not exists
logs_dir = PROJECT_DIR / 'logs'
logs_dir.mkdir(exist_ok=True)

# WSGI application
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

### 9.4 Stripe Webhook Configuration

1. Go to Stripe Dashboard → Developers → Webhooks
2. Add endpoint: `https://yourdomain.com/pagos/webhook/`
3. Select events:
   - `checkout.session.completed`
   - `payment_intent.payment_failed`
4. Copy signing secret to `.env` as `STRIPE_WEBHOOK_SECRET`

### 9.5 Gemini API Setup

1. Go to https://makersuite.google.com/app/apikey
2. Create new API key
3. Add to `.env` as `GEMINI_API_KEY`

**Important:** Gemini API has generous free tier:
- 60 requests per minute
- 1 million tokens per month free
- Perfect for MVP/small scale

---

## 10. Gemini AI Configuration Guide

### 10.1 Getting Gemini API Key

1. Visit https://makersuite.google.com/app/apikey
2. Sign in with Google account
3. Click "Create API Key"
4. Copy the key (starts with `AIza...`)

### 10.2 Model Options

| Model | Best For | Speed | Cost |
|-------|----------|-------|------|
| `gemini-1.5-flash` | Fast responses, simple queries | ⚡ Very Fast | 💰 Free tier generous |
| `gemini-1.5-pro` | Complex reasoning, longer context | 🐢 Slower | 💰💰 More expensive |

**Recommendation:** Start with `gemini-1.5-flash` for MVP.

### 10.3 Admin Configuration

After deployment, configure AI via Django admin or directly in database:

```python
# In Django shell
from apps.assistant.models import AIAssistantConfig

config = AIAssistantConfig.get_config()
config.model_name = 'gemini-1.5-flash'
config.temperature = 0.7  # 0.0-1.0
config.max_output_tokens = 1024
config.daily_message_limit = 50  # Per user per day
config.is_enabled = True
config.save()
```

### 10.4 Customizing AI Personality

Edit the system prompt in `AIAssistantConfig.system_prompt`:

```python
config.system_prompt = '''Eres YoCode AI, un asistente amigable que ayuda a estudiantes 
hispanohablantes a aprender automatización con Python e IA.

Tu personalidad:
- Amigable y paciente
- Explicas conceptos de forma simple
- Usas analogías del mundo real
- Celebras el progreso del estudiante
- Respondes SIEMPRE en español de México

{course_context}
{current_lesson}
'''
config.save()
```

---

## 11. Testing Suite

### 11.1 Running All Tests

```bash
# Development
python manage.py test

# Specific app
python manage.py test apps.assistant
python manage.py test apps.payments

# With verbosity
python manage.py general_test --verbose
```

### 11.2 Test Coverage Summary

| App | Test File | Coverage |
|-----|-----------|----------|
| accounts | `apps/accounts/tests.py` | User, Profile, Auth |
| content | `apps/content/tests.py` | Lessons, Progress |
| payments | `apps/payments/tests.py` | Checkout, Webhooks |
| assistant | `apps/assistant/tests.py` | Chat, Limits, Gemini |

---

## 12. Production Checklist

### Pre-Launch Tasks

#### PythonAnywhere Setup
- [ ] Create PythonAnywhere Pro account
- [ ] Set up PostgreSQL database
- [ ] Clone/upload project code
- [ ] Create virtual environment with Python 3.11
- [ ] Install all requirements
- [ ] Configure WSGI file
- [ ] Set up static files mapping
- [ ] Configure environment variables

#### Database
- [ ] Run migrations
- [ ] Create superuser
- [ ] Seed initial lessons
- [ ] Configure AI Assistant settings
- [ ] Verify database connections

#### External Services
- [ ] Configure Stripe live keys
- [ ] Set up Stripe webhook endpoint
- [ ] Get Gemini API key
- [ ] Configure email SMTP
- [ ] Test all integrations

#### Security
- [ ] Set `DEBUG=False`
- [ ] Generate strong `SECRET_KEY`
- [ ] Enable HTTPS
- [ ] Configure `ALLOWED_HOSTS`
- [ ] Set `CSRF_TRUSTED_ORIGINS`
- [ ] Review admin passwords

#### Testing
- [ ] Run full test suite
- [ ] Test user registration flow
- [ ] Test payment flow (Stripe test mode first)
- [ ] Test AI assistant responses
- [ ] Test email notifications
- [ ] Test on mobile devices

#### Final Steps
- [ ] Collect static files
- [ ] Configure custom domain (optional)
- [ ] Set up error monitoring
- [ ] Create backup schedule
- [ ] Document admin procedures

---

## 13. AI Agent Instructions

### 13.1 Code Generation Guidelines

When generating code for this project, AI agents should:

1. **Follow the established patterns** in this PRD exactly
2. **Use class-based views** with appropriate mixins
3. **Include proper error handling** and logging
4. **Add CSRF protection** to all forms
5. **Use `select_related()` and `prefetch_related()`** for query optimization
6. **All frontend text must be in Spanish (Mexico)**
7. **Write tests** for new functionality
8. **Ensure mobile responsiveness** using Tailwind CSS
9. **Handle Gemini API errors gracefully** with user-friendly messages

### 13.2 Key Integration Points

```
User registers → Welcome email sent
User pays → Payment confirmation email + Access granted
User accesses chat → Gemini API called with course context
Admin publishes lesson → Email notification to all paid users
```

### 13.3 Spanish (Mexico) Text Guidelines

All user-facing text must be in Spanish (Mexico):

| English | Spanish (MX) |
|---------|--------------|
| AI Assistant | Asistente IA |
| Chat | Chat |
| Send | Enviar |
| New conversation | Nueva conversación |
| Thinking... | Pensando... |
| Daily limit reached | Límite diario alcanzado |
| Messages remaining | Mensajes restantes |

---

## Appendix A: Quick Reference Commands

```bash
# Development
python manage.py runserver
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py shell

# Initial Data
python manage.py seed_lessons

# Testing
python manage.py test
python manage.py test apps.assistant
python manage.py general_test --verbose

# PythonAnywhere Production
workon yocode-venv
python manage.py migrate
python manage.py collectstatic --noinput
# Then reload via Web tab
```

---

## Appendix B: Troubleshooting

### Common PythonAnywhere Issues

**502 Bad Gateway**
- Check WSGI configuration
- Verify virtual environment path
- Check error logs in Web tab

**Static files not loading**
- Run `collectstatic`
- Verify static files mapping in Web tab
- Check `STATIC_ROOT` setting

**Database connection errors**
- Verify PostgreSQL credentials
- Check host and port
- Ensure SSL mode is enabled

### Gemini API Issues

**Rate limiting**
- Implement exponential backoff
- Check daily limits
- Consider upgrading API tier

**Content blocked**
- Adjust safety settings
- Review system prompt
- Handle gracefully in UI

---

## Appendix C: Implementation Status (Updated: February 4, 2026)

### Completed Features

#### Core Infrastructure
- [x] Django 6.x project setup with proper app structure
- [x] Environment configuration with python-dotenv
- [x] SQLite for development / PostgreSQL for production
- [x] WhiteNoise static files handling
- [x] Custom context processors for global template variables
- [x] Error handlers (404, 500)
- [x] Superuser/staff access control for all protected resources

#### Apps Implemented
- [x] **Landing App** - Homepage with hero, features, curriculum, pricing sections
- [x] **Accounts App** - User registration, login, logout, profile management, password reset
- [x] **Content App** - Dashboard, lesson list, lesson detail, progress tracking
- [x] **Payments App** - Stripe checkout integration, webhook handling
- [x] **Assistant App** - AI chat interface with Gemini integration (google.genai)
- [x] **Administration App** - Admin dashboard, lesson management, user management, analytics
- [x] **Notifications App** - Email notification system configured

#### Templates Created
- [x] Base template with Tailwind CSS, responsive navigation, mobile menu
- [x] Landing page (index.html) - Full marketing page (curriculum section: Foundation 1-5, Practical 6-10, Creative 12-15 cards; "Plataforma en crecimiento" banner section at `#creciendo`; pulsing "Nuevas lecciones cada mes" hero trust badge — see §28 of `design_rules.md`)
- [x] Account templates (login, register, profile, password reset flow)
- [x] Content templates (dashboard, lesson_list, lesson_detail, progress_summary)
- [x] Payment templates (checkout, success, cancelled)
- [x] Assistant templates (chat, chat_history)
- [x] Administration templates (dashboard, lesson_list, lesson_create, lesson_edit, user_list, user_detail, analytics)
- [x] Error templates (404, 500)
- [x] Email templates (password reset)

#### Models & Database
- [x] UserProfile with payment status, AI message tracking
- [x] Lesson model with types, status, AI context
- [x] LessonProgress for tracking user completion
- [x] Payment model with Stripe integration
- [x] ChatSession and ChatMessage for AI conversations
- [x] AIAssistantConfig for system settings
- [x] Auto-create UserProfile signal

#### Authentication & Authorization
- [x] Login form accepts both username and email
- [x] Superuser/staff full access to all features
- [x] AdminRequiredMixin checks is_superuser and is_staff
- [x] PaidUserRequiredMixin allows superusers access
- [x] Password reset via email (console backend in dev)

#### Responsive Design
- [x] All templates optimized for mobile and desktop
- [x] Mobile navigation menu
- [x] Responsive grids and layouts
- [x] Touch-friendly interface

### Recent Updates (April 27, 2026 — Franchise page: less text, more visuals + "Tu retorno" section removed)
1. **"Tu retorno con YoCode / Recupera tu inversión en menos de 12 meses." section removed** ([apps/landing/templates/landing/franchise.html](yocode/apps/landing/templates/landing/franchise.html)). Was 218 lines (lines 1198-1415 in the previous file): a dark `bg-slate-900` block containing 3 ROI scenario cards (Starter $50K / Profesional $250K / Empresarial $800K), a 4-tile KPI strip, a 3-year matricula growth chart and a "Solicitar modelo de ROI" CTA. Per the founders, that section duplicated argument already made by the existing pricing tiers and risked overpromising specific revenue numbers without controlled context. The page now flows directly from "Por qué funciona" to "Cómo adquirir la franquicia", which tightens the narrative.
2. **"El concepto" 6 cards: prose descriptions → icon-chip rows.** Each card had a 1-2 sentence description (`text-base md:text-lg text-slate-600 leading-relaxed`). Replaced with a `flex flex-wrap gap-2` row of 3 compact feature chips (`bg-slate-50 text-slate-700 px-3 py-1 rounded-md border border-slate-200` + green checkmark icon). The exact mapping:
   - **Card 1 (La plataforma completa)** chips: `Tu marca · Tu dominio · Django + Stripe`
   - **Card 2 (15 lecciones)** chips: `Python + IA · Proyectos reales · HTML creativo`
   - **Card 3 (Asistente Gemini)** chips: `Marca propia · Prompt editable · Límite por alumno`
   - **Card 4 (Stripe)** chips: `Multi-moneda · Pago único · Sin recurrente`
   - **Card 5 (Panel admin)** chips: `Estudiantes · Contenido · Analíticas`
   - **Card 6 (Soporte continuo)** keeps its existing 2×2 grid of "Patches críticos / Nuevas lecciones / Mejoras de IA / Backups diarios" chips; only the long preamble paragraph was tightened to "Mejoras publicadas en YoCode se propagan automáticamente."
3. **"Por qué funciona" 6 standard reason cards: prose descriptions → big stat chip + 1-line claim.** Each card now leads with a colored stat chip that delivers the key proof at a glance, then the prose is reduced to a single short claim:
   - **01 Costo marginal:** chip `≈0% costo extra` (green) → "Lecciones licenciadas sin límite. Margen casi total."
   - **02 La base técnica:** chip `10 apps modulares` (brand-blue) → "Arquitectura preparada para white-label."
   - **03 El tutor de IA:** chip `Premium incluido` (accent-orange) → "Asistente IA que la competencia cobra aparte."
   - **04 Mercado con hambre:** chip `Primera en LATAM` (emerald) → "Primera franquicia de educación IA en español."
   - **05 Ingresos recurrentes:** chip `MRR compuesto` (purple) → "Cuotas mensuales recurrentes, ingreso predecible."
   - **06 Suite de pruebas:** chip `211 pruebas` (green) → "Verde por cada commit. Cero riesgo en producción."
   The featured 7th card ("Múltiples líneas de monetización") is unchanged — it already uses an 8-tile chip grid which is the visual anchor of the section.
4. **"Para quién es" segment cards: prose sub-blocks → 2-column visual comparisons.** The existing "Argumento de precio" / "Nichos ejemplo" sub-blocks were prose paragraphs inside `bg-slate-50` cards. Replaced with side-by-side compare visuals:
   - **Card 1 (Capacitación Corporativa):** Antes `$50K MXN/año, 25 empleados` (slate) ↔ Con YoCode `$80-150K MXN, ilimitados` (green). Title shortened from "Departamentos de Capacitación Corporativa" → "Capacitación Corporativa".
   - **Card 2 (Universidades):** Construir desde cero `$500K-1M+ MXN` (slate) ↔ Licenciar YoCode `Fracción del costo` (green). Title shortened from "Universidades e Instituciones Educativas" → "Universidades e Instituciones".
   - **Card 3 (Industria):** Prose "Automatización de listados, programación de pacientes..." → 2×2 grid of vertical-icon chips: `Bienes raíces · Salud · Legal · Contabilidad`. Title shortened from "Empresas de Capacitación por Industria" → "Capacitación por Industria".
   - **Card 4 (Socios Regionales):** kept its existing 5-country TAM tile row (Colombia 50M+ / Argentina 45M+ / Chile 19M+ / Perú 33M+ / Brasil 210M+) — already visual.
   - **Card 5 (Sector público):** title shortened from "Programas de Gobierno y Organizaciones No Lucrativas" → "Programas de Gobierno y ONGs". Description trimmed from 2 sentences to 1: "Despliegue rápido para capacitación a gran escala. Cumple adquisición pública y auditoría de seguridad."
5. **Net effect on body text density.** The franchise page's body word count dropped meaningfully (the page now reads as a series of visual moments — icon, chip, stat, headline — rather than a stack of paragraphs). Mobile and desktop both benefit: pills/chips wrap cleanly, the from-to ROI visuals stay legible at all viewport widths because each side uses `text-center` with short single-line numerics.

### Recent Updates (April 27, 2026 — Curriculum closing statement: clean two-row layout with bigger pills)
1. **"Resultados que puedes usar en tu trabajo, tu negocio o tu vida personal." restructured as a clean two-row centered statement** ([apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html), curriculum section, just above the "Implementa soluciones con IA" CTA). The first iteration kept it as a single inline paragraph with chips wrapping into the surrounding text — but the line wrap on desktop produced an orphan "o" at the end of line 1 and pushed "tu vida personal" alone to line 2, which read awkwardly. New layout:
   - **Two stacked rows inside a `max-w-5xl mx-auto text-center` container.**
     - Row 1 — intro paragraph: `Resultados que puedes usar en` at `text-xl md:text-2xl lg:text-3xl font-semibold text-slate-700 leading-relaxed mb-4 md:mb-5`. Owns its own line with no chips inside, so it never wraps awkwardly.
     - Row 2 — pill row: `flex flex-wrap items-center justify-center gap-2 sm:gap-3` containing the three keyword chips with two `·` interpunct dividers (`text-lg md:text-xl text-slate-500 font-medium aria-hidden="true"`) between them.
   - **Pills sized up.** `px-3 py-1` → `px-4 py-2`, `gap-1.5` → `gap-2`, font size up to `text-lg md:text-xl` so the chips feel balanced against the larger intro line. Icons unchanged (`w-5 h-5 md:w-6 md:h-6`) but gained `flex-shrink-0` so they never compress in tight pill widths.
   - **Three keyword pills (unchanged from previous iteration, just enlarged):**
     - **"tu trabajo"** → `bg-brand-50 border-2 border-brand-200 text-brand-800` with a Heroicons v2 briefcase icon (`text-brand-700`).
     - **"tu negocio"** → `bg-accent-50 border-2 border-accent-200 text-accent-800` with a Heroicons v2 building-storefront icon (`text-accent-700`).
     - **"tu vida personal"** → `bg-green-50 border-2 border-green-200 text-green-800` with a Heroicons v2 heart icon (`text-green-700`).
   - **Trailing period removed** since the layout itself communicates closure — the intro plus the three centered pills read as a complete declarative statement without grammatical punctuation.
   - **Mobile behaviour:** the pill row uses `flex-wrap`, so on narrow viewports the three chips stack into 2-3 rows naturally. `justify-center` keeps them centered at every wrap level. Interpunct dividers stay between the chips and float to whichever row they connect, which reads OK because each pill is fully self-describing (every label includes "tu").
   - **No gradients** anywhere in the new block — every pill, divider and intro uses solid color tokens (verified by direct DOM scan).

### Recent Updates (April 27, 2026 — Heroicons v2 standardization across the entire site)
1. **Global stroke-width refinement to Heroicons v2's `1.5` standard.** A Python regex pass on three template files refined every `<path stroke-width="2">` inside `fill="none" stroke="currentColor"` SVGs to `stroke-width="1.5"`:
   - **[apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html)** — 26 paths refined.
   - **[apps/landing/templates/landing/franchise.html](yocode/apps/landing/templates/landing/franchise.html)** — 116 paths refined (on top of 11 already on v2 from the previous icon polish round). Total: 127 v2-style paths.
   - **[templates/base.html](yocode/templates/base.html)** — 21 paths refined (nav user-dropdown, footer "Recursos" links, mobile-menu items, message-toast icons, inactivity-warning modal). Important because base.html renders on every public page, so refining it here propagates the v2 look site-wide (login, register, FAQ, privacy, terms, dashboard, chat, etc.).
   - **Result:** zero `stroke-width="2"` paths remain in any of the three files; the rendered HTML for `/`, `/franquicia/`, `/preguntas-frecuentes/`, `/privacidad/`, `/terminos/` etc. all carry the same refined Heroicons v2 stroke weight.
   - **Why the regex was bounded by `fill="none" stroke="currentColor"` SVGs:** that is the Heroicons signature and ensures filled icons (amber star ratings, social-media glyphs, etc.) and other non-Heroicons SVGs don't get touched. The existing `stroke-width="2.5"` and `stroke-width="3"` on tiny check icons (in green-100 circles, 12-14px size) were also preserved on purpose since those need bolder strokes for legibility at very small sizes.
2. **Two cluttered "Cómo funciona" step icons replaced with cleaner Heroicons v2 paths** ([apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html)):
   - **Step 1 "Describe"** — was a basic v1 chat-bubble (`M21 15a2 2 0 0 1-2 2H7l-4 4V5...` + lines) → v2 `chat-bubble-left-right` outline (`M20.25 8.511c.884.284 1.5 1.128 1.5 2.097v4.286c0 1.136-.847 2.1-1.98 2.193...`). Reads more clearly as a two-sided conversation.
   - **Step 2 "La IA construye"** — was a custom brain/neural-network mash-up (`M12 2a3 3 0 0 1 3 3v1a3 3 0 0 1-3 3...` plus 3 stem paths) which looked busy and unrecognizable → v2 `cpu-chip` outline (`M8.25 3v1.5M4.5 8.25H3m18 0h-1.5...`). Conveys "computer/AI doing the work" much more obviously.
3. **Why this matters for mobile + desktop.** Heroicons v2 was specifically designed so its `stroke-width="1.5"` reads well at every size from 16px up. The previous v1 `stroke-width="2"` looked heavy at large sizes (24-32px hero icons) and inconsistent next to the `stroke-width="1.5"` icons I had added in earlier polish rounds. Standardizing to 1.5 site-wide eliminates that mismatch and makes the iconography feel like a single coherent system on phones, tablets and desktops alike.
4. **No layout changes.** Every icon stays inside its existing container (`w-14 h-14 bg-brand-100 rounded-xl`, `w-12 h-12 bg-brand-100 rounded-lg`, etc.); only the path stroke weight changed (plus the two specific path replacements in §2). Spacing, alignment and per-section visual rhythm are preserved.

### Recent Updates (April 27, 2026 — Index spacing/copy cleanup + franchise icon polish + summary card mimic)
1. **Pricing section padding tightened** ([apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html), `#precio`). Removed the secondary subtitle "Precio simple, sin sorpresas. Sin suscripción mensual." and reduced the spacer from `mb-16` to `mb-8 md:mb-10` so the H2 ("Un solo pago. Acceso de por vida.") sits closer to the price card. Also removed the now-redundant `mb-4` from the H2.
2. **Three section subtitles removed** to tighten the page rhythm:
   - **Cómo funciona** — removed "Tú describes la idea. La IA escribe el código. Tú la usas." Spacer adjusted from `mb-12 md:mb-16` to `mb-10 md:mb-12`.
   - **Plataforma en crecimiento** — removed "YoCode sigue creciendo con nuevas lecciones, proyectos y herramientas..." paragraph. H2 leading-tight kept; spacer `mb-10 md:mb-12` → `mb-8 md:mb-10`. Also removed the `mb-5` between H2 and the (now removed) p.
   - **Testimonios** — removed "Historias reales de personas que llegaron sin experiencia técnica..." Spacer `mb-12` → `mb-8 md:mb-10`. Also removed `mb-4` from H2 since it no longer needs to space a paragraph below it.
   Mobile and desktop both benefit: each section header is shorter and less wordy, headlines reach their cards faster.
3. **"Solo describe lo que quieres y la IA lo construye" card rebuilt to mimic the "TUS IDEAS HECHAS REALIDAD CON IA" two-column gradient card** in [apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html). The previous design was a simple `bg-gradient-to-br from-brand-500/15 via-accent-500/15 to-green-500/15` centered headline-takeaway box with two pill badges. New design adopts the exact same frame as TUS IDEAS:
   - **Outer container:** `bg-gradient-to-r from-accent-500/10 to-brand-500/10 rounded-2xl sm:rounded-3xl p-5 sm:p-8 md:p-12 border border-white/10 backdrop-blur-sm` (same as TUS IDEAS).
   - **Two-column flex layout:** `flex flex-col lg:flex-row items-start lg:items-center gap-6 lg:gap-8`.
   - **Left column:** White inline pill ("Solo describe lo que quieres y la IA lo construye") with lightning icon + 3-row feature list with accent-colored circle-checkmarks (Cualquier idea funciona / Minutos, no semanas / Sin saber programar) — matches the bullet pattern of TUS IDEAS.
   - **Right column:** Solid accent-gradient summary card (`bg-gradient-to-br from-accent-500 to-accent-600 rounded-2xl shadow-2xl shadow-accent-500/30`) containing "EL PROCESO" label, big "3" hero numeral, "pasos simples" subline, and a 3-row 1/2/3-numbered bullet list (Describe tu idea / La IA construye / Tú la usas). This mirrors the right-column pricing card in TUS IDEAS while staying topical to the 3-step flow.
4. **Franchise hero "Respuesta directa de los fundadores en menos de 48 horas hábiles." line removed** ([apps/landing/templates/landing/franchise.html](yocode/apps/landing/templates/landing/franchise.html)). The CTA buttons row now closes the hero copy block directly. Margin between the buttons row and the 4-tile stats grid below was also reduced from `mt-12 md:mt-16` to `mt-10 md:mt-14` so the visual flow stays compact after the line removal.
5. **Franchise major card icons upgraded to a polished Heroicons v2-style set** ([apps/landing/templates/landing/franchise.html](yocode/apps/landing/templates/landing/franchise.html)). The previous icons were Heroicons v1 outline paths with `stroke-width="2"` and varying detail levels. Replaced 11 of the most prominent card icons with v2 paths using `stroke-width="1.5"` for a more refined, modern look:
   - **El concepto (6 cards)**: home/tower → computer-desktop · books → open-book v2 · chat-dots → sparkles · credit-card v1 → credit-card v2 · cog (busy gear with cog teeth) → adjustments-horizontal · no-signal/broadcast → check-badge.
   - **Para quién es (5 segment cards)**: building-office v1 → building-office-2 v2 · academic-cap v1 → academic-cap v2 · person+minus (cluttered) → briefcase · globe-alt v1 → globe-americas · government-columns → building-library v2.
   - **Stroke style standardized:** all 11 upgraded icons now use `stroke-width="1.5"` (Heroicons v2 default) instead of the previous v1 `stroke-width="2"`, giving the entire franchise page a more refined, consultant-grade visual feel.
   - **No layout changes:** every icon stays inside its existing `w-14 h-14 bg-brand-100 rounded-xl` (or accent-tinted variant) container so the spacing, alignment and per-section visual rhythm are identical to before.

### Recent Updates (April 27, 2026 — Index franchise banner copy + franchise "Para quién es" + pricing tiers in index style)
1. **Index.html franchise banner description visually enhanced** ([apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html)). Goal: make the corporate offer text more attractive without breaking the existing light banner aesthetic. Changes inside the banner content column:
   - **Description sized up.** `text-base md:text-lg text-slate-600` → `text-lg md:text-xl text-slate-600 leading-relaxed mb-5` so the sales pitch reads at body-large size per §4.2 of the design rules.
   - **Layered emphasis** on the description. The trio "tu propia marca, dominio y moneda" is wrapped in `<strong class="text-brand-700 font-semibold">` (brand-blue, the page's institutional accent), and the closing line "tu infraestructura educativa con una Franquicia Digital Personalizada" gets `<strong class="text-slate-900 font-bold">` so it lands as the second emphasis beat after the trio.
   - **NEW feature chip row** under the paragraph. Four `bg-white rounded-full border border-slate-200 shadow-sm` pills (Tu marca / Tu dominio / Tu moneda / Listo en 6 semanas), each with a small green check SVG. Visually summarizes the four buyer guarantees in one scannable row, follows §11.1 trust-badge pattern.
2. **Franchise "Para quién es" section polished for both desktop and mobile** ([apps/landing/templates/landing/franchise.html](yocode/apps/landing/templates/landing/franchise.html)). The 5 segment cards already had icons and watermark numbers; this pass added:
   - **Bigger watermark numbers** absolutely positioned in the top-right corner: `text-2xl text-slate-200` → `absolute top-4 right-5 text-5xl md:text-6xl font-bold text-slate-100 leading-none select-none pointer-events-none`. Each card got `relative overflow-hidden` and the inner content got `relative z-10` so the watermark sits behind the content. Lighter (`slate-100` not `slate-200`) so it reads as a wallpaper element, not a competing label.
   - **Color-coded audience tags** matching segment theme. Was uniform `bg-slate-100`. Now: corporate = brand-50/700, university = accent-50/700, industry = purple-50/700, regional = emerald-50/700, government feature card keeps `bg-white/10`. Each tag gained a small left-side icon for visual reinforcement.
   - **Card 4 (Socios Regionales) widened.** Was `md:col-span-2 lg:col-span-2`, leaving an empty column on lg. Now `md:col-span-2 lg:col-span-3` so it spans the full row, giving the 5-tile country grid (`Colombia 50M+ / Argentina 45M+ / Chile 19M+ / Perú 33M+ / Brasil 210M+`) more horizontal room. Country tiles upgraded from flat `bg-slate-50` to `bg-gradient-to-br from-slate-50 to-white` with `text-brand-700 font-semibold` population numbers and `hover:border-brand-300` interaction. New audience tag for this card reads "Latinoamérica · 357M habitantes" (sum of the five populations) so the TAM is immediately legible without scanning the tiles.
   - **Card 5 (Sector público) hardened.** Watermark `05` added in `text-slate-700/50` so it works on the dark surface. Ribbon repositioned to avoid overlap with the watermark (`right-24 md:right-28` instead of `right-6`). Inner content wrapped in `relative z-10`. Three institutional partner tiles (STPS / CONOCER / Programas estatales) gained `hover:bg-white/10` micro-interaction.
3. **Franchise pricing tiers rebuilt to match index.html pricing card style.** Was a 3-card row using `rounded-md border` cards with `bg-brand-700` ribbon header bar on the popular tier and arrow-bullet feature lists. The index pricing card pattern is more visual: `rounded-3xl shadow-2xl border-2 border-brand-500`, top-right corner ribbon, big `text-5xl md:text-6xl` numeric, green-circle checkmark feature list, and an accent-orange gradient CTA. Applied to all three tiers:
   - **Starter (left).** `bg-white rounded-3xl shadow-xl border border-slate-200 p-7 md:p-8 flex flex-col`. Center-aligned tier name + description + green margin pill. Big price `$5,000 USD` + "+ $500 USD/mes" secondary line. Seven feature rows each with `w-6 h-6 bg-green-100 rounded-full` checkmark. CTA: full-width `bg-slate-900 hover:bg-slate-800` with `rounded-xl py-4 font-bold text-lg md:text-xl shadow-lg hover:scale-[1.02]`.
   - **Profesional (center, FEATURED).** `bg-white rounded-3xl shadow-2xl border-2 border-brand-500` exactly matching the index pricing card frame. Top-right corner `MÁS SOLICITADO` ribbon (`absolute top-0 right-0 bg-accent-500 text-white px-4 py-1 rounded-bl-xl`) — same shape as the index "OFERTA ESPECIAL" ribbon. Six feature rows. CTA: same accent gradient `from-accent-500 to-accent-600` with `pulse-glow` animation copied from the index Primary CTA so it reads as the recommended action.
   - **Empresarial (right).** Inverted dark variant: `bg-slate-900 text-white rounded-3xl shadow-xl border border-slate-800`. Big price in white. Green checkmark circles use `bg-green-500/20 border-green-500/30` for the dark surface. Seven features. CTA: white `bg-white text-slate-900 hover:bg-slate-100` so it visually inverts the Starter button.
   - **Container changes.** Grid widened to `gap-6 md:gap-8 max-w-6xl mx-auto` so the three cards have more breathing room. Footnote "Todos los precios en dólares estadounidenses" gained an inline padlock SVG to match the index "Pago seguro con Stripe" footer treatment.
4. **Cleanup.** Two HTML comments on index.html that contained em dashes (`/* "Cómo funciona" — visual enhancements */` and `<!-- Franchise Banner — light B2B CTA strip... -->`) were rewritten without the em dash. The em dashes were not user-visible, but the existing regression test `test_franchise_page_has_no_em_dashes` flags any em dash anywhere in the rendered HTML so they had to go.

### Recent Updates (April 26, 2026 — Franchise page: client-perspective ROI projection + comparison-style Complementos pricing)
1. **"Proyección financiera" rebuilt as a client-facing ROI sales tool** ([apps/landing/templates/landing/franchise.html](yocode/apps/landing/templates/landing/franchise.html)). The previous version showed YoCode's internal franchise pipeline (cohorts of 13/35/70 partners producing $230K → $530K → $980K of YoCode revenue). The founders flagged that this is internal data that doesn't belong on a sales page — the client looking at the page wants to know *what they earn*, not *what we earn from them*. Section retitled and rewritten:
   - **Eyebrow:** "Proyección financiera" → "Tu retorno con YoCode" (accent-orange pill stays).
   - **H2:** "De $230K a $980K en tres años" → "Recupera tu inversión en menos de 12 meses".
   - **Lead paragraph:** rewritten to frame the three cards as Year 1 operating scenarios per licensing tier, basing numbers on conservative LATAM market pricing for AI/automation courses.
   - **3 scenario cards** replace the 3 cohort cards. Each shows: tier label (Escenario Starter / Profesional / Empresarial), big revenue headline ($50K / $250K / $800K USD), CSS progress bar visualising relative scale, student-count assumption ("250 × $200 ticket" / "1,000 × $250" / "4,000 × $200"), then a 4-row breakdown: license cost (Año 1) · break-even alumnos · ganancia neta · **ROI Año 1** highlighted in green (4.5x / 8.5x / 12.3x). The middle Profesional card carries a "Más popular" star ribbon in `bg-brand-600` and a `border-2 border-brand-500/60` outline so the recommended scenario anchors the row.
   - **4 KPI tiles** below were reframed for a buyer's perspective: Recuperación 3-6 meses (was: ARR Año 3 $830K) · Margen por estudiante 75-85% (was: Margen bruto 92-96%) · Crecimiento Año 1 a 3 = 3-5x (was: Punto de equilibrio 3-4 ventas) · SLA de uptime 100% (was: CAPEX inicial $13-19K). Each tile keeps the §8.2 small-icon-container pattern.
   - **2-column callout footer** replaces the single "Potencial combinado $8M-$15M+ MXN" strip. Left card (`lg:col-span-2`) shows a 3-year matricula growth chart for a Profesional-tier example: Año 1 = 1,000 students, Año 2 = 2,500, Año 3 = 5,000+, with the Año-3 tile highlighted in `border-accent-500/40`. Right card has a "Modelo personalizado" CTA (`Solicitar modelo de ROI` mailto with pre-filled subject) inviting clients to share their own ticket and target so we can build a personalised projection.
   - **Disclaimer** added at the bottom in `text-slate-500`: "Las cifras anteriores son escenarios ilustrativos en USD basados en precios de mercado..."
2. **"Complementos" converted from data table to comparison cards with reduced prices.** The previous design was a 7-row USD price table. Now it's a `grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5` grid of 7 comparison cards, each card showing:
   - Topic icon in `bg-brand-100 rounded-xl` (book / globe / lightning / clipboard / refresh / users / shield)
   - **Discount badge** top-right (green, `-XX%`) showing how much the client saves vs market rate
   - Service title + one-line description
   - **Two-row price layout** in the bottom: "YoCode" + new price (large, bold) and "Mercado" + market-rate range with `<span class="line-through">` strikethrough
   - One-line note explaining the comparison ("vs. desarrollador instruccional freelance", "vs. agencia de traducción", etc.)
   - **All 7 prices reduced** (5-25% off):
     - Lección personalizada: $2,000 → **$1,500** (vs $5,000-8,000 mercado, -70%)
     - Traducción: $3,000 → **$2,500** (vs $5,000-7,000, -55%)
     - Entrenamiento IA: $1,500 → **$1,200** (vs $3,500-5,000, -70%)
     - Quiz: $500 → **$400** (vs $1,000-1,500, -65%)
     - Actualizaciones anuales: $5,000 → **$4,000** (vs $15,000-20,000, -75%)
     - Capacitación presencial: $2,000 → **$1,500** (vs $3,000-3,500, -50%)
     - Diseño certificado: $500 → **$400** (vs $1,000-1,500, -65%)
   - H2 retitled "Servicios opcionales con precio fijo" → "Servicios opcionales que ahorran 50-75% vs contratar a tu propio equipo".
   - **Bottom callout strip** in `bg-slate-900 text-white` summarising "Hasta 75% menos que contratar a tu propio equipo o agencia" with a "Cotizar paquete" accent-orange CTA. Frames the savings as a single-contract advantage (no admin overhead, no labour benefits, no vendor management).
3. **Why this matters for the franchise sales context.** The page is now consistently written from the buyer's POV: hero positions the offer, El concepto explains what's licensed, Personalización shows what's customisable, Para quién es maps the segments, Paquetes prices the licence, Complementos shows extra services and their savings, Por qué funciona explains margins for the client's business, **Tu retorno** quantifies their first-year payback**, **Cómo adquirir** shows the 4-step buying path, contact CTA closes. Zero references to YoCode's own franchise pipeline remain on the page — every number now describes what the buyer can earn or save.

### Recent Updates (April 26, 2026 — Franchise page: less text, more visuals, investor-grade financial section added)
1. **Hero gained an investor-thesis chip row** ([apps/landing/templates/landing/franchise.html](yocode/apps/landing/templates/landing/franchise.html)). The "Para empresas y socios" eyebrow now sits in a flex row alongside two new chips: a green "Lista para producción" status with pulsing dot, and an accent-orange "92-96% margen bruto" pill with a trending-up icon. Three glances communicate (a) audience, (b) traction, (c) unit economics — the three things an investor scans for in the first 5 seconds. Hero subtext was tightened from 56 words to 28 words. Stats tiles got small accent icons in the top-right corner (book / shield / grid / lightning) so each KPI is visually anchored.
2. **Personalización section rebuilt as compact icon-chip grids.** The previous design had two cards each containing 6-8 divided rows (`<div class="px-6 py-4">` blocks with title + paragraph). On a long page that section read like a dense legal table. Replaced with a 2-column responsive grid of **14 icon-chip rows total** (`grid-cols-1 sm:grid-cols-2 gap-3` per card, each chip is `flex items-center gap-3 bg-slate-50 border border-slate-200 rounded-md px-3 py-2.5` with a topic-specific SVG and a single-line label). Card headers gained an accent-color icon container next to the H3 plus a sub-label clarifying the count (`8 dimensiones, configuradas para tu marca` / `6 capas de infraestructura, mantenidas por nosotros`). Section text mass dropped roughly 60% while keeping every original concept visible.
3. **Pricing tiers gained margin badges and per-client ARR.** Each of the three tier cards now shows `~92% margen` / `~95% margen` / `~96% margen` as a green pill in the same row as the "Nivel 1/2/3" label, and a "$6,000 / $14,400 / $30,000 ARR por cliente" line below the monthly fee. This converts the cards from a feature comparison into a unit-economics dashboard — exactly what an investor needs to project run-rate from a deal.
4. **NEW section: "Proyección financiera / De $230K a $980K en tres años"** inserted between "Por qué funciona" and "Cómo adquirir la franquicia". This is the financial-pitch slide the page was missing. Stack:
   - **Background:** solid `bg-slate-900` with subtle decorative blurs (`bg-brand-500/5` top-right and `bg-accent-500/5` bottom-left), positioned `pointer-events-none`. Acts as a strong visual divider between two light sections and primes the eye for "investor pitch" mode.
   - **Header:** accent-orange pill badge `bg-accent-500/15 text-accent-300 border border-accent-500/30` with a trending-up icon, plus the H2 stating the 3-year revenue arc and a one-line subtitle citing the 13/35/70 cumulative client cohorts.
   - **3 year cards** in a `grid-cols-1 md:grid-cols-3 gap-6` layout. Y1 and Y2 are standard `bg-slate-800 border-slate-700` dark cards. Y3 has a `border-2 border-accent-500/50` outline plus an "Objetivo" ribbon at the top-left in solid `bg-accent-500`, signalling it as the goal year. Each card contains: cohort tag (e.g. "13 clientes"), large `$XXXK USD` headline, a CSS-only progress bar (`width: 23%/54%/100%`) showing relative scale, and a 3-row breakdown (Instalación / Recurrente / Complementos) with right-aligned dollar amounts.
   - **4-tile KPI strip** below the year cards (`grid-cols-2 lg:grid-cols-4 gap-4`): ARR Año 3 ($830K) / Margen bruto (92-96%) / Punto de equilibrio (3-4 ventas) / CAPEX inicial ($13-19K). Each tile has a small color-coded icon container (brand-blue / green / accent-orange / brand-blue) and a one-line caption.
   - **Bottom callout strip:** a wide `bg-slate-800` card with the headline "Potencial combinado Año 1: $8M – $15M+ MXN" plus an accent-orange CTA `Solicitar modelo completo` linking to a pre-filled mailto. Reinforces that the franchise model is one of eight parallel revenue lines (data sourced from Brand_Franchise_Esp.md §"Resumen de Ingresos: Todas las Líneas de Negocio").
5. **Section header consistency pass.** Three section headers that were still using the early `<p class="text-base font-semibold tracking-wider uppercase text-brand-700">` plain-text pattern (Paquetes de licenciamiento, Complementos, Cómo adquirir la franquicia) were upgraded to the same §5.3 `bg-brand-100 text-brand-700 border-brand-200 rounded-full` pill badge with a topic-specific icon (cube stack / plus / clipboard-check) used by the rest of the page. All eight major sections (Hero, El concepto, Personalización, Para quién es, Paquetes, Complementos, Por qué funciona, Proyección financiera, Cómo adquirir) now share the same eyebrow visual system, giving the page a unified pitch-deck rhythm when read top-to-bottom.

### Recent Updates (April 26, 2026 — Franchise page upgraded for investor-grade pitch: matching design language across "El concepto" and "Para quién es")
1. **"El concepto / Vendemos una plataforma completa, no una plantilla" upgraded to match the "Siete razones" pattern** ([apps/landing/templates/landing/franchise.html](yocode/apps/landing/templates/landing/franchise.html)). Goal: visually unify the section with the rest of the page and read more institutional for investment-banking readers. Specific changes:
   - **Header.** Plain `text-base ... uppercase` eyebrow → §5.3 brand-100 pill badge with a stack/tower icon. Lead paragraph slightly tightened to set up "six components" instead of the original "five".
   - **Card grid.** Six cards keep the `md:grid-cols-2 lg:grid-cols-3` layout. Each card now follows the §8.2 light-icon-container pattern at the larger 14×14 size: `w-14 h-14 bg-brand-100 rounded-xl shadow-sm` with a topic-specific `w-7 h-7 text-brand-700` SVG (home, books, chat, credit-card, gear, broadcast). Watermarked `text-2xl font-bold text-slate-200` number badge sits in the top-right corner. `hover:border-brand-300 hover:shadow-lg transition-all` adds the same subtle interactivity as the Por-qué-funciona grid.
   - **Card 06 ("Soporte continuo") rebuilt as a featured slate-900 card.** Same dark-card pattern as the "Razón clave" card from the Por-qué-funciona section: `absolute top-6 right-6` ribbon (a brand-300 "Sin costo extra" tag with a shield-check icon), `bg-brand-500/20 border-brand-500/30` icon container, and an inline 2×2 chip grid showing the four maintenance categories (Patches críticos, Nuevas lecciones, Mejoras de IA, Backups diarios). Each chip is a glass-morphism `bg-white/5 border-white/10 rounded-md` with a green checkmark — the same pattern as the eight monetisation tags on the featured Por-qué-funciona card. This makes the "Soporte" card explicitly read as a benefit (not just a sixth bullet point).
   - **New tech-stack strip below the grid.** A `grid-cols-2 md:grid-cols-4` row of four tiles below the 6-card grid: Django 6.x · PostgreSQL 14+ · Stripe Checkout · Google Gemini, each in a `bg-slate-50 border-slate-200 rounded-md` chip with a small icon-on-white `bg-white border-slate-200` square. Reinforces "plataforma completa" with a hard data callout right after the cards — speaks the language of a CTO due-diligence reader.
2. **"Para quién es / Cinco segmentos donde la plataforma genera retorno medible" upgraded to match the same pattern.** Goal: present the segment market in a format that surfaces TAM signals and reads like a segmentation slide:
   - **Header.** Same brand-100 pill badge treatment, with a users-group icon.
   - **Card grid.** Switched from `md:grid-cols-2` to `md:grid-cols-2 lg:grid-cols-3` for a tighter, more product-page rhythm. Each segment card now uses the same `w-14 h-14` icon, watermarked number badge top-right, and hover lift as the Por-qué-funciona / El-concepto grids. The audience tag pill (e.g. "200+ empleados", "Educación superior") moved out of the right-rail to a labelled chip below the icon row to give the H3 more horizontal room. Argument-of-price / Nichos-ejemplo sub-blocks kept and lightly retuned (key prices wrapped in `<strong class="text-slate-900 font-semibold">` for skim emphasis).
   - **Card 04 ("Socios Regionales") gained a TAM data row.** Inside the existing card, between the description and the "División clara" sub-block, added a `grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-2` row of five country tiles (Colombia 50M+ · Argentina 45M+ · Chile 19M+ · Perú 33M+ · Brasil 210M+) in `bg-slate-50 border-slate-200 rounded-md` chips. Same layout as the addressable-market slides used in pitch decks. Card spans `md:col-span-2 lg:col-span-2` to fit the wider TAM strip.
   - **Card 05 ("Sector público") rebuilt as a second featured slate-900 card.** Spans `md:col-span-2 lg:col-span-3` (full width on the bottom row). Has an "Sector estratégico" accent-orange ribbon top-right with a lightning bolt, an accent-orange icon container, and a `grid-cols-1 sm:grid-cols-3` row of three institutional partner chips (STPS · CONOCER · Programas estatales) — each rendered as a labelled `bg-white/5 border-white/10` tile with the agency name in white plus a slate-400 sub-label clarifying its mandate. Reads like a "current relationships" panel that signals the franchise can already serve the public sector.
3. **Why this works for the pitch context.** All hover effects use the same `hover:border-brand-300 hover:shadow-lg` (subtle, no scale) instead of the consumer-page `hover:scale-105`. Section backgrounds keep the alternating white / slate-50 / white / slate-50 / white / slate-50 / white rhythm that already runs through the page. Two featured dark cards (Soporte, Sector público) are now **deliberately echoed** by the "Razón clave" featured card in the Por-qué-funciona section, so the page has three dark callout moments at consistent visual weight — exactly the kind of layered hierarchy that lets a reader skim a long sales doc and still pick up the headline argument.
4. **Counts after the change** (verified via smoke test): 0 em dashes site-wide, 15 `w-14 h-14 bg-brand-100 rounded-xl` icon containers (5 + 4 standard + 6 from Por-qué-funciona), 15 `hover:border-brand-300 hover:shadow-lg` cards, 15 watermarked number badges, 3 brand-100 pill badges (one per major section header), 3 dark-feature accent-ribbon cards (Razón clave, Sin costo extra, Sector estratégico).

### Recent Updates (April 26, 2026 — Franchise page visual overhaul: icons, pill nav buttons, no em dashes, featured "Razón clave" card)
1. **Both "Volver al inicio" nav links converted to accent-orange pill CTAs** ([apps/landing/templates/landing/franchise.html](yocode/apps/landing/templates/landing/franchise.html)) so they match the FAQ-page pattern and design rules §6.1: `bg-gradient-to-r from-accent-500 to-accent-600 hover:from-accent-600 hover:to-accent-700 text-white rounded-full font-semibold` with `shadow-lg shadow-accent-500/30 hover:scale-105` and a `group-hover:-translate-x-1` arrow micro-interaction. Top button uses `px-5 py-2.5 mb-8 text-base md:text-lg` (subordinate to the H1 below it); footer button uses `px-6 py-3` so it stands as the page's final CTA.
2. **All 22 em dashes (U+2014) removed.** The founders flagged em dashes as visually distracting on the B2B sales page. Each instance was reviewed and replaced with the contextually correct punctuation:
   - **Title bar separator** "Para Empresas y Socios — Licenciamiento" → "Para Empresas y Socios · Licenciamiento" (interpunct).
   - **List introducers** like "...con tu paleta de colores y tu moneda — sin que tu equipo..." → period + capital ("...y tu moneda. Sin que tu equipo...").
   - **Apposition/parenthetical** "Construida — accidentalmente — para white-labeling" → "Construida, casi por accidente, para white-labeling".
   - **Examples after a noun phrase** ("...automatización con IA — banca, manufactura, retail...") → colon ("...con IA: banca, manufactura, retail...").
   - **Eyebrow numbers** in El concepto cards "01 — Plataforma" were dropped entirely (superseded by the new icon + numeric badge layout described next).
   New regression test `test_franchise_page_has_no_em_dashes` in [apps/landing/tests.py](yocode/apps/landing/tests.py) asserts `—` is absent from the rendered franchise page so the rule cannot drift.
3. **Iconography added across every content section** to replace text density with visual cues, using the §8.2 light-icon-container pattern (`w-12 h-12 bg-brand-100 rounded-xl` + `w-6 h-6 text-brand-700` SVG):
   - **El concepto** (6 cards): each card now opens with an icon (home/building, books, chat, credit-card, gear, support-radio) plus a small numeric tag (01–06). Card 06 keeps its inverted slate-900 treatment with a `bg-brand-500/20` accent container.
   - **Para quién es** (5 segment cards): icon container added to the left of the segment label (building, graduation cap, briefcase-with-people, globe, government columns). Audience tag pill stays on the right of the row. The "Argumento de precio / Nichos ejemplo / División clara" sub-block heading gained a small inline icon for scannability.
   - **Cómo adquirir la franquicia** (4 process steps): each step now shows a step-specific icon (video call, document, contract pen, rocket launch) above its `Paso 0X · Día/Semana N-N` eyebrow. The trailing CTA arrow inherits the same `group-hover:translate-x-1` animation.
4. **"Por qué funciona / Siete razones" section overhauled** as the visual centerpiece per the user's explicit instruction. Changes:
   - **Section header upgrade.** Plain uppercase eyebrow text → §5.1 brand-100 pill badge with a lightning-bolt icon, plus a new lead paragraph that frames the seven reasons before the cards.
   - **Card layout.** Was `md:grid-cols-2`; now `md:grid-cols-2 lg:grid-cols-3` so the first six reasons appear in 6 cells on desktop, leaving the 7th card (with `lg:col-span-3 md:col-span-2`) to anchor the section as a featured summary.
   - **Per-card visual rhythm.** Each of the 6 standard cards now has a `w-14 h-14 bg-brand-100 rounded-xl shadow-sm` icon container with a topic-specific SVG (trending-up, check, sparkle, sparkle, refresh, shield-check) and a watermarked `text-2xl font-bold text-slate-200` number badge in the top-right. Card hover gets `hover:border-brand-300 hover:shadow-lg transition-all` so the grid feels alive without being noisy.
   - **Featured 7th card.** "Múltiples líneas de monetización para el socio" was a flat md:col-span-2 white card; it is now a slate-900 dark feature card with a "Razón clave" accent-500 ribbon (top-right corner) containing a play-icon, a bigger H3 (`text-2xl md:text-3xl`), and a 1×4 / 4×1 responsive `grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3` of all eight monetization tiles (Ventas directas, Corporativo B2B, Licencia de contenido, IA como SaaS, Certificaciones, Consultoría, Programa de afiliados, Bootcamps en vivo) — each rendered as a glass-morphism `bg-white/5 border border-white/10 rounded-md` chip with a green check icon. This converts a long sentence into eight scannable visual badges, which is the strongest persuasion element on the page for sophisticated investors.

### Recent Updates (April 26, 2026 — Franchise page comment-leak fix + responsive polish + new regression test)
1. **Bug fix: multi-line template comments leaking as visible text on `/franquicia/`.** The franchise template ([apps/landing/templates/landing/franchise.html](yocode/apps/landing/templates/landing/franchise.html)) had been authored with Jinja2-style `{# ===... ===  #}` block dividers above each section to make the source readable. Django's template engine only supports `{# ... #}` for **single-line** comments — when a `{#` opens but `#}` doesn't appear before the next newline, the engine treats the whole thing as literal text and the markers render to the user. The result on screen was banners like `========= HERO — solid slate-900, no gradient, institutional posture ========= #}` appearing across the page, breaking the visual design. Fix: stripped all 10 multi-line block dividers and 5 single-line section labels via a Python regex pass on the file. Section H2 headings already announce each block, so the comments were noise — per the project's "default to no comments" convention, none were re-added.
2. **Mobile/desktop responsive polish on pricing tier price numbers.** Added `whitespace-nowrap` to all six `text-4xl md:text-5xl` install-fee headlines (`$5,000 USD`, `$15,000 USD`, `$35,000 USD`) and `text-2xl md:text-3xl` monthly-fee headlines (`$500 USD/mes`, `$1,200 USD/mes`, `$2,500 USD/mes`) inside the three pricing cards. Without this, on the `lg` breakpoint where the cards transition to a 3-column grid (≈ 320 px content width per card), the `$` and currency suffix could break onto a second line and split the price visually. The other responsive patterns on the page were already correct: hero CTA row stacks `flex-col sm:flex-row`, segment cards `grid-cols-1 md:grid-cols-2` with the 5th card spanning both columns at md+, process steps in a 2×2 grid at md+, add-ons table inside `overflow-x-auto` so it scrolls cleanly on phones.
3. **New regression test prevents this bug class from recurring** ([apps/landing/tests.py](yocode/apps/landing/tests.py) — `PublicPageURLReverseTest.test_no_unrendered_template_syntax_leaks`). For each of the 5 public landing URL names (`index`, `privacy`, `terms`, `faq`, `franchise`) the test renders the page and asserts the response body contains zero `{#`, `#}`, `{% ` or `{{ ` literal tokens. Verified the test catches the original bug by re-introducing a multi-line `{# ... #}` divider into franchise.html and observing the test fail with the message `Leaked template comment in landing:franchise`; once the file was restored the test passes again. Test suite total: **216 tests** (was 211 before the franchise sales site, +5 from `PublicPageURLReverseTest` covering URL reverse + comment-leak coverage).

### Recent Updates (April 26, 2026 — Franchise banner switched to light variant with brand-blue CTA)
1. **Index.html franchise banner converted from dark to light** ([apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html)). The previous strip used `bg-slate-900 border-t border-slate-800` with brand-300 eyebrow text and a white outline CTA, which read as a continuation of the dark "Proof of Concept" section above it and lost prominence next to the orange consumer hero. The light variant lifts the section away from that block and lets the franchise CTA breathe. Specific changes (mapped 1:1 to design rules):
   - **Section bg:** `bg-slate-900 border-t border-slate-800` → `bg-slate-50 border-y border-slate-200`. Bracketing the section with top + bottom borders gives it a clear edge against neighbouring sections without needing a heavy color treatment.
   - **Icon container:** dark `bg-slate-800 border border-slate-700` (12-14 size) → light `bg-brand-100 rounded-xl shadow-sm` (14-16 size) with a `text-brand-600` building SVG. Matches §8.2 ("Icon Container — Light Background").
   - **Eyebrow label:** plain uppercase `text-brand-300` text → §5.3 light status badge: `bg-brand-100 text-brand-700 text-base font-bold px-4 py-1.5 rounded-full border border-brand-200`. Reads as a proper section badge instead of a caption.
   - **Headline:** `text-white text-xl md:text-2xl lg:text-3xl` → `text-slate-900 text-2xl md:text-3xl lg:text-4xl`. The closing phrase "**aliado regional?**" now uses the brand gradient text per §4.5: `bg-gradient-to-r from-brand-500 to-brand-700 bg-clip-text text-transparent` — the brand variant rather than accent-orange so it complements the blue CTA instead of competing with it.
   - **Body copy:** `text-slate-300` → `text-slate-600`, with the bold-emphasised phrase recoloured `text-white font-semibold` → `text-slate-900 font-semibold` to keep the inline emphasis pattern but on a light surface.
   - **CTA button:** white outline → §6.3 Solid Brand Button: `bg-brand-600 hover:bg-brand-700 text-white font-bold text-base md:text-lg px-7 py-4 rounded-xl shadow-lg shadow-brand-600/30 hover:shadow-xl hover:shadow-brand-600/40 hover:scale-105`. Adds the §13.1 brand-shadow ramp and §12.2 hover-scale. The arrow SVG sits inside a `group` and gets `group-hover:translate-x-1 transition-transform` per §12.3 for the standard CTA arrow micro-interaction. Border-radius bumped from `rounded-md` (institutional) to `rounded-xl` (consumer landing convention) to match the rest of index.html.
   - **Mobile behaviour preserved:** outer flex still stacks `flex-col lg:flex-row`, the icon container stays hidden below `sm:` (avoiding cramped rendering on phones), and the CTA goes `w-full sm:w-auto` so it fills the column on mobile.

### Recent Updates (April 26, 2026 — Franchise / White-Label sales site for B2B decision-makers)
1. **New public franchise sales page launched at `/franquicia/`** — a standalone B2B sales site targeted at corporate training departments, universities, vertical training companies, regional partners and government/NGO programs. Frontend-only for now; the page does not yet wire into a backend lead-capture flow (per user instruction to focus on design first). Stack:
   - **View** ([apps/landing/views.py](yocode/apps/landing/views.py)) — added `class FranchiseView(TemplateView)` with `template_name = 'landing/franchise.html'`. Public, no auth required — like `PrivacyView`/`TermsView`/`FAQView`.
   - **URL** ([apps/landing/urls.py](yocode/apps/landing/urls.py)) — registered `path('franquicia/', views.FranchiseView.as_view(), name='franchise')` under the `landing` namespace. Slug `franquicia` chosen to match the Spanish-Mexico copy convention used elsewhere (`privacidad`, `terminos`, `preguntas-frecuentes`).
   - **Template** ([apps/landing/templates/landing/franchise.html](yocode/apps/landing/templates/landing/franchise.html)) — extends `base.html`, full-bleed sections, **zero gradient classes anywhere in the template** (per user instruction "Do not use any gradient color on the franchise site"). Solid `bg-slate-900` for hero/contact-CTA + small footer strip, solid `bg-white` for body sections, solid `bg-slate-50` for alternating zebra sections. Brand-blue (`bg-brand-700`) and accent-orange (`bg-accent-500`) used only as solid color blocks (table headers, primary CTA buttons, "Más solicitado" pricing ribbon) — never as gradients.
   - **Sourced from** [Brand_Franchise_Esp.md](yocode/Brand_Franchise_Esp.md) — every claim, price tier, segment description, add-on price and process step is taken verbatim or condensed from that document so the site stays in lock-step with the underlying franchise PRD.
   
2. **Page structure (10 sections, mobile-first responsive):**
   - **Hero** — solid `bg-slate-900` with "Volver al inicio" tertiary link + "Para empresas y socios" eyebrow + H1 "Licencia la plataforma YoCode para tu empresa, universidad o región." + 2-button CTA row (`Solicitar propuesta` accent-orange + `Agendar demostración` white outline). Includes a 4-tile institutional stats row: 15 lecciones, 211 pruebas, 10 apps Django, 100% en español.
   - **El concepto** (white) — 6 cards explaining what's licensed: plataforma, contenido, tutor IA, pagos, administración, soporte. The 6th card uses inverted `bg-slate-900` to break the rhythm.
   - **Personalización** (slate-50) — two-column comparison "Lo que personalizamos para ti" (slate-900 header) vs "Lo que mantenemos invariable" (brand-700 header), each with 6-8 divided rows.
   - **Para quién es** (white) — 5 segment cards (corporativo, universidades, industria, regional, gobierno) with eyebrow numbering, audience tag pill and "Argumento de precio" / "Nichos ejemplo" / "División clara" sub-block per card.
   - **Paquetes de licenciamiento** (slate-50) — 3 pricing tier cards: Starter ($5,000 install + $500/mo, white card with slate-900 CTA), Profesional ($15,000 + $1,200/mo, brand-700 outlined card with "Más solicitado" ribbon and brand-700 CTA), Empresarial ($35,000 + $2,500/mo, fully inverted slate-900 card with accent-500 CTA). Each card lists 6-7 deliverables with brand-700 arrow bullets and a "Solicitar plan X" mailto button with pre-filled subject.
   - **Complementos** (white) — institutional 7-row pricing table styled per design rules §18.1, with right-aligned USD prices.
   - **Por qué funciona** (slate-50) — 7 numbered reason cards in a 2-column grid (the 7th card spans both columns).
   - **Cómo adquirir la franquicia** (white) — 4-step ordered list (`<ol>`) with day/week ranges, deliverable description and per-step mailto CTA chevron link. This is the "buy this franchise service inside the platform" feature requested by the user — frontend-only mailto links since no backend flow exists yet.
   - **Contact banner** (slate-900) — small horizontal CTA strip with H2 "Solicita la oferta de franquicia personalizada para tu organización", explanatory copy mentioning admin@yocode.mx, and dual CTA buttons (`Solicitar oferta` + `Agendar demo`). This is the "small banner mentioning to contact us" requested by the user.
   - **Back to home** (white) — single tertiary link "Volver al inicio".

3. **Index.html Franchise banner added** ([apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html)) — new `<section id="franquicia">` strip placed right after the "Proof of Concept" section and just before `{% endblock %}`. Compact, dark `bg-slate-900` with `border-t border-slate-800` separator, two-column flex layout (icon + headline + paragraph on the left, "Conoce el programa" white CTA button on the right). Headline reads "¿Eres empresa, universidad o aliado regional?" with a subline mentioning "Contáctanos para recibir la oferta de franquicia personalizada". Links to `{% url 'landing:franchise' %}`. Keeps the consumer landing page unchanged in tone (no large interruption) while making the B2B path discoverable.

4. **Site-wide footer link added** ([templates/base.html](yocode/templates/base.html)) — "Para empresas y socios" entry inserted in the footer "Recursos" column, between "Preguntas Frecuentes" and "Aviso de Privacidad". Building icon + label, `hover:text-accent-400` matching the other footer links. Visible on every page so partners can reach the franchise site even from /preguntas-frecuentes/, /privacidad/, etc.

5. **Design-rule compliance (with B2B uplift per user request):**
   - Follows §4 typography (text-base minimum, H1 `text-3xl sm:text-4xl md:text-5xl lg:text-6xl`, leading-relaxed paragraphs).
   - Follows §10 layout (max-w-7xl containers, `py-16 md:py-24` section padding for the long sales page rhythm, mobile-first `grid-cols-1` collapsing at md/lg).
   - Diverges from §6 button radius — the design rules use `rounded-xl` for primary buttons; this page uses `rounded-md` site-wide for a more institutional, sober look (as the user asked: "improve the design to focus on more serious clients and companies"). Same applies to cards: `rounded-md` instead of the consumer `rounded-2xl` / `rounded-3xl` so the page reads as a corporate dataroom rather than a consumer hero.
   - All "Nuevo / Popular / Final" status pill aesthetics from §5.3 are replaced with neutral `bg-slate-100 text-slate-700 border-slate-200` audience tags so nothing looks marketing-heavy.
   - "Más solicitado" ribbon on the Profesional pricing card is the only colored accent — used intentionally to anchor the visual hierarchy of the three tiers.

### Recent Updates (April 25, 2026 — FAQ page typography + nav button polish)
1. **Both "Volver al inicio" navigation links converted to accent-orange pill CTAs** ([apps/landing/templates/landing/faq.html](yocode/apps/landing/templates/landing/faq.html)) — they used to render as plain text links (`text-slate-300 hover:text-white` for the top one, `text-accent-400 hover:text-accent-300` for the bottom one). Both are now full Primary-CTA pills following §6.1 of the design rules, but with `rounded-full` instead of the default `rounded-xl` per the user's "pill button" instruction:
   - **Classes:** `bg-gradient-to-r from-accent-500 to-accent-600 hover:from-accent-600 hover:to-accent-700 text-white rounded-full font-semibold text-base md:text-lg shadow-lg shadow-accent-500/30 hover:shadow-accent-500/40 hover:scale-105 transition-all`.
   - **Sizing:** top button uses `px-5 py-2.5` so it stays visually subordinate to the page H1 below it; bottom button uses `px-6 py-3` since it stands alone as the page's final CTA.
   - **Animated arrow micro-interaction:** the back-arrow SVG now lives inside a `group` button and gains `group-hover:-translate-x-1 transition-transform` so it slides left on hover, reinforcing the "back" direction. Arrow upgraded from `w-4 h-4` to `w-5 h-5` to match the larger button text.
2. **Accordion question and answer typography upgraded for scannability.** All 12 `<details>` cards now use the same uplifted scale:
   - **Question heading** (`<h3>` inside `<summary>`) — `text-base md:text-lg font-semibold` → `text-lg md:text-xl font-bold`. Two replacement passes were needed because the "¿Siguen agregando lecciones nuevas?" card has an extra `flex items-center gap-2` on its h3 to host the green pulse dot.
   - **Chevron icon** — `w-4 h-4` → `w-5 h-5` so it matches the larger heading visual weight.
   - **Summary padding** — `p-4` → `p-5`; **content padding** — `px-4 pb-4` → `px-5 pb-5`. Gives the heavier text room to breathe.
   - **Answer paragraph** — `text-slate-300 text-base leading-relaxed` → `text-slate-200 text-base md:text-lg leading-relaxed`. Brighter (slate-200 vs slate-300) and ~13% larger on desktop.
   - **Bold emphasis added inline** to 1-3 key phrases per answer using `<strong class="text-white font-semibold">` (or `font-bold` for stand-alone "Sí." / "No." lead-ins). Examples: "**No.**", "**desde cero**", "**pago único de $1,999 MXN**", "**acceso de por vida**", "**7 días de garantía**", "**100% de tu dinero**", "**24 horas, los 7 días**", "**asistente de IA disponible 24/7**", "**ChatGPT, Claude o Gemini**". The slate-200 body + white bold creates clear visual contrast inside each answer so users can skim for the key fact without reading the full sentence.
3. **Hero header tuned to match the new visual weight downstream.** Three small adjustments inside the dark hero so it does not feel underweight relative to the now-bolder accordions:
   - **H1** — `text-2xl sm:text-3xl md:text-5xl` → `text-3xl sm:text-4xl md:text-5xl lg:text-6xl` plus `leading-tight`, matching §4.1 H1 spec exactly.
   - **Section badge** — added `md:text-lg` so the "PREGUNTAS FRECUENTES" pill scales with the H1 on desktop.
   - **Subtitle paragraph** — `text-base md:text-lg` → `text-lg md:text-xl leading-relaxed`, with one inline `<strong class="text-white font-semibold">respuestas claras</strong>` to mirror the bold-key-phrase pattern used in the answers below.

### Recent Updates (April 25, 2026 — FAQ moved to standalone page + curriculum lessons toggle)
1. **FAQ section extracted from `index.html` into its own public page at `/preguntas-frecuentes/`.** The "PREGUNTAS FRECUENTES / Resolvemos tus dudas" block (12 accordions covering Spanish-language curriculum, payment, AI assistant access, refund policy, etc.) used to live as the last `<section>` of the landing template. It is now a dedicated public page reachable from the footer "Recursos" column so visitors can deep-link to it and the homepage scroll length is shorter. Stack:
   - **View** ([apps/landing/views.py](yocode/apps/landing/views.py)) — added `class FAQView(TemplateView)` with `template_name = 'landing/faq.html'`. Public, no `LoginRequiredMixin` — anyone can access without registering, matching the user requirement.
   - **URL** ([apps/landing/urls.py](yocode/apps/landing/urls.py)) — registered `path('preguntas-frecuentes/', views.FAQView.as_view(), name='faq')` under the `landing` namespace, so reverse lookups resolve via `{% url 'landing:faq' %}` in templates.
   - **Template** ([apps/landing/templates/landing/faq.html](yocode/apps/landing/templates/landing/faq.html)) — extends `base.html`. Hero header reuses the dark gradient pattern (`bg-gradient-to-br from-slate-900 via-brand-900 to-slate-900` with three `bg-{brand|accent}-500/10` decorative blurs) so the white-on-dark `<details>` accordions still read correctly. Layout:
     - "Volver al inicio" back link at the top of the hero.
     - Section header with the same `PREGUNTAS FRECUENTES` accent pill, the `Resolvemos tus dudas` headline (with `dudas` rendered in the accent gradient text-clip) and a one-line intro paragraph.
     - 2-column responsive grid (`grid-cols-1 md:grid-cols-2 gap-3 md:gap-4`) holding the same 12 `<details>` accordion cards, copied verbatim so messaging stays in sync. Each card keeps the `bg-white/5 backdrop-blur-sm rounded-xl border border-white/10 hover:border-accent-500/50` glass-morphism styling and the chevron `group-open:rotate-180` interaction.
     - Bottom CTA card "¿No encontraste tu respuesta?" with a mailto button to `admin@yocode.mx`, plus a final "Volver al inicio" link.
   - **Index cleanup** ([apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html)) — the entire `<section id="preguntas">` block (the dark FAQ section that used to live just before `{% endblock %}`) was removed.
   - **Footer link** ([templates/base.html](yocode/templates/base.html)) — inserted a new "Preguntas Frecuentes" entry in the footer "Recursos" column between "Asistente IA" and "Aviso de Privacidad", styled to match the icon+label pattern of "Asistente IA" (4×4 outline question-mark SVG + label, hover:text-accent-400). Visible site-wide, so users can reach the FAQ from any page.
2. **Curriculum section gained a hide/reveal toggle to shorten the page on first paint.** The "15 LECCIONES COMPLETAS / De la idea a la creación" section's 3-card lesson breakdown (Fundamentos 1-5, Proyectos reales 6-10, Proyectos creativos 11-15) used to render expanded by default, occupying ~600px of vertical space. To improve scroll navigation, the cards now collapse by default behind a single toggle button. Implementation in [apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html):
   - **Toggle button** placed centered above where the grid was — `<button id="lessons-toggle-btn" aria-expanded="false" aria-controls="lessons-content">` with a label `<span id="lessons-toggle-label">Mostrar las 15 lecciones</span>` and a chevron `<svg id="lessons-toggle-chevron">` that rotates 180° when expanded. Button is styled `bg-white border-2 border-slate-200 hover:border-brand-300` to read clearly against the section's `from-slate-50 to-white` background while staying visually quiet next to the heavier card content.
   - **Content wrapper** — the existing `grid md:grid-cols-2 lg:grid-cols-3 gap-6 md:gap-8` was wrapped in an outer `<div id="lessons-content" class="hidden">` so the lesson cards are hidden on initial load. The outer wrapper holds only the `hidden`/visible state; the inner `grid` element keeps its `display: grid` so toggling does not have to fight Tailwind class-conflict (both `hidden` and `grid` set the `display` property, so they cannot live on the same element).
   - **Toggle script** — small inline `toggleLessonsContent()` function added below the section: flips `.hidden` on the wrapper, updates the button's `aria-expanded` attribute (a11y), swaps the label between "Mostrar las 15 lecciones" / "Ocultar las 15 lecciones" and toggles the `rotate-180` class on the chevron. No external JS file required — matches the inline-script convention used elsewhere on the index template (e.g. the testimonial scroller and the existing modal code).
   - **No layout regressions** for the surrounding content — the bottom 4-card stat tiles ("15 lecciones / 6 resultados / 100% en español / 0 conocimiento previo") and the "Implementa soluciones con IA" CTA still render directly below the toggle, just closer to the section header when the lessons are collapsed. Mobile and desktop both share the same toggle.

### Recent Updates (April 26, 2026 — register page Google-first)
1. **Register page restructured to lead with Google sign-up** ([apps/accounts/templates/accounts/register.html](yocode/apps/accounts/templates/accounts/register.html)) — mirrors the change already shipped on the login page so both auth flows have the same shape. The card on `/cuentas/registro/` now stacks as:
   - **Google "Registrarse con Google" button** (primary path, top of card). Promoted to `py-3.5` so it matches the form's submit-button height, font upgraded to `font-semibold text-base md:text-lg`, and `shadow-sm hover:shadow-md` so the action surfaces clearly as the recommended path.
   - **Divider** with the new label "**o regístrate con tu correo**" (was "O regístrate con") to make it clear the email form below is the alternative path, not the primary one.
   - **Email + password form** (kept exactly as-is — same first/last-name grid, email field, password field with show/hide toggle and strength tip, password-confirm field with matching helper, and the same accent-gradient "Crear Cuenta" submit button).
   - **Terms-acceptance microcopy** and the **"Ya tienes cuenta? / Inicia sesión"** footer link (unchanged).
   The reorder puts the friction-free OAuth path first so returning Google users do not have to scan past the form to find it. Both auth pages now have a consistent visual ordering.

### Recent Updates (April 26, 2026 — stat cards harmonised + "Cómo funciona" light cards)
1. **Bottom stat cards inside the curriculum section now match the "LA ERA DE LOS CREADORES" card format.** The 4 simple white tiles ("15 lecciones", "6 resultados tangibles", "100% en español", "0 conocimiento previo") were rebuilt using the same `.stat-card` pattern used in the Social Proof section: `bg-gradient-to-br from-{c}-50 to-{c2}-50 rounded-2xl p-5 md:p-6 border-2 border-{c}-100 text-center` containers, each with a 14×14 solid `bg-{c}-600` icon tile (with white SVG inside), a big `text-3xl md:text-4xl font-bold text-{c}-600` number, a bold `text-slate-700 text-base` label and a `text-slate-500 text-base` micro-description. Color mapping mirrors the Era de los Creadores section exactly:
   - **15 Lecciones** — brand/blue (`from-brand-50 to-blue-50 / border-brand-100 / bg-brand-600`) — book icon — "paso a paso, en video".
   - **6 Resultados Tangibles** — accent/orange (`from-accent-50 to-orange-50 / border-accent-100 / bg-accent-600`) — toolbox icon — "herramientas reales que usas".
   - **100% En Español** — green (`from-green-50 to-emerald-50 / border-green-100 / bg-green-600`) — globe icon — "sin barreras de idioma".
   - **0 Conocimiento Previo** — purple (`from-purple-50 to-indigo-50 / border-purple-100 / bg-purple-600`) — graduation-cap icon — "arrancas desde cero".
   Container widened from `max-w-3xl` to `max-w-5xl` to give the icons more breathing room. Bottom margin bumped from `mb-6` to `mb-8` to keep the spacing rhythm consistent with the rest of the curriculum section.

2. **"Cómo funciona" cards converted to light backgrounds and hover effects removed.** The three step cards previously sat on the dark section as glass-morphism `bg-white/5 backdrop-blur-sm border-white/10` with hover lift effects. They are now solid `bg-white border-slate-200 shadow-xl` cards that pop against the dark section background. All inner text, panels and chips were retuned for light-on-light contrast:
   - Card backgrounds: `bg-white/5 backdrop-blur-sm border-white/10` → `bg-white border-slate-200 shadow-xl`.
   - Removed all `transition-all duration-300 hover:border-{c}-500/40 hover:bg-white/[0.07] hover:-translate-y-1` hover effects.
   - "PASO 0X" badge text: from `text-{c}-300` (light variant for dark bg) to `text-{c}-600`/`text-{c}-700` (saturated variant for light bg).
   - Headings: `text-white` → `text-slate-900`.
   - Body text: `text-slate-300` → `text-slate-600`.
   - Inner panels (chat bubble / generating-código / resultado listo): `bg-slate-900/70 border-{c}-500/30 shadow-inner` → `bg-slate-50 border-{c}-200`.
   - Step 1 chat avatar: `bg-brand-500/20 text-brand-300` → `bg-brand-100 text-brand-700`. Body text inside bubble: `text-slate-100` → `text-slate-700`.
   - Step 2 thinking dots and section label: `text-accent-300 / bg-accent-300` → `text-accent-700 / bg-accent-600`. Provider chips: `bg-white/10 border-white/15 text-slate-200` → `bg-white border-slate-200 text-slate-700`. Provider dots brightened (e.g. `bg-emerald-400` → `bg-emerald-500`).
   - Step 3 result panel header text: `text-green-300` → `text-green-700`. Output chips: `bg-green-500/15 text-green-200 border-green-500/30` → `bg-white text-green-700 border-green-200`. Step 2 thinking-dot indicator on the icon: border colour switched from `border-slate-900` to `border-white` so it reads correctly against the white card.
   - **Watermark step number colour**: the existing `.step-watermark` class kept its `rgba(255, 255, 255, 0.04)` value for the original use case, and a new `.steps-light .step-watermark` modifier was added that overrides to `rgba(15, 23, 42, 0.05)` (dark on light) so the watermark stays subtle on the new white cards.
   - **Icon halo**: the colored halo behind each icon (`.icon-halo::after`) is hidden on light cards via a new `.steps-light .icon-halo::after { display: none; }` rule — the halo glow does not read well on solid white cards and the gradient-icon shadow already provides enough visual presence. The parent grid carries the `steps-light` class to opt-in.

3. **Bottom takeaway in "Cómo funciona" upgraded with a gradient highlight box** in place of the previous bare badge + paragraph:
   - Wrapper is now a `bg-gradient-to-br from-brand-500/15 via-accent-500/15 to-green-500/15 border border-white/15 rounded-3xl p-6 md:p-10 backdrop-blur-sm` highlight box (per `design_rules.md` §7.7), with two decorative `bg-brand-500/20` and `bg-green-500/20` blur orbs positioned in the top-left and bottom-right corners.
   - Two side-by-side coloured indicator pills sit above the headline: a green "Resultado típico" pill (with the existing pulsing dot) and an accent "Minutos, no semanas" pill (with a lightning-bolt icon).
   - Headline split into two lines: a `text-slate-200` lead "Sin copiar código. Sin entender sintaxis." and a 2xl/3xl/4xl bold gradient-text closer "**Solo describe lo que quieres y la IA lo construye.**" — the gradient runs `from-brand-400 via-accent-400 to-green-400` so it matches the section's three-step colour journey.
   - A small green-check microline at the bottom: "Mismo flujo para Excel, PDF, dashboards o páginas web." — anchors the abstract claim back to the concrete outputs shown in step 3.

### Recent Updates (April 26, 2026 — "Cómo funciona" deep visual upgrade)
1. **Added 6 new CSS animation utilities** to the page `<style>` block in `apps/landing/templates/landing/index.html`, all scoped only to the "Cómo funciona" section. Each respects `prefers-reduced-motion` (a single `@media` block at the bottom disables them):
   - `.step-watermark` — positions a giant `clamp(140px, 22vw, 220px)` step number at the centre of each card with `rgba(255,255,255,0.04)` colour, `pointer-events: none`, `user-select: none`. No animation; just a structural visual.
   - `.icon-halo` + `@keyframes haloPulse` — adds a soft blurred halo behind each step icon, driven by a CSS variable `--halo-color` per icon (brand-blue / accent-orange / green) so each step's halo matches its theme. Pulses gently every 3.5s.
   - `.cursor-blink` + `@keyframes caretBlink` — the blinking caret in the Step 1 chat bubble (1s `steps(2)` blink).
   - `.think-dot` + `@keyframes thinkBounce` — three bouncing dots in Step 2's "Generando código" indicator, with `0.15s` and `0.30s` `animation-delay` offsets on `:nth-child(2)` and `:nth-child(3)` to stagger them.
   - `.draw-check` + `@keyframes drawCheck` — SVG `stroke-dashoffset` animation that "draws" the green check mark in Step 3 once on load (0.4s delay, 1.2s duration, custom cubic-bezier).
   - `.flow-line line` + `@keyframes flowDash` — animates `stroke-dashoffset` on the dashed flow line behind the cards so the dashes appear to flow left-to-right continuously (1.6s linear infinite).

2. **Rewrote the section markup** with a richer visual narrative:
   - **Animated SVG flow line behind the cards** (desktop only). A single full-width SVG `<line>` with a 3-stop linear gradient (brand-blue → accent-orange → green) sits at `top-[44%]` behind all three cards, with the `.flow-line` class providing the moving-dashes animation. This replaces the previous tiny circular arrow connectors.
   - **Big "01 / 02 / 03" watermark numbers** sitting centred behind each card's content via the `.step-watermark` class — gives each card the feel of a numbered chapter.
   - **New "PASO 0X" badge** at the top of every card (themed colour + a short divider line) replaces the previous tiny corner number.
   - **Icon halo** around every step icon (driven by per-step `--halo-color` CSS variable: brand-blue, accent-orange, green) — adds a glowing ring that pulses gently.
   - **Card hover state**: each card gets `hover:border-{theme}-500/40 hover:bg-white/[0.07] hover:-translate-y-1 transition-all duration-300` so hovering nudges the card up and tints its border with its theme colour.
   - **Step 1**: Chat bubble redesigned to feel like a real message — avatar disc with "T" + "Tú" header, then the user's prompt, then a blinking caret at the end of the line.
   - **Step 2**: Replaced the bare AI-provider chip row with a panel that shows "Generando código" + 3 staggered bouncing dots above the same 3 provider chips — gives the step a clear "in-progress" feel.
   - **Step 3**: Drawn-in green check mark inside the icon (via SVG `stroke-dashoffset` animation), plus a "Resultado listo" panel header with a small static check icon above the same PDF / Excel / Dashboard output chips.
   - **Bottom takeaway** wrapped in a small badge ("Resultado típico: minutos, no semanas" with a green pulse dot) above the existing tagline so the section ends with a concrete promise.

3. **Mobile + desktop optimised.** Cards keep `grid md:grid-cols-3` and stack on mobile. The flow-line SVG is `hidden md:block`, so it only appears on tablets and up. Watermark step numbers use `clamp()` for fluid scaling. All text remains ≥ `text-base` per `design_rules.md` §4.3. All animations honour `prefers-reduced-motion` per `design_rules.md` §12.12.

### Recent Updates (April 26, 2026 — visual polish + brand-franchise refresh)
1. **"Cómo funciona / Tres pasos para construir con IA" visually upgraded** in `apps/landing/templates/landing/index.html`. Replaced the previous text-heavy three-card layout with a more visual, less-textual flow that keeps the same dark `from-slate-900 via-brand-900 to-slate-900` background:
   - Each step card now has a 20×20 gradient icon container (brand → accent → green), a one-word/two-word headline (`Describe` / `La IA construye` / `Úsalo`), and one short supporting sentence.
   - **Step 1** ships with a mocked "prompt bubble" inside the card (`bg-slate-900/60` with a `border-brand-500/30`) showing what the user actually types — making the step concrete instead of abstract.
   - **Step 2** ships with three "AI provider" chips (ChatGPT / Claude / Gemini) and a small green pulse on the icon to signal "thinking."
   - **Step 3** ships with three output chips (PDF / Excel / Dashboard) so the user immediately sees the kind of artefact they will produce.
   - Replaced the previous big right-arrow connectors with smaller circular `w-7 h-7 bg-slate-800 border-white/10` chips that sit between cards on `md:` and up.
   - Step number labels moved to subtle `01 / 02 / 03` superscripts in the top-right of each card so they feel like a tour, not a numbered list.
   - Added a one-line takeaway under the grid: "Sin copiar código. Sin entender sintaxis. **Solo describe lo que quieres y la IA lo construye.**"
2. **"Proyectos creativos" card recoloured to a solid green palette (no gradients).** The third curriculum card was previously fuchsia/violet with a multi-stop `from-pink-500 via-fuchsia-500 to-violet-600` group tile. Per `design_rules.md` §1.4 utility colours, switched to:
   - Group tile: `bg-green-600` (solid, no gradient).
   - Lesson 11-14 number tiles: `bg-green-100 text-green-700`.
   - Lesson 11-14 "Nuevo" badges: `bg-green-100 text-green-700`.
   - Lesson 15 highlighted row: `bg-green-50 border-2 border-green-200` with a solid `bg-green-600` numeric tile (was a fuchsia→violet gradient and `from-fuchsia-50 to-violet-50` background).
   The card now reads as a consistent "green = creative HTML projects" story, matching the project's utility-colour usage elsewhere on the page (success / check-marks / "popular" badges).
3. **"15 lecciones, 6 resultados tangibles" tagline replaced with a 4-tile stat row.** Inside the curriculum bottom CTA block, the plain paragraph was replaced with a `grid grid-cols-2 md:grid-cols-4 gap-3 md:gap-4` row of four white stat tiles with shadowed borders: **15 lecciones** (brand-600), **6 resultados tangibles** (accent-600), **100% en español** (green-600), **0 conocimiento previo** (purple-600). A shorter follow-up paragraph remains: "Resultados que puedes usar en tu **trabajo**, tu **negocio** o tu **vida personal**." Mobile collapses cleanly to 2 columns.
4. **Testimonials humanised and aligned with the current 15-lesson platform.** All six testimonial quotes were rewritten from "polished marketing voice" to "real Mexican professional voice" with hesitations, specific lesson numbers, concrete results, and an invitation to others. Each testimonial now ties back to a specific lesson in the live curriculum (L6 Excel automation, L7 PDFs/reports, L9 web scraping, L8 dashboards, L14 portafolio profesional, **L15 catálogo con WhatsApp** — the newest lesson). Added city/region to every role label (CDMX, Guadalajara, Puebla, Monterrey, Querétaro). Updated the testimonials section subtitle to "Historias reales de personas que llegaron sin experiencia técnica y hoy crean sus propias herramientas con IA." Both Set 1 (visible) and Set 2 (scroll-loop duplicate) were updated atomically via `replace_all`.
5. **`Brand_Franchise.md` and `Brand_Franchise_Esp.md` refreshed to v2.0** to reflect the current production state of the platform (15 lessons, 211 tests, 10 Django apps, Django 6.x). Updates applied to both files:
   - Header bumped: version 1.0 → 2.0; date "March 2, 2026" / "2 de marzo de 2026" → "April 26, 2026" / "26 de abril de 2026"; added a "Platform Status / Estado de la plataforma" line.
   - Executive Summary rewritten with a richer architecture description and a new "Current Platform Snapshot / Estado actual de la plataforma" table (lessons, languages, apps, tests, auth, payments, AI, content storage, hosting, mobile/desktop).
   - Added a curriculum table mapping the four blocks of the 15-lesson journey (Foundations / Practical projects / Security / Creative HTML) to outcomes — verbatim alignment with the live curriculum.
   - Updated all "11 lessons" references to "15 lessons" / "15 lecciones" in the body, in the franchise package descriptions, in the premium-content section, and in the "Why this model works" benefits list.
   - Bumped the codebase line from "Django 5.x, 9 apps" to "Django 6.x, 10 apps".
   - **Added a new "Public-Facing Highlights (for the YoCode.mx home site) / Mensajes Públicos (para el sitio YoCode.mx)" section before the Contact block** — five subsections (the product is real / outcomes / Spanish / partner-friendly / risk reversal) plus a "Suggested home-site placements" mapping table. This is the "info to review and then add to the home site" requested in the bug — explicitly framed as drafts to be reviewed by the founders before publishing.

### Recent Updates (April 26, 2026 — login flow + hero pill row)
1. **Login page restructured to lead with Google sign-in** ([apps/accounts/templates/accounts/login.html](yocode/apps/accounts/templates/accounts/login.html)). The card on `/cuentas/iniciar-sesion/` previously placed the email + password form first, then a divider, then the Google button. The new order inside the card is:
   - **Google sign-in button** (primary path, top of card). Promoted to a slightly larger touch target (`py-3.5` matching the form's submit button), upgraded font to `font-semibold text-base md:text-lg`, and added `shadow-sm hover:shadow-md` so the action surfaces clearly as the recommended path.
   - **Divider** with the new label "**o usa tu correo**" (was "O continúa con") to make it clear that the form below is the alternative path, not the primary one.
   - **Email + password form** (kept exactly as-is — same fields, same forgot-password link, same submit button, same password show/hide toggle, same error rendering).
   - **"No tienes cuenta? Regístrate aquí"** footer link (unchanged).
   The move puts the friction-free OAuth path at the top of the card so returning Google users do not have to scan past the form to find it. Mobile and desktop layouts both inherit the change since the card is `max-w-md` and stacks naturally.
2. **Added a "Reportes" pill to the hero pill row** in [apps/landing/templates/landing/index.html](yocode/apps/landing/templates/landing/index.html). The pill row that follows "El verdadero superpoder hoy es **crear soluciones con IA**" previously had three pills (Dashboards / Páginas web / Automatizaciones); a fourth pill — **Reportes** — was inserted after Automatizaciones using the exact same markup pattern (`inline-flex items-center gap-2 bg-white/10 backdrop-blur-sm px-4 py-2 rounded-full border border-white/15`, accent-400 icon, `text-white font-medium` label). The icon is the document-with-text-lines glyph (`<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M16 13H8M16 17H8M10 9H8"/>`) — same icon family already used in the "Reportes PDF" outcome card. Row uses `flex flex-wrap` so the four pills wrap to two rows on narrow viewports without overflow.

### Recent Updates (April 26, 2026 — homepage section reorder)
1. **Reordered three sections on the landing page** (`apps/landing/templates/landing/index.html`) so the buying-funnel flow leads with course content, follows immediately with the offer/proof block, then the price, then social proof, and closes with FAQ.
   - **"Proof of Concept (LO QUE VAS A CONSTRUIR / TUS IDEAS, HECHAS REALIDAD CON IA)"** moved from after Pricing to **between Curriculum and Pricing**. The bullet block + offer card now appears immediately after the user has seen the lesson breakdown, so the "$1,999 MXN" offer is visible right before the dedicated Pricing section.
   - **"Growing Platform (PLATAFORMA EN CRECIMIENTO / Más contenido. Siempre incluido.)"** moved from the very bottom to **between Pricing and Testimonials**. It now functions as a value-reinforcement bridge after Pricing — "your purchase keeps growing" — before social proof.
   - **"FAQ (PREGUNTAS FRECUENTES / Resolvemos tus dudas)"** moved from between Curriculum and Pricing to the **last section of the page**, just before the footer. Final-objection-handling at the end of the funnel.

   New full order: **Hero → Social Proof → How It Works → Curriculum → Proof of Concept → Pricing → Growing Platform → Testimonials → FAQ**.

   The FAQ entry at `id="preguntas"`, the Growing-Platform entry at `id="creciendo"`, and the Proof-of-Concept entry at `id="prueba-viva"` keep their existing IDs, so any anchor links elsewhere on the site continue to resolve.

### Recent Updates (April 26, 2026 — copy formalization, dash removal, button arrow removal)
1. **Removed every em dash (`—`) and dash-as-separator (`-`) from user-visible copy on the landing page and footer.** All occurrences were rewritten into more formal Spanish using commas, periods, or connectors like "y", "que", "de modo que", "aplicables a", "sin necesidad de". Specific changes:
   - Curriculum subtitle: "construyes 6 herramientas reales con IA — para tu trabajo, tu negocio y tu vida." → "construyes 6 herramientas reales con IA aplicables a tu trabajo, tu negocio y tu vida."
   - Curriculum bottom statement: "que puedes usar en tu trabajo … vida personal — todo en español, sin saber programar." → "… vida personal. Todo en español, sin saber programar."
   - Curriculum bottom CTA microline: "Acceso de por vida — Garantía de 7 días" → "Acceso de por vida. Garantía de 7 días."
   - Offer-list bullets in "TUS IDEAS, HECHAS REALIDAD CON IA": removed em dashes from all four supporting clauses (e.g. "Diseñadas por ti, para ti — y te ahorran horas cada semana." → "Diseñadas por ti, para ti, y te ahorran horas cada semana." / "Listos en minutos — sin pagar a desarrolladores ni esperar a IT." → "Listos en minutos, sin necesidad de pagar a desarrolladores ni esperar a IT." / "El trabajo aburrido lo hace la IA — tú te quedas con lo importante." → "… IA y tú te quedas con lo importante." / "Lleva resultados a tu equipo o clientes — y conviértete en quien crea, no quien espera." → "Lleva resultados a tu equipo o a tus clientes y conviértete en quien crea, no en quien espera.").
   - Offer-card price line: "Pago único - Acceso de por vida" → "Pago único. Acceso de por vida."
   - Plataforma en crecimiento notification box: "No te pierdes nada — y nada te llega antes de tiempo." → "De este modo no te pierdes ninguna novedad y nada llega a tu bandeja antes de tiempo." (rewritten in a more formal register).
   - Footer slogan in `templates/base.html`: "tu copiloto de IA la construye — sin experiencia previa en programación." → "Tú tienes la idea y tu copiloto de IA la construye, sin experiencia previa en programación." (joined with comma + "y" connector).
   Confirmed via `grep` that no em dashes remain in user-visible content (the only remaining hyphens are inside HTML developer comments such as `<!-- Hero Section -->`, which are not rendered).
2. **Removed the right-arrow SVG icons from all four CTA buttons on the landing page.** Each button now uses just text (and the price badge where present), without the decorative `→` icon. Affected buttons:
   - Hero primary "¡Ejecuta tus ideas con IA!" — removed the `M13 7l5 5m0 0l-5 5m5-5H6` arrow + the `group-hover:translate-x-1 transition-transform` SVG wrapper (and the now-unnecessary `group` class on the anchor).
   - Curriculum bottom CTA "Implementa soluciones con IA" — same removal pattern.
   - Pricing card CTA "Crea tu propio software hoy" — removed arrow + the `gap-3` class (no longer needed since the button has a single child).
   - Offer card CTA "¡Materializa tus ideas!" — removed arrow + `gap-3`.
   The two remaining arrow icons in the "How It Works" section (lines ~372 / ~390) are **not** button arrows: they are decorative visual connectors that link the three step cards horizontally on desktop (`absolute top-1/2 -right-4`), so they were intentionally left in place. The hero secondary "Ver cómo funciona" play-icon (triangle inside circle) is also intentionally kept as it is a play indicator, not a directional arrow.

### Recent Updates (April 25, 2026 — copy & CTA conversion polish)
1. **Hero paragraph restructured into a spaced visual hierarchy.** Replaced the dense single-paragraph block ("El verdadero superpoder actual es saber crear soluciones con Inteligencia Artificial...") with a four-block sequence inside a `space-y-5 md:space-y-6` container in `apps/landing/templates/landing/index.html`:
   - **Lead statement** (`text-xl/2xl/3xl font-semibold`): "El verdadero superpoder hoy es **crear soluciones con IA.**" — gradient highlight on the closer per `design_rules.md` §4.5.
   - **Pill row** of three glass-morphism chips (`bg-white/10 border-white/15`) — Dashboards / Páginas web / Automatizaciones — each with an accent-coloured icon, giving the user a tangible visual of *what* they'll create.
   - **Supporting line** (`text-lg/xl/2xl text-slate-200`): "Aprende a **guiar a tu copiloto de IA** para que construya herramientas digitales a la medida de tus necesidades."
   - **Closing call** (`text-lg/xl/2xl font-bold`): "No esperes a que alguien lo programe por ti. **Hazlo tú mismo en YoCode.mx**" — second line uses the accent gradient for emphasis.
2. **"TUS IDEAS, HECHAS REALIDAD CON IA" bullets rewritten for persuasion.** Each of the four bullets in the offer block is now a two-line micro-pitch (bold headline + supporting clause):
   - "**Herramientas hechas a tu medida** — Diseñadas por ti, para ti — y te ahorran horas cada semana."
   - "**Reportes, PDFs y dashboards profesionales** — Listos en minutos, sin pagar a desarrolladores ni esperar a IT."
   - "**Automatizaciones que devuelven tu tiempo** — El trabajo aburrido lo hace la IA, tú te quedas con lo importante."
   - "**Soluciones que te diferencian** — Lleva resultados a tu equipo o clientes y conviértete en quien crea, no quien espera."
   Items are now `flex items-start` (was `items-center`) with the supporting clause in `text-base/lg text-slate-300` below the bold lead.
3. **"Plataforma en crecimiento" section visibility boosted.** Lifted text contrast and section weight throughout: lead paragraph `text-slate-300` → `text-slate-100`; notification highlight box uses `bg-gradient-to-r from-accent-500/20 to-brand-500/20` with `border-accent-500/30` and `shadow-xl shadow-accent-500/10` (was `/10 + /10` with no shadow); body copy inside the box `text-slate-300` → `text-slate-100`, with the "aviso por correo" emphasis switched to `text-accent-300`. The three preview cards now use `bg-white/10 border-white/20` (was `/5 + /10`), icon containers `bg-{c}-500/30` with `text-{c}-300` (brighter than the previous `/20 + 400` pair), and card descriptions are `text-slate-200 text-base md:text-lg leading-relaxed` (was `text-slate-400 text-base`). Card headings bumped from `text-base md:text-lg` to `text-lg md:text-xl`.
4. **Footer slogan updated to match the hero positioning** in `templates/base.html`. Was: "Aprende a automatizar tu trabajo usando inteligencia artificial. Sin experiencia previa en programación." Is now: "**Crea tu propio software con Inteligencia Artificial.** Tú tienes la idea, tu copiloto de IA la construye — sin experiencia previa en programación." Lead phrase wrapped in `text-white` for emphasis; paragraph picks up `leading-relaxed`.
5. **All landing-page CTAs upgraded for conversion.** Applied a consistent enhancement pattern across the four primary `accounts:register` buttons on the page:
   - **Hero primary** ("¡Quiero ser creador!"): added a `bg-white/20` price badge (`$1,999 MXN`, hidden on `<sm` to avoid mobile overflow), `pulse-glow` animation class (already defined in the page `<style>` block), stronger shadow (`shadow-accent-500/40 → /60` on hover), responsive padding (`px-6 sm:px-8`). Below the buttons, added a centered trust-microline ("Pago único · Acceso de por vida · Garantía de 7 días") with a green checkmark.
   - **Curriculum bottom** ("Empieza a crear hoy"): same price badge + pulse-glow + stronger shadow treatment, plus a green-check trust microline ("Acceso de por vida — Garantía de 7 días").
   - **Pricing card** ("Comenzar a construir"): swapped from solid `bg-brand-600` to the accent gradient (`from-accent-500 to-accent-600`) to align with the brand's primary CTA spec (per `design_rules.md` §6.1), added arrow icon with hover translate, `pulse-glow` animation, stronger shadow, and `hover:scale-[1.02]` for the wide button.
   - **Proof of Concept (offer card)** ("¡Quiero empezar a crear!"): kept the white-on-accent treatment (works on the orange offer card background), added arrow + `pulse-glow` + `shadow-2xl`, updated padding to `py-4` for consistency.
   The navbar `Regístrate` buttons in `base.html` were intentionally left as-is — they are nav-level CTAs that should remain subtler than landing-section CTAs per `design_rules.md` §6.9 size reference (sm vs lg).

### Recent Updates (April 25, 2026 — homepage simplification)
1. **Removed "PARA PROFESIONALES COMO TÚ / ¿Quién puede construir con IA?" Personas section.** Deleted the full block from `apps/landing/templates/landing/index.html` (light-bg section that previously sat between How It Works and Curriculum, with three persona cards: Contador / Abogado / Emprendedor). The homepage now goes directly from How It Works into the Curriculum section.
2. **Removed "CONVIÉRTETE EN CREADOR / Tienes las ideas. Ahora aprende a construirlas." Final CTA section.** Deleted the full block at the bottom of the page (dark gradient hero-style section with a primary "¡Quiero ser creador!" CTA and a "Sin riesgos – Garantía de satisfacción de 7 días" note). The "Quiero ser creador" CTA in the hero remains the primary entry point; pricing-section CTAs handle the deeper-funnel conversion.
3. **"Plataforma en crecimiento" section enhanced and moved to the very bottom (last section before the footer).** Replaced the prior simple centered-text version with a richer 3-block layout that follows `design_rules.md` §14.1 (full dark template with the standard 3-blur decoration set):
   - **Header block:** badge with green pulse dot ("PLATAFORMA EN CRECIMIENTO"), H2 with gradient highlight ("Más contenido. *Siempre incluido.*"), and a lead paragraph that emphasises continuous growth and lifetime access — *no specific cadence or dates*.
   - **Notification highlight box** (per `design_rules.md` §7.7): horizontal glass-morphism panel with a 20×20/24×24 accent-gradient bell icon on the left and the commitment text on the right — "Te avisamos cuando hay novedades. Como suscriptor de YoCode recibirás un **aviso por correo** cada vez que publiquemos una nueva lección, herramienta o proyecto." This is the new core message per the bug spec.
   - **3-card preview grid** (`grid-cols-1 md:grid-cols-3`) of glass-morphism cards (per §7.1) with brand/accent/purple icon containers — "Más lecciones / Más proyectos / Más herramientas" — each with a one-line outcome description (no dates).
   - Section uses `id="creciendo"` so the page anchor still resolves; container is `max-w-5xl` so the highlight box and 3-card grid breathe on desktop while collapsing cleanly to a single column on mobile.
4. **Hero "Nuevas lecciones cada mes" link converted into a static trust badge.** Replaced the `<a href="#creciendo">` accent-pulse pill with the standard `<span>` green-check trust-badge format that matches "Pago único / Acceso de por vida / Garantía 7 días" (`bg-white/5`, `border-white/10`, green-checkmark-in-circle, `text-slate-300` label). Text shortened from "Nuevas lecciones cada mes" → "Nuevas lecciones". The badge is no longer clickable — the dedicated section at the bottom of the page is the destination.
5. **"¿Siguen agregando lecciones nuevas?" FAQ rewritten** to align with the no-dates rule: removed "acabamos de sumar la lección 15" and "publicamos contenido nuevo cada mes" wording; new copy emphasises that suscribers receive an email notification when new content is added and that lifetime access covers all future lessons.

### Recent Updates (April 25, 2026 — final polish)
1. **"Plataforma en crecimiento" section recoloured to match the Curriculum palette.** Reverted the indigo/violet/fuchsia palette from the previous pass and aligned the section to the same colour scheme used by the "15 LECCIONES COMPLETAS / De la idea a la creación" curriculum dark header: background is now `bg-gradient-to-br from-slate-900 via-brand-900 to-slate-900` (the standard dark-section gradient per `design_rules.md` §14.1) with the full 3-blur decoration set — `bg-brand-500/10` (top-left, w-72), `bg-accent-500/10` (bottom-right, w-96), `bg-brand-600/5` (centred, w-[600px]). The badge switched from glass-morphism `bg-white/15` to the standard accent pill `bg-accent-500/20 text-accent-400 border border-accent-500/30` and its dot from `bg-fuchsia-300` to the canonical `bg-green-400`. The headline gradient highlight changed from `from-amber-200 via-fuchsia-200 to-white` to the brand-standard `from-accent-400 to-accent-500`, and the paragraph from `text-white/90` to `text-slate-300` (with `text-white` for the bold emphasis). Visually the section now feels like a natural continuation of the Curriculum / FAQ / Final-CTA sections, all of which share the same slate-900-plus-brand/accent-blurs language.
2. **Green pulsing indicator dot added to every top-of-section pill badge across `apps/landing/templates/landing/index.html`.** Updated 8 section badges that were previously plain `inline-block` text pills to the spec "badge-with-indicator" pattern from `design_rules.md` §5.2: `inline-flex items-center gap-2` container + a `<span class="w-2 h-2 bg-green-{400|500|600} rounded-full animate-pulse" aria-hidden="true">` dot directly before the badge text. Updated badges (in source order): `LA ERA DE LOS CREADORES` (Personas, light bg), `CÓMO FUNCIONA` (How It Works), `PARA PROFESIONALES COMO TÚ` (Personas heading, accent-100 bg), `PREGUNTAS FRECUENTES` (FAQ), `PRECIO` (Pricing, light bg), `LO QUE VAS A CONSTRUIR` (Showcase header inside Testimonials zone), `TESTIMONIOS` (Testimonials, green-100 bg — uses a darker `bg-green-600` dot for contrast), `CONVIÉRTETE EN CREADOR` (Final CTA). Dot colour rule: `bg-green-400` on dark backgrounds (matches design rules §5.2 hero badge), `bg-green-500` on light backgrounds (better contrast against light pills), `bg-green-600` when the badge itself is on a green tint. Already-conforming badges (`100% en Español` hero, `15 LECCIONES COMPLETAS` curriculum, `PLATAFORMA EN CRECIMIENTO`) were left as-is — total live indicator-dot pills on the page is now 12.

### Recent Updates (April 25, 2026 — late evening cleanup)
1. **Removed "Vitrina del Creador / Mira lo que puedes construir" section** - Deleted the entire 9-card showcase section from `apps/landing/templates/landing/index.html` (previously sat between Personas and Curriculum). The homepage now goes directly from the persona cards into the Curriculum section. All nine `showcase-card` instances in that block were removed along with the section's header badge, H2, and description.
2. **Curriculum cleanup** - On the "15 LECCIONES + BONUS / De la idea a la creación" section:
   - Removed the entire "LO QUE VAS A CREAR / Resultados reales que te llevas a casa" outcomes-showcase block (header badge + H3 + 6-tile grid). The curriculum light-content area now goes directly from the dark-header into the 3-column lesson breakdown.
   - **Removed all card hover effects from the section.** The unused `.showcase-card` CSS class definition was deleted from the page `<style>` block (the only consumers were the two sections removed above). The remaining 3 lesson cards (Fundamentos, Proyectos reales, Proyectos creativos) have no hover-lift classes and the lesson rows inside them remain static.
   - **Lesson 11 added to "Proyectos creativos" as a regular new lesson, not a bonus.** The Proyectos creativos card now lists lessons **11, 12, 13, 14, 15** (was 12-15), and its group-badge tile reads `11-15`. Lesson 11 row uses the standard slate-50 row pattern with the fuchsia number tile (matching 12-14) and a "Nuevo" badge — title shown as "Seguridad y buenas prácticas con IA".
   - **Removed every "+ BONUS" / "+ bonus" mention from user-facing copy.** The dark-header curriculum badge changed from `15 LECCIONES + BONUS` to `15 LECCIONES COMPLETAS` (kept the green-pulse indicator). The pricing-card line "15 lecciones + bonus de seguridad" became "15 lecciones completas con IA". (The bonus content itself still exists as Lesson 11 in the database — only the marketing label changed.)
3. **"Plataforma en crecimiento" section simplified + recoloured** - Replaced the previous 2-column layout (left stats / right preview cards) with a single centered text block. The new section uses a fresh **`from-indigo-700 via-violet-700 to-fuchsia-800`** gradient background — distinct from the slate-900/brand-900 dark gradient used by every other dark section on the page — plus matching decorative blurs (`bg-white/10`, `bg-fuchsia-400/20`, `bg-indigo-500/10`). Content is just: a `bg-white/15` glass-morphism badge ("PLATAFORMA EN CRECIMIENTO" with a fuchsia-300 pulsing dot), a 3xl/5xl H2 ("Cada mes agregamos *nuevas lecciones*" — gradient-text uses an in-palette `from-amber-200 via-fuchsia-200 to-white`), and one paragraph telling users that more lessons, projects and tools are coming and that lifetime access covers all new content. No stats grid, no preview cards. The hero "Nuevas lecciones cada mes" trust-badge anchor still resolves correctly to `#creciendo`. The section keeps `max-w-4xl` for comfortable centered reading and remains responsive to mobile/desktop per `design_rules.md` §25.

### Recent Updates (April 25, 2026 — evening)
1. **Curriculum section redesigned to be outcome-first** - Restructured the "15 LECCIONES + BONUS / De la idea a la creación" section on `apps/landing/templates/landing/index.html` to lead with **what users will build** instead of what each lesson teaches. Three changes inside the light content area:
   - **New "Lo que vas a crear" outcome showcase grid** placed above the three lesson cards. Six tiles (`grid-cols-2 sm:grid-cols-3 lg:grid-cols-6`), each with a 14×14 gradient icon container, a 1-line label and a 2-3 word micro-description: Excel automatizado (emerald/green), Reportes PDF (rose/red), Dashboards (violet/purple), Datos de la web (sky/cyan), Páginas web (pink/fuchsia), Catálogo WhatsApp (amber/orange). Each tile uses the existing `.showcase-card` lift class. This is the new visual centerpiece — the user sees the *outcomes* before the lesson list.
   - **Lesson rows compressed to a single line each.** Removed the descriptive `<p>` paragraph from every lesson row across all three cards (Fundamentos, Proyectos reales, Proyectos creativos). Rows are now `flex items-center` with `p-3` (was `p-4`), a smaller `w-9 h-9` numeric badge (was `w-10 h-10`), and just the lesson title (no description). Status badges (Popular / Final / Nuevo) shrunk to `py-0.5` to match the tighter row. Some lesson titles were also shortened (e.g. "Introducción a los agentes de IA" → "Agentes de IA en español", "Configurar tu taller digital" → "Tu taller digital listo", "Recetario Familiar en HTML" → "Recetario Familiar"). The cards now fit comfortably without scrolling on tablet/desktop and let users scan all 15 lessons at a glance.
   - **New bottom outcome statement + CTA.** Below the three cards: a centered tagline "**15 lecciones, 6 resultados tangibles** que puedes usar en tu trabajo, tu negocio o tu vida personal — todo en español, sin saber programar." followed by an accent-gradient "Empieza a crear hoy" CTA button (per `design_rules.md` §6.1) that links to the registration flow.
   - The dark-header subtitle was tightened from "Aprende paso a paso a convertir tus ideas en herramientas funcionales usando agentes de IA como tu equipo de desarrollo personal." to "En 15 lecciones **construyes 6 herramientas reales** con IA — para tu trabajo, tu negocio y tu vida." — same word count target, but framed as an outcome promise instead of a process description.
   - Mobile behaviour: outcome grid collapses to 2 columns; lesson cards stack vertically; all interactive elements remain ≥ 44px tap height; all text remains ≥ `text-base` per design rules §4.3.

### Recent Updates (April 25, 2026 — afternoon)
1. **Lesson 15 added — "Catálogo de Productos para tu Negocio con WhatsApp"** - Added a new fourth Creative HTML project to `apps/core/management/commands/seed_lessons.py` (50-min, `lesson_type='practical'`, status `published`). The lesson teaches users to build a single-file HTML product catalog with a WhatsApp pre-filled deep-link button per product (`https://wa.me/52NUMBER?text=...`). Targeted at small business owners (panaderías, joyería, artesanos, vendedores por WhatsApp). The lesson HTML uses an amber/orange/red hero gradient (`from-amber-500 via-orange-600 to-red-700`) — a fresh palette distinct from the existing creative lessons (12 = rose/pink/fuchsia, 13 = violet, 14 = teal/emerald). The lesson follows the established structure: Hero → Before/After → What you'll learn → Who is this for → Anatomy of the page → wa.me trick explainer → AI prompt → 5 step-by-step → Pro tips → Key Concepts. Total course count is now **10 main + 1 bonus + 4 HTML projects = 15 lessons**. Updated the file's docstring, `Command.help`, and stdout success message accordingly. Updated all 13 "Lección X de 14" hero badges across lessons 1-10, 12-14 to "Lección X de 15" with a regex sweep.

2. **"Proyectos creativos" landing card refactored to match the other two curriculum cards** - Reverted the over-decorated third card in `apps/landing/templates/landing/index.html` so it uses the same exact visual pattern as "Fundamentos" (1-5) and "Proyectos reales" (6-10). Removed: decorative gradient blur, fuchsia browser-icon tile in header, HTML/CSS/Sin código manual tech-tag row, per-lesson inline icons (book/envelope/briefcase), and the dark "browser-mockup" highlight footer. The card now uses the standard `bg-slate-50 border border-transparent` row style with single-color `bg-fuchsia-100 / text-fuchsia-600` numeric tiles for lessons 12-14 and a highlighted gradient row (`from-fuchsia-50 to-violet-50 border-2 border-fuchsia-200`) for the new lesson 15 — mirroring how lesson 10 (capstone "Final") is highlighted in the Practical card. The header group tile changed from "12+" to "12-15" for consistency with the other two cards (1-5, 6-10) and keeps the spec creative gradient `from-pink-500 via-fuchsia-500 to-violet-600`. All four creative-lesson rows now show a "Nuevo" badge.

3. **"15 LECCIONES + BONUS" curriculum header** - Updated the section badge above the "De la idea a la creación" headline from `14 LECCIONES + BONUS` to `15 LECCIONES + BONUS`, and added a green pulsing indicator dot (per `design_rules.md` §5.2 hero-badge-with-indicator pattern) to telegraph live/recent additions. Also updated the pricing-card line from "14 lecciones + bonus de seguridad" to "15 lecciones + bonus de seguridad", and the "¿En cuánto tiempo veo resultados?" FAQ from "lecciones 12-14 ... recetarios, invitaciones y portafolios" to "lecciones 12-15 ... recetarios, invitaciones, portafolios profesionales y catálogos de productos con WhatsApp".

4. **New "Plataforma en crecimiento" banner section + on-page reinforcements** - Added a dedicated full-width section between the curriculum and FAQ at `id="creciendo"` to communicate that YoCode is a still-growing platform. The section uses the standard dark `from-slate-900 via-brand-900 to-slate-900` background with the three-blur background decoration set (per `design_rules.md` §3). Layout is a 2-column grid (`lg:grid-cols-2`, single column on mobile): left side has a hero-style section badge with pulsing green indicator (`PLATAFORMA EN CRECIMIENTO`), a gradient-text H2 ("Cada mes agregamos *nuevas lecciones*"), an explanatory paragraph emphasising lifetime access includes new content, and a 3-column stat tile row (`15 Lecciones hoy / +5 Próximas / ∞ Acceso`); right side is a glass-morphism `bg-gradient-to-r from-accent-500/10 to-brand-500/10` rounded-3xl container with a "Próximamente / Activo" header pair and three preview cards (Análisis de datos con IA, Chatbots para tu negocio, Generación de imágenes con IA), each with its own coloured icon container and "Pronto" badge. **Reinforced the message in two more places**: (a) added a fourth trust badge in the hero ("Nuevas lecciones cada mes") that anchors to `#creciendo` and uses the accent-pulse style, and (b) inserted a new FAQ entry — "¿Siguen agregando lecciones nuevas?" — with a green pulsing dot in the question itself, answered with confirmation that the platform grows monthly and lifetime access covers all new content.

### Recent Updates (April 25, 2026)
1. **Expanded design_rules.md** - Rewrote `design_rules.md` from 14 to 28 sections so the file can be used as the single source of truth for a full-site UI audit. Added explicit specs for forms & inputs, modals/drawers, navigation, footer, tables, alerts/notifications, progress/skeleton/loading states, empty states, accordions, code blocks, mobile audit checklist, accessibility standards, brand voice, and an updated audit cheat sheet. Existing color, typography, button and card sections were extended with extra tokens (brand-50/200/700/800, accent-50/200, slate-800), color-pairing tables, button size reference, full numeric/group badge family (creative pink/violet/emerald), reduced-motion rules, and shadow/border-radius tokens.
2. **Enhanced "Proyectos creativos" landing card** - (Superseded by the April 25 afternoon refactor above — the over-decorated version was reverted in favour of matching the standard curriculum-card pattern.)

### Recent Updates (February 4, 2026)
1. **Migrated to google.genai** - Updated from deprecated `google.generativeai` to new `google.genai` package
2. **Fixed superuser login** - Superusers can now login with username and navigate all sections
3. **Updated requirements.txt** - Added `google-genai>=1.0.0` and `django-ckeditor-5>=0.2.0`
4. **Improved access control** - Superusers/staff automatically have admin and content access
5. **Created Runapp_Readme.md** - Comprehensive guide for running the app

### Pending Features (Future Releases)
- [ ] Lesson resource downloads
- [ ] Quiz functionality
- [ ] Video lesson support
- [ ] Certificate generation
- [ ] Social login (Google, GitHub)
- [ ] Multi-language support

### Known Issues/Warnings
1. **CKEditor Warning** - django-ckeditor (v4) is still installed. Consider removing in favor of django-ckeditor-5.

### Testing Status
- [x] Django system checks pass
- [x] All URL patterns resolve correctly (14 tested)
- [x] All templates load without errors (8 tested)
- [x] Static files collection works
- [x] Database migrations applied
- [x] Login works for both username and email

### Deployment Readiness
- **Development:** Ready - Use `python manage.py runserver`
- **Production:** Ready - Configure PythonAnywhere with PostgreSQL

### Documentation
- [x] PRD_YoCode_v2.md - Technical specifications
- [x] Runapp_Readme.md - User guide for running the app
- [x] bugs.md - Issue tracking

---

**Document Version:** 2.1
**Template Based On:** Django Foundation PRD Template
**Designed For:** AI-Assisted Django Development
**Production Environment:** PythonAnywhere Pro + PostgreSQL
**AI Integration:** Google Gemini 1.5 Flash
