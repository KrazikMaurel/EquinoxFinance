# Program Requirements Document (PRD)
# YoCode - Plataforma de Aprendizaje de Automatización con IA

**Project Name:** YoCode
**Version:** 2.72
**Last Updated:** March 21, 2026
**Status:** Production Ready - All Tests Passing (211 tests)
**Language:** Spanish (Mexico) - Frontend Only
**Production Host:** PythonAnywhere Pro

---

## 1. Executive Summary

YoCode es una plataforma de aprendizaje en español diseñada para enseñar a profesionales no técnicos a construir herramientas digitales y soluciones propias usando agentes de inteligencia artificial. La plataforma ofrece 14 lecciones estructuradas + 1 lección bonus que llevan al usuario desde principiante total hasta crear páginas web, herramientas y soluciones corporativas reales, todo con un modelo de pago único de $1,999 MXN con acceso de por vida.

**New in v2.72:**
- **3 New HTML Creative Project Lessons (12-14):**
  - **Lesson 12: "Crea tu Recetario Familiar en HTML"** (40 min, practical)
    - Build a beautiful HTML recipe book page with family recipes using AI
    - Covers: HTML structure, CSS styling, print-friendly layouts, food photography placeholders
    - Industry ideas: restaurants, food bloggers, family heritage preservation
    - Hero gradient: rose-pink-fuchsia, "PROYECTO CREATIVO" badge
  - **Lesson 13: "Diseña Invitaciones y Tarjetas Digitales"** (35 min, practical)
    - Create professional digital invitations for events (birthday, wedding, quinceañera, graduation, baby shower)
    - Covers: CSS animations, responsive design, RSVP sections, WhatsApp sharing
    - Industry ideas: event planners, schools, small businesses
    - Hero gradient: violet-purple-indigo, "PROYECTO CREATIVO" badge
  - **Lesson 14: "Construye tu Portafolio o Página Profesional"** (45 min, practical)
    - Build a personal portfolio/professional landing page in HTML
    - Covers: about section, services, contact info, testimonials, sticky nav, WhatsApp button
    - Industry ideas: freelancers, consultants, small business owners, therapists, tutors
    - Hero gradient: teal-emerald-green, "PROYECTO CREATIVO" badge
  - All existing lessons (1-10) updated hero numbering from "Lección X de 10" to "Lección X de 14"
- **Landing Page Updates for New Content:**
  - Hero subtitle updated with creative project examples (recetarios, invitaciones, portafolios)
  - Stats: "10 Proyectos" → "14 Proyectos que Construyes"
  - Creator's Showcase: Added 3 new cards for Recetario Familiar, Invitaciones Digitales, Portafolio Profesional
  - Curriculum section: Changed from 2-column to 3-column grid, added "Proyectos creativos" column with lessons 12-14
  - Curriculum badge: "10 LECCIONES" → "14 LECCIONES + BONUS"
  - FAQ: Added new question "¿Puedo crear páginas web sin saber programar?" explaining HTML project lessons
  - FAQ: Updated "¿En cuánto tiempo veo resultados?" to mention lessons 12-14
  - Pricing: "10 lecciones paso a paso" → "14 lecciones + bonus de seguridad"
- **Code Changes:**
  - Modified: `apps/core/management/commands/seed_lessons.py` — Added lessons 12-14, updated lesson numbering
  - Modified: `apps/landing/templates/landing/index.html` — Updated for new content across all sections
- **Test Suite:** All 211 tests passing

**New in v2.71:**
- **Landing Page Rebrand — "Build Anything with AI" Pivot:**
  - Complete messaging pivot from "Learn to automate your daily work" to "Learn to build anything with AI"
  - Value proposition shifted from "Save time" to "Become a builder/creator"
  - Hero: New headline "Aprende a construir lo que sea con IA", CTA "Quiero ser creador"
  - Social Proof section rewritten: "La era de los creadores" — empowerment messaging replacing fear-based AI risk stats
    - New stats: 0% Código Manual, 10 Proyectos que Construyes, 10x Más Productivo, 7 Días Sin Riesgo
    - AI models subtitle: "Construye con los agentes de IA más poderosos del mundo"
  - How It Works: Reframed as "Tres pasos para construir con IA" with AI coding agent workflow explanation
    - Step 1: "Describe lo que quieres crear" (with doctor/PDF example)
    - Step 2: "El agente de IA lo construye"
    - Step 3: "Ejecuta y úsalo"
  - **New section: Target Personas** ("Para profesionales como tú") — 3 persona cards:
    - Doctor/healthcare: PDF generators, patient data tools
    - Lawyer/manager: contracts, dashboards, tracking tools
    - Entrepreneur/freelancer: Excel automation, client reports, web scraping
  - **New section: Creator's Showcase** ("Vitrina del Creador") — 6 showcase cards displaying buildable tools:
    - PDF Generator (Lesson 7), Interactive Dashboards (Lesson 8), Excel Automator (Lesson 6)
    - Web Data Extractor (Lesson 9), Automatic Reports (Lesson 7), Corporate Solution (Lesson 10)
  - Features section replaced by Target Personas section (more specific to builder narrative)
  - Curriculum reframed: "De la idea a la creación", lesson titles updated (e.g., "Introducción a los agentes de IA", "Tu primera creación con IA", "Configurar tu taller digital")
  - FAQ updated: New question "¿Qué es un agente de IA?" explaining AI coding agents for beginners
  - Testimonials rewritten with "builder" narrative — emphasis on creating tools, not just automating tasks
  - Proof of Concept: "TUS IDEAS, HECHAS REALIDAD CON IA" — builder-focused benefits list
  - Final CTA: "CONVIÉRTETE EN CREADOR" / "Tienes las ideas. Ahora aprende a construirlas."
  - All CTAs updated: "Quiero ser creador", "Comenzar a Construir", "¡Quiero Empezar a Crear!"
  - All text remains in Spanish (Mexico)
  - Fully responsive: optimized for both mobile and desktop
  - Added `.showcase-card` CSS animation for Creator's Showcase hover effects
- **Code Changes:**
  - Modified: `apps/landing/templates/landing/index.html` — Complete landing page rebrand
- **Test Suite:** All 211 tests passing

**New in v2.70:**
- **Testimonials Infinite Scroll Simplification:**
  - Replaced complex JS-driven carousel (arrows, dots, swipe, resize handlers) with a pure CSS infinite scroll
  - Cards scroll slowly and continuously to the left, looping seamlessly
  - 6 cards duplicated (12 total in DOM) for seamless infinite loop via CSS `@keyframes`
  - Pauses on hover for readability
  - Mobile: cards are 85vw wide (max 380px); Desktop: fixed 380px width
  - Removed all JavaScript — carousel is now 100% CSS-driven (animation, layout, hover pause)
  - Removed navigation arrows, dots, and touch/swipe handlers for cleaner UI
- **Code Changes:**
  - Modified: `apps/landing/templates/landing/index.html` — Testimonials section rewrite
- **Test Suite:** All 211 tests passing

**New in v2.69:**
- **Testimonials Carousel & Final CTA Risk Aversion Rewrite:**
  - Testimonials section converted from static 3-card grid to a responsive carousel
    - 6 testimonial cards total (3 existing + 3 new risk-aversion themed)
    - Desktop: shows 3 cards at a time, mobile: shows 1 card with swipe support
    - Auto-advances every 5 seconds, with prev/next arrows and navigation dots
    - New cards focus on AI fear/job loss themes: contador fearing career expiration, HR manager feeling obsolete at 42, marketer seeing agencies reduce staff
  - Final CTA section text rewritten with risk aversion messaging:
    - Badge: "NO TE QUEDES ATRÁS" (was "COMIENZA HOY")
    - Headline: "La IA no va a esperar. ¿Y tú?" (was "¿Listo para Automatizar tu Trabajo?")
    - Subtitle: "Los profesionales que dominan la IA no serán reemplazados" (was generic productivity pitch)
- **Code Changes:**
  - Modified: `apps/landing/templates/landing/index.html` — Carousel implementation + CTA rewrite
- **Test Suite:** All 211 tests passing

**New in v2.68:**
- **Landing Page UX Polish — Hover Effects Removed & Hero Subtitle Updated:**
  - Removed all hover effects from cards in three landing page sections for cleaner UI/UX on both mobile and desktop:
    - "No dejes que te reemplace, haz que trabaje para ti" (Social Proof) — removed `hover:border-*` and stat-card shine effect
    - "Tres pasos para automatizar" (How It Works) — removed `hover:border-*` and `hover:bg-white/10` from step cards
    - "¿Por qué YoCode?" (Features) — removed `feature-card` hover translateY effect from feature cards
    - AI model badges — removed `hover:border-*` and `hover:shadow-md`
  - Hero subtitle rewritten with AI risk aversion messaging: "La IA ya está transformando el mercado laboral. Aprende a usarla a tu favor antes de que te deje atrás. Sin experiencia previa en programación."
- **Code Changes:**
  - Modified: `apps/landing/templates/landing/index.html` — Hover effects removed from 3 sections + hero subtitle updated
- **Test Suite:** All 211 tests passing

**New in v2.67:**
- **Landing Page Social Proof Rewrite — AI Risk Aversion:** Completely reworked the "Social Proof Numbers" section
  - Shifted messaging from "first generation / be first" to risk aversion: "Don't let AI replace you, make it work for you"
  - New badge: "LA IA YA ESTA AQUI" (red urgency tone) replaces "PRIMERA GENERACION"
  - New headline: "No dejes que la IA te reemplace, haz que trabaje para ti"
  - New subheadline: Emphasizes companies are already automating and professionals who don't adapt will fall behind
  - Stat 1 (new): "40% Empleos en Riesgo" with warning icon — replaces "Curso Nuevo / Precio de Lanzamiento"
  - Stat 2 (updated): "10 Proyectos Reales — para proteger tu carrera" — reframed from generic to career protection
  - Stat 3 (updated): "+20 hrs Mas Productivo — por semana vs. quien no usa IA" — competitive framing vs. old "Ahorradas"
  - Stat 4 (updated): "7 Dias Sin Riesgo" with lock icon — sharper than old "Garantia Total"
  - AI models subtitle updated: "Aprende a dominar las herramientas que estan transformando el mercado"
  - All cards follow design_rules.md (rounded-2xl, border-2, shadow-lg, text-base minimum, responsive grid)
- **Google Social Login Fix:** Reverted `SOCIALACCOUNT_LOGIN_ON_GET` to `True` and restored `<a href>` links
  - The POST form approach caused redirect loops in production
  - allauth's OAuth state parameter + PKCE provide sufficient CSRF protection for GET-based social login
- **Code Changes:**
  - Modified: `apps/landing/templates/landing/index.html` — Social proof section rewrite
  - Modified: `yocode/settings.py` — `SOCIALACCOUNT_LOGIN_ON_GET = True`
  - Modified: `apps/accounts/templates/accounts/login.html` — Restored `<a href>` Google button
  - Modified: `apps/accounts/templates/accounts/register.html` — Restored `<a href>` Google button
- **Test Suite:** All 211 tests passing

**New in v2.66:**
- **Medium Priority Security Fixes:** Five remaining security issues from audit resolved
  - **AI Message Limit Race Condition Fix** — `can_use_ai_assistant()` now uses atomic `UPDATE...EXCLUDE` for daily counter reset, preventing concurrent requests from reading stale counts
  - **Content Security Policy (CSP) Header** — New `ContentSecurityPolicyMiddleware` adds CSP to all responses
    - Restricts scripts to `'self'`, `cdn.tailwindcss.com`, `js.stripe.com`
    - Restricts connections to `'self'`, `api.stripe.com`, `generativelanguage.googleapis.com`
    - Blocks `object-src`, restricts `form-action` to `'self'`, sets `base-uri 'self'`
    - Allows Stripe iframes for 3D Secure (`frame-src js.stripe.com hooks.stripe.com`)
    - Skips CSP for Django admin pages (they require inline scripts)
  - **Account Enumeration Prevention** — Registration form no longer reveals whether an email is already registered; uses generic error message "No se pudo completar el registro con este correo"
  - **File Upload Validation** — `LessonResource.file` now validates:
    - File extension: Only allows PDF, Office, code, image, and ZIP files (blocks .exe, .bat, .sh, .php, .dll, etc.)
    - File size: Maximum 20 MB per upload
    - Both validators run at model level (enforced in admin and any future upload forms)
  - **Error Message Exposure Audit** — Confirmed all `str(e)` patterns only appear in `logger.error()` calls; no internal error details reach client responses
- **Code Changes:**
  - Modified: `apps/accounts/models.py` — Atomic `can_use_ai_assistant()` daily reset
  - Created: `apps/core/security_middleware.py` — CSP middleware
  - Modified: `yocode/settings.py` — Added CSP middleware to MIDDLEWARE list
  - Modified: `apps/accounts/forms.py` — Generic registration error message
  - Modified: `apps/content/models.py` — File extension + size validators on LessonResource
  - Modified: `apps/accounts/tests.py` — 6 new tests (account enumeration, AI atomic reset, admin unlimited, CSP header)
  - Modified: `apps/content/tests.py` — 5 new tests (file extension, size, validators configured)
- **Comprehensive Platform Test Rewrite:** `general_test.py` completely rewritten with 88 automated checks
  - Phase 1: Test data setup — 6 test users (paid, unpaid, advanced, completed, admin)
  - Phase 2: Core features — profiles, payments, lessons, certificates, AI limits (18 tests)
  - Phase 3: Page accessibility — public, auth, paid, unpaid, admin pages (21 tests)
  - Phase 4: Security — CSP, admin URL, cookies, password validators, webhook, file uploads, CSRF (16 tests)
  - Phase 5: URL routing and templates — all 20 routes + 11 templates + legal pages (33 tests)
  - Run with: `python manage.py general_test --clean`
  - Modified: `apps/core/management/commands/general_test.py` — Complete rewrite
- **Test Suite:** All 211 Django tests passing + 88 general_test checks

**New in v2.65:**
- **Payment Race Condition Fix:** `grant_access()` is now idempotent using atomic conditional update
  - Uses `UserProfile.objects.filter(id=self.id, has_paid=False).update(...)` so only the first caller writes
  - Safe to call concurrently from both `PaymentSuccessView` and Stripe webhook — original `payment_date` is preserved
  - Prevents double-grant and timestamp overwrite race conditions
- **Rate Limiting System:** Built-in cache-based rate limiter (no external dependencies)
  - New module: `apps/core/rate_limit.py` — `RateLimitMixin` for class-based views + `is_rate_limited()` utility
  - Login: 10 POST requests/minute per IP
  - Registration: 5 POST requests/minute per IP
  - Password reset: 3 POST requests/minute per IP
  - Checkout session: 5 POST requests/minute per IP (returns JSON 429)
  - AI assistant messages: 15 POST requests/minute per IP (returns JSON 429)
  - Uses Django's cache framework — works with any backend (LocMemCache in dev, Memcached/Redis in prod)
  - Respects `X-Forwarded-For` header for PythonAnywhere proxy
  - Only rate-limits POST requests; GET requests pass through
- **Django Admin URL Obscured:** Changed from predictable `/django-admin/` to `/yc-gestion-interna/`
  - Prevents automated scanners and brute-force bots targeting default Django admin path
  - Old `/django-admin/` path now returns 404
- **Code Changes:**
  - Modified: `apps/accounts/models.py` — Idempotent `grant_access()` with atomic update
  - Created: `apps/core/rate_limit.py` — Rate limiting module (RateLimitMixin, is_rate_limited, rate_limit decorator)
  - Modified: `apps/accounts/views.py` — Added RateLimitMixin to RegisterView (5/min), CustomLoginView (10/min), CustomPasswordResetView (3/min)
  - Modified: `apps/payments/views.py` — Added RateLimitMixin to CreateCheckoutSessionView (5/min)
  - Modified: `apps/assistant/views.py` — Added RateLimitMixin to SendMessageView (15/min)
  - Modified: `yocode/urls.py` — Changed admin URL from `django-admin/` to `yc-gestion-interna/`
  - Modified: `apps/accounts/tests.py` — 8 new tests (grant_access idempotency, rate limiting, admin URL)
  - Modified: `apps/core/tests.py` — 7 new tests (rate limit module unit tests)
- **Test Suite:** All 200 tests passing (was 185, +15 new tests)

**New in v2.64:**
- **Security Hardening Audit:** Comprehensive security audit and fix of critical, high, and medium severity issues
  - **CRITICAL: Payment Session IDOR Fix** — `PaymentSuccessView` now verifies `session.metadata.user_id` matches `request.user.id` before granting access, preventing attackers from using another user's session ID
  - **CRITICAL: DEBUG Default Changed to False** — `DEBUG` now defaults to `False` when env var is missing, preventing accidental production debug exposure
  - **CRITICAL: SECRET_KEY Production Validation** — App raises `ValueError` on startup if `SECRET_KEY` is still the placeholder in production
  - **CRITICAL: SOCIALACCOUNT_LOGIN_ON_GET Disabled** — Changed to `False` to prevent CSRF-based OAuth account linking attacks
  - **HIGH: Webhook Idempotency** — Webhook handler now checks `PaymentLog.stripe_event_id` before processing, preventing duplicate event processing
  - **HIGH: Empty Webhook Secret Rejection** — Webhook returns 500 immediately if `STRIPE_WEBHOOK_SECRET` is not configured
  - **HIGH: Cookie Security Flags** — Added `SESSION_COOKIE_HTTPONLY`, `SESSION_COOKIE_SAMESITE='Lax'`, `CSRF_COOKIE_HTTPONLY`, `CSRF_COOKIE_SAMESITE='Lax'`, `SECURE_REFERRER_POLICY`
  - **HIGH: Password Validation Strengthened** — Registration and password reset forms now use Django's full `AUTH_PASSWORD_VALIDATORS` (common passwords, similarity, numeric-only checks) instead of length-only check
  - **HIGH: Error Message Sanitization** — `CreateCheckoutSessionView` no longer exposes Stripe error details to clients; returns generic Spanish error message
  - **MEDIUM: AI Message Counter Atomic Update** — `increment_ai_usage()` now uses `F()` expressions for atomic database updates, preventing race conditions
  - **MEDIUM: Profile Creation Safety** — User profile signal now uses `get_or_create()` instead of `create()` to prevent `IntegrityError` under concurrency
- **Code Changes:**
  - Modified: `apps/payments/views.py` — IDOR protection, idempotency, empty secret check, error sanitization
  - Modified: `yocode/settings.py` — DEBUG default, SECRET_KEY validation, cookie flags, social auth security
  - Modified: `apps/accounts/forms.py` — Full Django password validation
  - Modified: `apps/accounts/models.py` — Atomic AI counter, safe profile creation
  - Modified: `apps/payments/tests.py` — 8 new security tests (IDOR, idempotency, empty secret, error exposure)
  - Modified: `apps/accounts/tests.py` — 11 new security tests (password validation, settings, AI limits, profile creation)
- **Test Suite:** All 185 tests passing (was 166, +19 new security tests)

**New in v2.63:**
- **Lesson 1 AI Explanation Enhancement:** Improved the "¿Qué es la Inteligencia Artificial?" section in Lesson 1
  - Replaced single generic paragraph with two focused, accessible paragraphs
  - First paragraph: Explains what AI is by contrasting it with traditional software — highlights natural language understanding and tailored solutions
  - Second paragraph: Connects AI directly to the YoCode course context — emphasizes no prior programming experience needed, AI as a productivity ally
  - Written to be clear for both technical and non-technical audiences
- **Code Changes:**
  - Modified: `apps/core/management/commands/seed_lessons.py` - Updated Lesson 1 AI explanation content
- **Test Suite:** All 166 tests passing (unchanged)

**New in v2.62:**
- **Admin Analytics Revenue Fix:** Fixed revenue mismatch between dashboard and analytics pages
  - Dashboard "Ingresos Totales" now matches analytics "Ingresos Totales" exactly
  - Analytics `total_revenue_all` now uses direct `Sum('amount')` query on all completed payments (same as dashboard)
  - Analytics `total_payments_all` now uses direct `count()` on all completed payments
  - Monthly revenue chart now handles payments with NULL `completed_at` by falling back to `created_at` via `Coalesce()`
  - Previously, payments with NULL `completed_at` or before Feb 2026 were excluded from analytics totals
- **Code Changes:**
  - Modified: `apps/administration/views.py` - Fixed revenue query with `Coalesce` fallback and consistent totals
  - Created: `apps/administration/tests.py` - 5 new tests for revenue consistency (with/without completed_at, no payments, counts, pending exclusion)
- **Test Suite:** All 166 tests passing (was 161, +5 new admin revenue tests)

**New in v2.61:**
- **Invite Drip Email Campaign:** 3-email sequence to encourage unpaid registered users to become paid users
  - Email 1 (Week 1): Sent 7 days after registration without paying - friendly introduction to benefits
    - Highlights 4 key advantages: time savings, career value, new opportunities, job security
    - CTA: "Comenzar mi curso" linking to checkout
  - Email 2 (Week 2): Sent 14 days after registration without paying - more urgent tone
    - Showcases what they're missing: 10 lessons + bonus, AI assistant, certificate, lifetime access
    - Shows course price with colored feature cards
    - CTA: "Inscribirme ahora" linking to checkout
  - Email 3 (Final): Sent 21+ days after registration without paying - last reminder
    - Skills summary in branded blue card (Excel, dashboards, web scraping, etc.)
    - Respectful "last message" tone with price reminder
    - CTA: "Quiero empezar ahora" linking to checkout
  - All emails idempotent: each type sent only once per user
  - All emails personalized with user's first name (falls back to username)
  - Content based on proven engagement copy in Spanish (Mexico)
  - 3 new notification types: `invite_week1`, `invite_week2`, `invite_final`
  - 3 new email service functions: `send_invite_week1_email()`, `send_invite_week2_email()`, `send_invite_final_email()`
  - New `send_invite_emails` management command with `--dry-run` flag
  - Command processes all 3 stages in a single run with proper date window filtering
  - Excludes paid users, staff, and superusers
- **Code Changes:**
  - Modified: `apps/notifications/models.py` - Added 3 invite notification types
  - Modified: `apps/notifications/email_service.py` - Added 3 invite email functions
  - Created: `apps/notifications/templates/notifications/emails/invite_week1.html`
  - Created: `apps/notifications/templates/notifications/emails/invite_week2.html`
  - Created: `apps/notifications/templates/notifications/emails/invite_final.html`
  - Created: `apps/core/management/commands/send_invite_emails.py`
  - Created: `apps/notifications/migrations/0004_add_invite_email_types.py`
  - Modified: `apps/notifications/tests.py` - 26 new tests (20 unit + 6 command tests)
- **Test Suite:** All 161 tests passing (was 135, +26 new invite email tests)

**New in v2.60:**
- **Admin Analytics Revenue Fix & Professional Chart:** Completely redesigned "Ingresos Mensuales" section
  - Fixed revenue display to accurately reflect paid amounts per month from Payment model
  - Added revenue summary stats bar: Total Revenue, Total Payments, Best Month
  - Replaced card grid with professional bar chart with proportional height bars
  - Bar heights calculated as percentages in the view (pre-computed `bar_height` field)
  - Hover tooltips show revenue amount, payment count, and month label
  - Horizontal grid lines and Y-axis labels ($0 to max) for better readability
  - Added "Detalle por Mes" table below chart showing all months in reverse chronological order
  - Each detail row shows month name, payment count, and revenue amount with color coding
  - Responsive design: chart height `h-56 sm:h-72`, summary stats responsive padding
  - Mobile-optimized: abbreviated year labels on mobile, full year on desktop
- **Weekly Engagement Reminder Email:** New re-engagement email for inactive users
  - Sent to users who last logged in 7+ days ago (must have logged in at least once)
  - Idempotent: only sent once per user via `engagement_reminder` notification type
  - Casual, motivational tone with 4 benefit sections (time savings, career value, opportunities, job security)
  - CTA button linking to course dashboard
  - Mentions AI Assistant availability within lessons
  - New `send_engagement_reminder_email()` function in `email_service.py`
  - New `send_engagement_reminders` management command with `--dry-run` flag
  - Excludes staff/superusers and users who never logged in
  - New HTML email template `notifications/emails/engagement_reminder.html`
  - New `engagement_reminder` notification type added to EmailNotification model
- **Code Changes:**
  - Modified: `apps/administration/views.py` - Enhanced revenue query with payment counts, bar heights, summary stats
  - Modified: `apps/administration/templates/administration/analytics.html` - Professional bar chart with summary stats and detail table
  - Modified: `apps/notifications/models.py` - Added `engagement_reminder` notification type
  - Modified: `apps/notifications/email_service.py` - Added `send_engagement_reminder_email()`
  - Created: `apps/notifications/templates/notifications/emails/engagement_reminder.html`
  - Created: `apps/core/management/commands/send_engagement_reminders.py`
  - Created: `apps/notifications/migrations/0003_add_engagement_reminder_type.py`
  - Modified: `apps/notifications/tests.py` - 14 new tests (7 unit + 7 command tests)
- **Test Suite:** All 135 tests passing (was 121, +14 new engagement reminder tests)

**New in v2.59:**
- **Admin Registration Email Notification:** New email alert sent to admin@yocode.mx whenever a new user registers
  - Uses existing email infrastructure (`_send_email` helper, `EmailNotification` model with `admin_alert` type)
  - New `send_admin_new_registration_email()` function in `apps/notifications/email_service.py`
  - New HTML template `notifications/emails/admin_new_registration.html` extending `base_email.html`
  - Includes user details: full name, email, username, registration method, date, admin panel link
  - Integrated into both registration paths: form-based (`RegisterView`) and OAuth (`YoCodeSocialAccountAdapter`)
  - Non-blocking: registration succeeds even if admin email fails (try/except pattern)
  - Registration method tracked: "Email/Contraseña" for form, "Google OAuth" for social login
- **Admin Panel Mobile Optimization:** Complete responsive overhaul of all `/administracion/` pages
  - **Dashboard (`dashboard.html`):**
    - Stats grid: `grid-cols-1 sm:grid-cols-2 lg:grid-cols-4` (was `grid-cols-2 lg:grid-cols-4`)
    - Card icons/content: responsive sizing with `flex-shrink-0`, `min-w-0`, `truncate`
    - Card padding: `p-4 sm:p-6`, margins `mt-3 sm:mt-4`
    - AI stats: responsive gaps `gap-3 sm:gap-6`, padding `p-3 sm:p-4`, font sizes `text-2xl sm:text-3xl md:text-4xl`
    - Recent users/payments: stacked mobile layout with timesince as text below on mobile
    - Navigation: `px-3 sm:px-4`, text labels hidden on mobile (`hidden sm:inline`)
  - **Analytics (`analytics.html`):**
    - Chart: `h-48 sm:h-72`, bar gaps `gap-0.5 sm:gap-1.5`, min-width 6px bars
    - Date labels: abbreviated on mobile (every 10th), full on desktop (every 5th)
    - Revenue grid: `gap-3 sm:gap-4`, card padding `p-3 sm:p-5`
    - Quick action cards: `flex-shrink-0` on icons, `min-w-0` on text containers
  - **User List (`user_list.html`) & Lesson List (`lesson_list.html`):**
    - Navigation: responsive padding and hidden text labels on mobile
- **Code Changes:**
  - New: `apps/notifications/templates/notifications/emails/admin_new_registration.html`
  - Modified: `apps/notifications/email_service.py` - Added `send_admin_new_registration_email()`
  - Modified: `apps/accounts/views.py` - Added admin notification call in `RegisterView.post()`
  - Modified: `apps/accounts/adapters.py` - Added admin notification call in `save_user()`
  - Modified: `apps/administration/templates/administration/dashboard.html` - Mobile optimization
  - Modified: `apps/administration/templates/administration/analytics.html` - Mobile optimization
  - Modified: `apps/administration/templates/administration/user_list.html` - Responsive navigation
  - Modified: `apps/administration/templates/administration/lesson_list.html` - Responsive navigation
  - Modified: `apps/notifications/tests.py` - 7 new admin email tests, updated 4 integration tests
- **Test Suite:** All 121 tests passing (was 114, +7 new admin notification tests)

**New in v2.58:**
- **Dashboard Desktop Recommendation Banner:** Added informational banner before "Lecciones del Curso" section
  - Suggests students take lessons on desktop/laptop for best coding and AI agent experience
  - Acknowledges mobile works for browsing content and interacting with platform
  - Responsive design: optimized for both mobile and desktop with proper spacing
  - Uses brand-50 gradient background with monitor icon following design system
  - Placed after certificate banner, does not interfere with certificate section
- **FAQ Dropdown Layout Fix:** Fixed FAQ section where opening one answer displaced adjacent questions
  - Added `self-start` to all `<details>` elements in the 2-column grid
  - Each FAQ item now expands independently without affecting the other column
  - Consistent layout on both mobile (single column) and desktop (two columns)
- **Curriculum Hover Effects Removed:** Cleaned up "10 LECCIONES" section on landing page
  - Removed `hover:bg-brand-50`, `hover:bg-accent-50`, `hover:border-*` from all lesson list items
  - Removed `cursor-pointer`, `group`, and `transition-all` from lesson rows
  - Removed `group-hover` color changes from lesson number badges and arrow icons
  - Removed `hover:border-accent-400` from lesson 10 highlighted card
  - Cleaner, non-interactive presentation since items are informational (not clickable links)
- **Code Changes:**
  - Modified: `apps/content/templates/content/dashboard.html` - Added desktop recommendation banner
  - Modified: `apps/landing/templates/landing/index.html` - FAQ self-start fix, curriculum hover removal
- **Test Suite:** All 114 tests passing

**New in v2.57:**
- **Footer Cleanup:** Removed social proof badge ("M C S +500 profesionales capacitados") from footer
  - Cleaned up spacing in brand section for a more streamlined footer design
  - Optimized layout for both mobile and desktop
- **Lesson 9 Mobile Optimization:** Fixed mobile rendering issues on Web Scraping lesson
  - Function reference cards now use `grid-cols-2` on mobile for consistent centered layout
  - Best practices cards updated to `grid-cols-2` grid with centered text on all screen sizes
  - Shortened code block header text to prevent overflow on small screens
  - Added `truncate` and `flex-shrink-0` to professional scraper header for proper mobile display
  - Fixed F12 badge sizing to prevent text overflow
  - Added `break-all` to inline URL code to prevent horizontal overflow on mobile
- **Code Changes:**
  - Modified: `templates/base.html` - Removed social proof badge from footer, optimized spacing
  - Modified: `apps/core/management/commands/seed_lessons.py` - Mobile-optimized Lesson 9 cards and code blocks
- **Test Suite:** All 114 tests passing

**New in v2.56:**
- **Email Integration Tests:** 12 new production-readiness tests for email notification system
  - 6 registration welcome email integration tests (full HTTP flow through RegisterView)
    - Verifies welcome email is sent on registration with correct recipient
    - Verifies HTML content includes user name, YoCode branding, and checkout URL
    - Verifies email is recorded in EmailNotification model
    - Verifies idempotency (no duplicate welcome emails)
    - Verifies registration succeeds even if email sending fails (non-blocking)
  - 6 admin payment notification integration tests
    - Verifies admin email is sent after payment with correct recipient
    - Verifies email contains student name, email, amount, currency, and admin panel link
    - Verifies email subject includes user name
    - Verifies email failure is handled gracefully (non-blocking)
    - Verifies multiple payments generate separate admin notifications
- **Footer Social Links:** Added Instagram, LinkedIn, and TikTok social links to site footer
  - Glass-morphism icon buttons following design system (bg-white/5, border-white/10)
  - Hover effects with accent color transition (hover:border-accent-500/50, group-hover:text-accent-400)
  - Mobile-responsive icon grid with proper spacing
  - Links open in new tab with rel="noopener noreferrer" for security
  - Aria-labels for accessibility
  - Social URLs are configurable directly in `templates/base.html`
- **Code Changes:**
  - Modified: `apps/notifications/tests.py` - Added 12 integration tests (RegistrationWelcomeEmailIntegrationTests, AdminPaymentEmailIntegrationTests)
  - Modified: `templates/base.html` - Added social links section to footer with Instagram, LinkedIn, TikTok
- **Test Suite:** All 114 tests passing

**New in v2.55:**
- **Email Notification System:** Full email notification infrastructure for user lifecycle
  - Welcome email sent on registration (both email/password and Google OAuth signup)
  - 24-hour payment reminder: automated email to users who registered but haven't paid
  - Admin notification: email sent to admin when a new user completes payment
  - All emails use HTML templates with inline CSS, table-based layout, mobile-responsive design
  - All emails written in Spanish (Mexico) with proper accents and professional tone
  - YoCode logo included in email header via absolute URL
  - Idempotent sending: welcome and reminder emails check for existing sent records before sending
  - Non-blocking: email failures never break registration or payment flows
  - `send_payment_reminders` management command with `--dry-run` flag for PythonAnywhere scheduled tasks
  - EmailNotification model tracks all sent emails with status and error logging
  - 19 new tests covering all email functions, idempotency, content, and management command
- **Code Changes:**
  - Created: `apps/notifications/email_service.py` - Email service layer with 3 public + 1 internal helper function
  - Created: `apps/notifications/templates/notifications/emails/base_email.html` - Base HTML email template
  - Created: `apps/notifications/templates/notifications/emails/welcome.html` - Welcome email template
  - Created: `apps/notifications/templates/notifications/emails/payment_reminder.html` - Payment reminder template
  - Created: `apps/notifications/templates/notifications/emails/admin_new_payment.html` - Admin payment alert template
  - Created: `apps/core/management/commands/send_payment_reminders.py` - Cron command for 24hr reminders
  - Created: `apps/notifications/migrations/0002_add_payment_reminder_type.py` - Added payment_reminder type
  - Modified: `apps/notifications/models.py` - Added 'payment_reminder' to NOTIFICATION_TYPE choices
  - Modified: `apps/notifications/apps.py` - Added verbose_name
  - Modified: `apps/notifications/tests.py` - 19 comprehensive tests for email notification system
  - Modified: `apps/accounts/views.py` - Welcome email on registration
  - Modified: `apps/accounts/adapters.py` - Welcome email on Google OAuth signup
  - Modified: `apps/payments/views.py` - Admin email on payment via webhook

**New in v2.54:**
- **Promotional Pricing Display:** Added crossed-out original price to increase perceived value and conversion
  - Landing page pricing card: Added `$3,000 MXN` struck-through price above the `$1,999 MXN` offer price
  - Landing page pricing card: Added red "Ahorra $1,001" savings badge
  - Landing page final CTA section: Added struck-through `$3,000 MXN` with glass-morphism savings badge
  - Checkout page order summary: Added `$3,000 MXN` struck-through price above the current price
  - All new elements follow `design_rules.md` patterns and are fully mobile-responsive
- **Code Changes:**
  - Modified: `apps/landing/templates/landing/index.html` - Added crossed-out pricing in 2 locations with savings badges
  - Modified: `apps/payments/templates/payments/checkout.html` - Added crossed-out pricing in order summary

**New in v2.53:**
- **MXN Pricing Migration:** Migrated all platform pricing from $99 USD to $1,999 MXN
  - Centralized pricing configuration in `settings.py` (`COURSE_PRICE_CENTS`, `COURSE_PRICE_DISPLAY`, `COURSE_PRICE_AMOUNT`, `COURSE_CURRENCY`)
  - All pricing values now read from settings instead of being hardcoded
  - Stripe checkout session currency changed from USD to MXN
  - Stripe `unit_amount` updated to 199900 centavos ($1,999.00 MXN)
  - Payment record defaults updated to MXN currency
  - Payment model default currency changed from USD to MXN
  - Updated landing page: pricing section, FAQ answer, hero CTA pricing
  - Updated checkout page: price and currency display via template context
  - Updated success page: hardcoded "$99 USD" changed to "$1,999 MXN"
  - Updated profile page: buy button text changed to "$1,999 MXN"
  - Font sizes slightly reduced on landing page price displays to accommodate wider number
  - Test suite updated: landing page test checks for "$1,999" instead of "$99"
  - General test command updated with MXN payment records
  - Database migration created for Payment model currency default change
- **Code Changes:**
  - Modified: `yocode/settings.py` - Added centralized pricing configuration
  - Modified: `apps/payments/views.py` - Use settings for all pricing values
  - Modified: `apps/payments/models.py` - Changed default currency to MXN
  - Modified: `apps/payments/templates/payments/success.html` - Updated price display
  - Modified: `apps/accounts/templates/accounts/profile.html` - Updated buy button price
  - Modified: `apps/landing/templates/landing/index.html` - Updated 4 pricing references
  - Modified: `apps/landing/tests.py` - Updated price assertion
  - Modified: `apps/core/management/commands/general_test.py` - Updated payment amounts/currency
  - Modified: `yocode/stripe_settings.md` - Updated with completion status and Stripe Dashboard guide
  - Created: `apps/payments/migrations/0002_change_currency_default_to_mxn.py`

**New in v2.52:**
- **Bonus Lesson: AI Safety & Best Practices (Lesson 11):** New bonus lesson after Lesson 10
  - Comprehensive AI safety content: data classification (prohibited, sensitive, safe)
  - Dummy file technique: how to create fictitious files with same structure but fake data
  - Python script example for generating dummy data automatically
  - Directory structure anonymization technique
  - 6 best practices cards for safe AI usage
  - Dark summary section with safety badges
  - Indigo/blue security-themed gradient hero section
  - Mobile-responsive design throughout
- **Farewell Letter Moved & Enhanced:** Relocated from Lesson 10 to Bonus Lesson
  - More professional and engaged tone
  - Added sincere thank you note
  - Added encouragement to keep learning and creating
  - Updated signature with "Fundador de YoCode" title
  - Changed greeting to "Con gratitud y admiración"
  - Added highlighted advice callout box
- **Lesson 10 Updated:** Replaced farewell letter with CTA to bonus lesson
  - Graduation banner now says "¡Proyecto Final Completado!"
  - New "Next Lesson" CTA linking to the bonus lesson
- **Template Updates:** Updated lesson count references across all pages
  - Landing page: "10 lecciones + 1 bonus"
  - Checkout page: Updated product description
  - Success page: Updated access description
- **Test Suite Updated:** Certificate tests updated for 11-lesson course
- **Code Changes:**
  - Modified: `apps/core/management/commands/seed_lessons.py` - Added Lesson 11, updated Lesson 10
  - Modified: `apps/landing/templates/landing/index.html` - Updated lesson count
  - Modified: `apps/payments/templates/payments/checkout.html` - Updated lesson count
  - Modified: `apps/payments/templates/payments/success.html` - Updated lesson count
  - Modified: `apps/content/tests.py` - Updated for 11 lessons

**New in v2.51:**
- **Session Inactivity Logout Fix (Production):** Fixed "Method Not Allowed (GET)" error on logout
  - Django's LogoutView requires POST method for security
  - Added hidden form in base.html that submits via POST instead of GET redirect
  - Form includes CSRF token for security
  - Updated CustomLogoutView to extract "reason" parameter from POST data and "next" URL
  - Inactivity logout now works correctly on production
- **Code Changes:**
  - Modified: `templates/base.html` - Added hidden POST form for inactivity logout
  - Modified: `apps/accounts/views.py` - Enhanced reason detection from POST data

**New in v2.50:**
- **AI Assistant Retry Logic:** Added exponential backoff retry for Gemini API rate limits
  - 3 retries with exponential backoff (1s, 2s, 4s + jitter)
  - Better error messages for quota/rate limit scenarios
  - Handles transient 429 errors automatically
- **AI Admin Diagnostic Endpoint:** `/asistente/api-status/` for checking API health
  - Returns JSON with API status, configuration state, and error details
  - Accessible only to superusers and staff
  - Diagnoses: quota exceeded, auth errors, configuration issues
- **Improved Error Messages:** Updated Spanish error messages for better UX
  - Clear guidance when quota/rate limits are hit
  - Suggests waiting and trying again
- **Code Changes:**
  - Modified: `apps/assistant/gemini_service.py` - Retry logic and `check_api_status()` method
  - Modified: `apps/assistant/views.py` - Added `APIStatusView` for admin diagnostics
  - Modified: `apps/assistant/urls.py` - Added `api-status/` endpoint

**New in v2.49:**
- **Profile Page Email Fix:** Fixed long email overflow in profile card
  - Added `truncate` class to email display
  - Reduced text size to `text-sm` for better fit
  - Added `title` attribute to show full email on hover
- **Session Inactivity Auto-Logout (Security):** Users logged out after 15 minutes of inactivity
  - JavaScript-based activity tracking (mouse, keyboard, scroll, touch, click)
  - Warning modal appears 1 minute before logout with countdown
  - "Continuar conectado" button to reset the timer
  - Custom logout message: "Tu sesión ha expirado por inactividad"
  - CSS animation for smooth modal appearance
  - Only active for authenticated users
- **Code Changes:**
  - Modified: `apps/accounts/templates/accounts/profile.html` - Email truncation
  - Modified: `templates/base.html` - Inactivity timeout script and animation CSS
  - Modified: `apps/accounts/views.py` - Inactivity logout message handling

**New in v2.48:**
- **Navbar User Dropdown Email Fix:** Fixed long email overflow in user dropdown menu
  - Desktop dropdown: Increased width from `w-56` to `w-64` for more room
  - Added `truncate` class to email display to prevent overflow
  - Reduced email text size from `text-base` to `text-sm` for better fit
  - Added `title` attribute to show full email on hover
  - Mobile menu: Added `min-w-0 flex-1` container and `truncate` for email
  - Added `flex-shrink-0` to avatar to prevent squishing
- **Code Changes:**
  - Modified: `templates/base.html` - Fixed email overflow in both desktop and mobile menus

**New in v2.47:**
- **Landing Page Main Message Box Optimization:** Simplified bullet point design for title-only format
  - Removed unnecessary flex wrapper from bullet items (was designed for title + description)
  - Changed from `items-start` to `items-center` for better vertical alignment
  - Increased icon size responsively: `w-5 h-5 sm:w-6 sm:h-6`
  - Increased text size responsively: `text-lg sm:text-xl md:text-2xl`
  - Increased spacing between bullets: `space-y-3 sm:space-y-4`
  - Uses `font-semibold` for clean, readable bullet titles
- **Code Changes:**
  - Modified: `apps/landing/templates/landing/index.html` - Optimized Main message box bullets

**New in v2.46:**
- **Admin Analytics Mobile Optimization:** Improved lesson completion section for mobile devices
  - Stacked layout: Title on first row, stats on second row for better readability
  - Uses `line-clamp-2 sm:line-clamp-1` for proper text wrapping on mobile
  - Stats row aligned with `pl-11` to match lesson number width
  - Clean visual hierarchy on all screen sizes
- **Footer Cleanup:** Removed redundant navigation links for cleaner design
  - Removed: Curriculum, Testimonios, Precio links (already in main navigation)
  - Renamed section from "Contenido" to "Recursos"
  - Kept: Asistente IA, Aviso de Privacidad, Términos y Condiciones
- **Code Changes:**
  - Modified: `apps/administration/templates/administration/analytics.html` - Mobile-optimized lesson completion
  - Modified: `templates/base.html` - Cleaned up footer links

**New in v2.45:**
- **Lesson 2 Clickable Images Enhancement:** All 9 visual images are now interactive
  - Desktop: Images open in new browser tab when clicked for full-size viewing
  - Mobile: Added "Toca para ampliar" (Tap to enlarge) hints with external link icons
  - Hover effects: `group-hover:opacity-90 group-hover:shadow-lg transition-all`
  - Uses `target="_blank" rel="noopener noreferrer"` for secure new tab opening
  - Images enhanced: windows_terminal.png, mac_terminal.jpg, pythonadd2path.jpg, extensiones.png, 4zonas.png, NewFile.png, clickrun.png, terminalrun.png, terminalresult.png
- **Design Rules Documentation:** Updated Section 14 with clickable image pattern
  - Added clickable wrapper specification with Tailwind group classes
  - Added tap hint styling for mobile users
- **Code Changes:**
  - Modified: `apps/core/management/commands/seed_lessons.py` - Made all Lesson 2 images clickable
  - Modified: `design_rules.md` - Added clickable image pattern to Section 14

**New in v2.44:**
- **Lesson 2 Additional Visual References:** Added 4 more instructional images
  - `extensiones.png`: Shows VS Code extensions panel and Python extension installation
    - Purple-themed header matching the "Instala la extensión de Python" step
    - Placed after the installation instructions with clear caption
  - `clickrun.png` and `terminalrun.png`: Side-by-side images showing both run methods
    - Green header for Method A (click run), blue header for Method B (terminal)
    - Grid layout: side-by-side on desktop, stacked on mobile
    - Placed after the two methods explanation in "Ejecuta el programa (2 métodos)"
  - `terminalresult.png`: Shows program output in VS Code terminal
    - Emerald-themed header matching the "Resultado en la terminal" step
    - Demonstrates successful program execution
- **Code Changes:**
  - Modified: `apps/core/management/commands/seed_lessons.py` - Added 4 visual reference sections

**New in v2.43:**
- **Lesson 2 VS Code 4 Zones Section Merge:** Combined duplicate sections into one cohesive unit
  - Merged "Conociendo VS Code: Las 4 zonas principales" text section with "Así se ve VS Code con las 4 zonas" image section
  - Image now displayed first, followed by the 4 color-coded zone descriptions
  - Unified container with slate-100 background for better visual grouping
  - White background cards for zone descriptions for improved contrast
- **Lesson 2 New File Visual Reference:** Added `NewFile.png` image
  - Placed within the "Crea un archivo nuevo en VS Code" step (Step 3 of the workflow)
  - Purple-themed header matching the step's color scheme
  - Mobile-optimized with responsive padding (`p-4 md:p-6`)
  - Shows how to use File → New File menu in VS Code
- **Code Changes:**
  - Modified: `apps/core/management/commands/seed_lessons.py` - Merged 4 zones sections, added NewFile.png visual

**New in v2.42:**
- **Visual Reference Design Pattern Documentation:** Added Section 14 to design_rules.md
  - Documented single image and side-by-side image patterns
  - Includes container, card, image styling, and caption specifications
  - Provides reusable templates for all lesson visual references
- **Lesson 2 Visual References:** Added two new instructional images
  - `pythonadd2path.jpg`: Shows critical "Add Python to PATH" checkbox during Windows installation
    - Placed after Windows installation steps with red/orange warning header
    - Emphasizes importance of marking this checkbox before installing
  - `4zonas.png`: Shows VS Code interface with 4 main zones highlighted
    - Placed after the 4 zones text description for visual reinforcement
    - Includes keyboard shortcut tip for opening terminal
- **Code Changes:**
  - Modified: `design_rules.md` - Added Section 14: Visual Reference (Image Displays)
  - Modified: `apps/core/management/commands/seed_lessons.py` - Added two visual reference sections

**New in v2.41:**
- **Admin Panel Link Robustness Fix:** Made mobile admin link check more reliable
  - Added fallback checks: `user.is_superuser or user.is_staff` in addition to `user_is_admin`
  - Ensures admin link appears even if context processor variable is unavailable
  - Applied same robust check to both desktop and mobile navigation menus
  - Verified all admin templates already have proper mobile responsiveness
- **Code Changes:**
  - Modified: `templates/base.html` - Enhanced admin link conditional with fallback checks

**New in v2.40:**
- **Admin Panel Link in Mobile Menu:** Added admin panel link to hamburger menu for admin/superusers
  - Admin link now visible on mobile version when logged in as admin user
  - Uses settings gear icon for visual consistency
  - Placed between "Mi Curso" and "Mi Perfil" links in mobile menu
- **Lesson 2 Terminal Visual Examples:** Added responsive terminal screenshot section
  - New visual reference section showing Windows and Mac terminal examples
  - Side-by-side layout on desktop, stacked on mobile
  - Image placeholders for `windows_terminal.png` and `mac_terminal.jpg`
  - Color-coded headers (blue for Windows, slate for Mac) matching design system
  - Helpful caption explaining terminal appearance may vary
- **Code Changes:**
  - Modified: `templates/base.html` - Added admin link to mobile hamburger menu
  - Modified: `apps/core/management/commands/seed_lessons.py` - Added terminal examples section

**New in v2.39:**
- **Proof of Concept Section Mobile Fix:** Improved bullet text display on landing page for mobile users
  - Separated title and description into two rows on mobile (stacked vertically)
  - Desktop maintains inline display with dash separator
  - Title uses white text with bold, description uses slate-300 for visual hierarchy
  - Used `flex flex-col sm:flex-row` pattern for responsive layout
- **Code Changes:**
  - Modified: `apps/landing/templates/landing/index.html` - Proof of Concept bullet layout

**New in v2.38:**
- **Lesson Mobile Responsiveness Fixes:** Comprehensive mobile layout improvements across multiple lessons
  - Lesson 2: Redesigned "Paquetes que usarás" table with mobile card layout (stacked on mobile, table on desktop)
  - Lesson 6: Fixed "Importante: dónde poner el archivo" callout with better text wrapping and code display
  - Lesson 6: Fixed "¿Qué hace cada función?" cards to stack vertically on mobile
  - Lesson 8: Fixed dashboard.py and widgets_ejemplo.py function cards for mobile display
  - Lesson 9: Fixed scraper function cards and best practices cards for mobile layout
  - All function reference cards now use horizontal layout on mobile (code + description inline)
- **Checkout Price Centering:** Price, currency and "Pago único" badge now centered on mobile version
- **"PROYECTO PRÁCTICO" Badge Font Fix:** Reduced badge font size on mobile (`text-sm sm:text-base`) for single-line display
- **Lesson 10 Message Shortened:** Simplified farewell message to be more casual and concise
  - Changed header from "Gracias por completar YoCode!" to "¡Lo lograste!"
  - Reduced message from 6 paragraphs to 3 short, impactful paragraphs
- **Code Changes:**
  - Modified: `apps/core/management/commands/seed_lessons.py` - Mobile layouts and message updates
  - Modified: `apps/payments/templates/payments/checkout.html` - Centered mobile price

**New in v2.37:**
- **Checkout Pages Mobile Enhancement:** Optimized all checkout pages for mobile users
  - Enhanced responsive padding: `py-8 sm:py-12 md:py-20` for better mobile density
  - Product summary now stacks properly on small screens with `flex-col sm:flex-row`
  - Card padding updated to `p-4 sm:p-6` for touch-friendly mobile spacing
  - Added responsive icon and text sizing across checkout, success, and cancelled pages
  - Price section adapts to left-aligned on mobile with border separator
  - Improved trust badges spacing and touch target areas
- **Test Suite Cleanup:** Removed unused test file
  - Removed `test_seed_lessons_have_correct_spanish_accents` test that was incorrectly flagging Python variable names
  - Test was producing false positives on code examples containing valid variable names like `descripcion`
- **Code Changes:**
  - Modified: `apps/payments/templates/payments/checkout.html` - Mobile responsive enhancements
  - Modified: `apps/payments/templates/payments/success.html` - Mobile responsive enhancements
  - Modified: `apps/payments/templates/payments/cancelled.html` - Mobile responsive enhancements
  - Modified: `apps/core/tests.py` - Removed unused Spanish accents test

**New in v2.36:**
- **Lesson Font Size Update:** Updated all lesson content to minimum `text-base` (16px)
  - Removed all `text-xs` (12px) and `text-sm` (14px) instances from all 10 lessons
  - Updated learning objectives, code examples, badges, and navigation elements
  - Improved visibility for both mobile and desktop users
  - Comprehensive update across 100+ font size instances in seed_lessons.py
- **Lesson Navigation Font Fix:** Fixed small font sizes in lesson navigation
  - Replaced `text-[10px]` with `text-base` for "Anterior", "Siguiente", and "¡Completado!" labels
  - Consistent minimum font size across all navigation elements
- **AI Reminder Timing Implementation:** Implemented the 30-90 second delay (was documented but not implemented)
  - minDelay: 30 seconds (configurable in lesson_detail.html)
  - maxDelay: 90 seconds (configurable in lesson_detail.html)
  - Added console logging showing exact delay time for debugging
  - Comment in code showing where to manually adjust timing values
- **Code Changes:**
  - Modified: `apps/content/templates/content/lesson_detail.html` - Fixed navigation font sizes, implemented correct timing
  - Modified: `apps/core/management/commands/seed_lessons.py` - Updated 100+ font size instances

**New in v2.35:**
- **AI Assistant Zoom Responsiveness Fix:** Fixed popup display issues when users zoom in/out
  - Added CSS custom styles for proper viewport-relative sizing
  - Chat panel uses `min()` function for responsive width constraints
  - Reminder popup scales properly across all zoom levels
  - Added safe-area-inset support for notched devices
  - Fixed positioning for both mobile and desktop viewports
- **AI Reminder Popup Timing Fix:** Reduced delay for better user engagement
  - Changed from 2-5 minutes to 30-90 seconds random delay
  - Users now see the reminder within a reasonable timeframe
  - Added console logging for debugging (shows when reminder will appear)
  - Improved pointer-events handling for proper click interactions
- **Code Changes:**
  - Modified: `apps/content/templates/content/lesson_detail.html` - Added inline CSS for zoom handling, updated timing

**New in v2.34:**
- **Minimum Font Size Standard:** Updated all text on landing page to minimum `text-base` (16px)
  - Reference text: "Únete a cientos de profesionales que han transformado su productividad"
  - Removed all `text-xs` (12px) and `text-sm` (14px) instances from landing page
  - Updated badges, labels, stat cards, testimonials, curriculum cards, and pricing section
  - Improved visibility and readability for both mobile and desktop users
- **Design Rules Update:** Updated design_rules.md with new minimum font size standard
  - Minimum readable size now enforced at `text-base` (16px)
  - Updated all badge and label code examples
  - Added reference to the minimum font size text
- **Code Changes:**
  - Modified: `apps/landing/templates/landing/index.html` - Updated 50+ font size instances
  - Modified: `yocode/design_rules.md` - Updated typography guidelines
- **Test Suite:** All 85 tests passing

**New in v2.33:**
- **Sequential Lesson Access:** Implemented lesson locking system for structured learning
  - Lesson 1 is always accessible (unlocked by default)
  - Subsequent lessons require completion of previous lesson to unlock
  - Lock icon displayed on dashboard for locked lessons
  - Locked lessons show grayed-out styling with disabled buttons
  - Backend protection redirects users if they try to access locked lessons directly
  - Message displayed: "Debes completar la Lección X antes de acceder a esta lección"
- **Removed GitHub OAuth:** Simplified social login to Google-only
  - Removed GitHub provider from INSTALLED_APPS
  - Removed GitHub configuration from SOCIALACCOUNT_PROVIDERS
  - Removed GitHub login buttons from login.html and register.html
  - Updated adapters.py to remove GitHub-specific code
  - Updated test suite to reflect Google-only authentication
  - Security improvement: Reduces OAuth attack surface
- **Code Changes:**
  - Modified: `apps/content/views.py` - Added lesson locking logic to DashboardView and LessonDetailView
  - Modified: `apps/content/templates/content/dashboard.html` - Added locked lesson styling
  - Modified: `yocode/settings.py` - Removed GitHub OAuth configuration
  - Modified: `apps/accounts/adapters.py` - Removed GitHub handling
  - Modified: `apps/accounts/templates/accounts/login.html` - Removed GitHub button
  - Modified: `apps/accounts/templates/accounts/register.html` - Removed GitHub button
  - Modified: `apps/accounts/tests.py` - Updated tests for Google-only auth
  - Modified: `apps/payments/tests.py` - Fixed Stripe session test expectation
- **Test Suite:** All 85 tests passing

**New in v2.32:**
- **Landing Page Mobile Text Alignment Fix:** Fixed "Main message box" section text alignment
  - Changed from centered to left-aligned text on mobile devices for better readability
  - Updated flex alignment from `items-center` to `items-start` for mobile layouts
  - Enhanced responsive spacing and padding for mobile breakpoints
  - Improved list items with `items-start` alignment for multi-line text
- **Increased Text Sizes Across Landing Page:** Enhanced readability on all devices
  - Hero section: `text-lg sm:text-xl md:text-2xl` for main descriptions
  - Section headings: Added `lg:text-5xl` for larger desktop displays
  - Section descriptions: `text-lg md:text-xl` for better readability
  - Card content: `text-base md:text-lg` for feature descriptions
  - Feature cards in dark sections: `text-sm sm:text-base` for improved mobile readability
  - Pricing list items: `text-base md:text-lg` for clearer presentation
  - Testimonials: `text-base md:text-lg` for comfortable reading
- **Design System Update:** Updated design_rules.md with new typography standards
  - Added responsive text size guidelines for consistent design
  - Documented minimum readable sizes for mobile
  - Updated heading and body text specifications
- **Code Changes:**
  - Modified: `apps/landing/templates/landing/index.html` - Text alignment and size updates
  - Modified: `yocode/design_rules.md` - Typography guidelines update
- **Test Suite:** All 85 tests running (16 general platform tests passing)

**New in v2.31:**
- **Stripe Integration Configured:** Connected to Stripe account for payment processing
  - Account ID: <your-stripe-account-id>
  - Test mode secret key configured in .env
  - Checkout flow ready for testing
  - Webhook endpoint at /pagos/webhook/
- **Documentation Updates:**
  - nextsteps.md updated to v2.30 with comprehensive deployment guide
  - Added detailed OAuth setup instructions for Google and GitHub
  - Added Stripe purchase funnel documentation

**New in v2.27:**
- **Documentation Update:** Updated all project documentation for production deployment
  - nextsteps.md: Updated to v2.27 with complete feature list
  - README.md: Created comprehensive production deployment guide
  - PRD_YoCode_v2.md: Updated with all recent changes
  - general_test.py: Enhanced with comprehensive platform tests
- **Test Suite:** All 74 tests passing (73 PASSED, 1 non-critical warning)

**New in v2.27:**
- **AI Assistant Reminder Popup:** Non-intrusive popup to remind students about the AI assistant
  - Appears after random delay (2-5 minutes) while reading a lesson
  - Friendly message: "¿Tienes alguna duda?" with appealing design
  - One-click access to open AI chat panel
  - Session-based tracking (only shows once per lesson per session)
  - Auto-dismisses after 15 seconds if not interacted with
  - Mobile and desktop optimized with smooth animations
- **Enhanced Font Sizes:** Comprehensive typography audit and updates
  - All text now follows `text-base` (16px) minimum for accessibility
  - Updated seed_lessons.py content with proper font sizing
  - Improved readability on both mobile and desktop
- **Code Changes:**
  - Modified: `apps/content/templates/content/lesson_detail.html` - Added AI reminder popup HTML and JavaScript

**New in v2.26:**
- **AI Assistant Widget in Lessons:** Embedded floating chat assistant directly in lesson pages
  - Toggle button with pulse animation (bottom-right corner)
  - Expandable chat panel with smooth CSS transitions
  - Real-time messaging with lesson context awareness
  - Daily message limit counter display
  - Mobile-responsive design (full-width on small screens)
- **Code Changes:**
  - Modified: `apps/content/views.py` - Added AI assistant context to LessonDetailView
  - Modified: `apps/content/templates/content/lesson_detail.html` - Added 115+ lines HTML widget, 180+ lines JavaScript

**New in v2.25:**
- **Profile Page Redesign:** Updated hero section to blue gradient matching dashboard
  - Blue gradient hero (from-brand-600 to-brand-700) instead of dark slate
  - Mobile-responsive adjustments for all breakpoints
  - Fixed Spanish accents: "día", "límite"
- **Code Changes:**
  - Modified: `apps/accounts/templates/accounts/profile.html` - Hero redesign

**New in v2.24:**
- **Legal Pages for Mexico:** Complete privacy and terms pages for legal compliance
  - Privacy Notice (Aviso de Privacidad) - LFPDPPP compliant
    - Data collection disclosure, ARCO rights, cookie policy
    - Placeholders for company information
  - Terms & Conditions - PROFECO compliant
    - 7-day refund policy (per Mexican consumer law)
    - Lifetime access terms, prohibited activities
    - Liability limitations
  - Footer links added to base.html
- **Analytics Date Fix:** Admin analytics now show data from Feb 2026 platform launch
- **Spanish Accent Fixes:** Fixed accents in base.html, profile.html, password_reset_confirm.html
- **Code Changes:**
  - Created: `apps/landing/templates/landing/privacy.html`
  - Created: `apps/landing/templates/landing/terms.html`
  - Modified: `apps/landing/views.py` - Added PrivacyView, TermsView
  - Modified: `apps/landing/urls.py` - Added routes for /privacidad/, /terminos/
  - Modified: `templates/base.html` - Footer links, "Cerrar Sesión" accent fix
  - Modified: `apps/administration/views.py` - Analytics date range from Feb 2026

**New in v2.23:**
- **Mobile Optimization for Progress Summary:** Complete responsive design overhaul
  - Stats cards stack on mobile with smaller padding
  - Progress bar with responsive text sizes
  - Lesson list cards with mobile-first layout
  - Touch-friendly spacing and buttons
- **Code Changes:**
  - Modified: `apps/content/templates/content/progress_summary.html`

**New in v2.20-2.22:**
- **Design System Refinements:** Enhanced UI consistency across all pages
- **Test Suite Expansion:** Added comprehensive tests for all features
- **Bug Fixes:** Various minor fixes for edge cases

**New in v2.19:**
- **Lesson Completion UX Enhancement:** Added success modal with 2.7 second delay and progress bar animation
  - Users can now read completion message before auto-redirect to next lesson
  - Modal shows lesson completion confirmation with animated progress bar
  - Smooth transition with backdrop blur effect
- **Certificate Requirements Updated:** Changed from 80% to 100% completion requirement
  - Users must complete ALL lessons to generate certificate
  - Updated views.py validation and error messages
- **Lesson 10 Green/Success Theme:** Complete color overhaul for graduation feel
  - Hero Section: Changed from amber to emerald/green gradient
  - Graduation Section: Updated to emerald/teal theme with subtle animation
  - Section numbers: Changed from yellow/amber to blue (matching other lessons)
  - What's Next section: Updated icon colors to emerald
- **Improved Final CTA Section:** Redesigned as elegant farewell letter
  - Header banner with emerald gradient and heart icon
  - Quote styling with decorative quotation marks
  - Highlighted callout box for key message
  - Professional signature section with responsive contact buttons
  - Optimized layout for mobile and desktop
- **GitHub Link Added:** Lesson 8 "Compartir tu Dashboard" section
  - Added clickable GitHub link for account creation
- **Code Changes:**
  - Modified: `apps/content/views.py` - Certificate requirements and validation
  - Modified: `apps/content/templates/content/lesson_detail.html` - Success modal and AJAX handling
  - Modified: `apps/core/management/commands/seed_lessons.py` - Lesson 8 GitHub link, Lesson 10 colors and Final CTA redesign

**New in v2.17:**
- **Quiz Feature Removed:** Platform is now purely informational - no quiz/question functionality
  - Removed quiz URL routes from main urls.py
  - Removed quiz app from INSTALLED_APPS in settings.py
  - Removed quiz context and logic from content views.py
  - Removed quiz section from lesson_detail.html template
- **Enhanced Python and VS Code Logos in Lesson 2:**
  - Python logo now uses official brand gradient (blue to yellow) with white Python icon
  - VS Code logo now uses official blue (#007ACC) background with white icon
  - Both icons use proper SVG paths for better display quality
- **Reduced Hero Section Padding:** Decreased landing page hero section padding from py-20/py-28 to py-14/py-20
  - Reduces gap between navbar and hero content for better visual flow
- **Lesson 5 HTML Fixes:**
  - Fixed missing opening `<div>` tag at lesson content start
  - Fixed improper section nesting - Sections 3 and 4 now properly contain their content
  - Added proper spacing and closing tags between sections
- **Code Changes:**
  - Modified: `yocode/urls.py` - Removed quiz app URL include
  - Modified: `yocode/settings.py` - Removed 'apps.quiz' from INSTALLED_APPS
  - Modified: `apps/content/views.py` - Removed quiz context variable
  - Modified: `apps/content/templates/content/lesson_detail.html` - Quiz section already removed
  - Modified: `apps/landing/templates/landing/index.html` - Reduced hero padding
  - Modified: `apps/core/management/commands/seed_lessons.py` - Fixed logos, lesson 5 HTML structure

**New in v2.16:**
- **Enhanced Lesson Navigation System:** Modern, responsive navigation following light theme design rules
  - Top navigation: Card-style breadcrumb with "Mi Curso" icon, lesson number badge, quick prev/next navigation buttons
  - Bottom navigation: Professional card design with hover states, Previous/Dashboard/Next layout
  - Mobile-responsive: All elements optimized for mobile and desktop viewing
  - Design follows YoCode brand colors (brand-100, brand-600, slate palette)
- **Mobile-First Lesson Icons:** Removed "hidden md:block" from seed_lessons.py
  - Icons now visible on all screen sizes with responsive sizing (w-12 h-12 md:w-16 md:h-16)
  - Improved flex layout with gap-4 and flex-shrink-0 for consistency
- **Spanish Spelling Corrections:** Fixed accent marks and punctuation in all lessons
  - Fixed accents: útil, dominarás, está, más fácil, lógica, típica, fórmula, causó, cambiará
  - Added proper opening punctuation: ¿Qué, ¡felicidades, ¡Tu entorno está listo!
  - Fixed interrogatives: qué es, por qué, cómo, qué archivos
- **Code Changes:**
  - Modified: `apps/content/templates/content/lesson_detail.html` - Enhanced navigation
  - Modified: `apps/core/management/commands/seed_lessons.py` - Removed hidden classes, fixed Spanish text

**New in v2.15:**
- **Professional YoCode Logo Enhancement:** Enhanced certificate with professional branded logo
  - New YoCode logo with code bracket icon (< />) on rounded square background
  - Logo features shadow effect and gradient overlay for depth
  - Brand blue (#2563eb) background with white code brackets
  - "YoCode" text with tagline "Aprende a Automatizar con IA" next to logo
  - Elegant double border with corner accent squares
  - Decorative background circles matching site's blur effects
  - Enhanced verification seal with green checkmark
  - Improved decorative line with accent segment
  - Professional typography hierarchy throughout
- **Code Changes:**
  - Enhanced: `apps/content/certificate_generator.py` - Professional logo design
  - New functions: draw_yocode_logo(), draw_elegant_border(), draw_decorative_elements(), draw_verification_seal(), draw_decorative_line()
  - Logo draws rounded square with shadow, gradient overlay, and < /> code brackets

**New in v2.14:**
- **Certificate Redesign - YoCode Brand Identity:** Complete redesign matching site's design system
  - Light theme background (slate-50) matching site colors
  - Brand blue (#2563eb) for primary accents and borders
  - Accent orange (#f97316) for highlights (100% completion badge)
  - Modern Helvetica typography (cleaner than monospace)
  - Decorative blur circles matching site's background effects
  - Dual border frame (slate outer, brand-blue inner)
  - "CERTIFICADO OFICIAL" badge in header
  - Green checkmark verification badge with certificate ID
  - Large "100%" completion indicator in accent orange
  - Spanish text throughout (Se certifica que, ha completado exitosamente)
  - Professional signature section with YoCode Team
  - Footer with platform validation message
- **Code Changes:**
  - Complete rewrite: `apps/content/certificate_generator.py` - YoCode brand design
  - New colors: BRAND_100, BRAND_500, ACCENT_400, ACCENT_500, GREEN_400, GREEN_500
  - New functions: draw_decorative_circles(), draw_border_frame(), draw_badge(), draw_checkmark_badge()

**New in v2.13:**
- **Certificate Verification Badge:** Replaced QR code with verification badge for production stability
  - Removed qrcode dependency to eliminate ModuleNotFoundError in production
  - Certificate ID prominently displayed below badge
  - Verification URL (yocode.com/verificar) shown for manual verification

**New in v2.12:**
- **Enhanced Lesson Completion Navigation:** Improved user flow after marking lessons complete
  - Auto-redirect to next lesson after completion (encourages continued learning)
  - New completion success card with celebration UI and clear CTAs
  - Shows progress percentage and next lesson preview before completing
  - Special "Get Certificate" CTA when all lessons are complete
  - Improved navigation bar with Previous/Dashboard/Next controls
  - Mobile-responsive design throughout
- **Professional Certificate Redesign:** Modern, Codecademy-inspired certificate design
  - Clean white background with subtle grid pattern
  - Minimalist typography using monospace (Courier) fonts
  - Verification badge with certificate ID
  - Year badge with "Certificate of Completion" label
  - "100% completion" indicator with lesson count
  - Professional "Issued by" signature section
  - Matches YoCode design system colors (SLATE palette)
- **Code Changes:**
  - Modified: `apps/content/views.py` - Enhanced MarkLessonCompleteView with progress tracking
  - Modified: `apps/content/templates/content/lesson_detail.html` - New completion UI
  - Modified: `apps/content/certificate_generator.py` - Complete redesign with verification badge

**New in v2.11:**
- **General Test Management Command:** Created comprehensive test script for admin panel and feature verification
  - New file: `apps/core/management/commands/general_test.py`
  - Creates 5 test users with different scenarios:
    - paid_user@test.com (paid, 5 lessons completed)
    - new_paid@test.com (paid, 0 lessons)
    - unpaid_user@test.com (no access)
    - advanced_user@test.com (paid, 8 lessons completed)
    - admin_test@test.com (full admin access)
  - Simulates payment processing and lesson completion
  - Runs 8 automated feature tests covering:
    - User profile auto-creation
    - Payment access grant
    - Unpaid user restrictions
    - Lesson progress tracking
    - Admin privileges
    - AI message limits
    - Payment records
    - Lesson existence
  - Usage: `python manage.py general_test --clean`
  - All feature tests passing - ready for production testing

**New in v2.10:**
- **Registration Authentication Fix:** Fixed critical registration error for new users
  - Error: "You have multiple authentication backends configured and therefore must provide the `backend` argument"
  - Fix: Added explicit backend parameter to `login()` call in RegisterView
  - This was required due to django-allauth adding a second authentication backend
  - New users can now register and are automatically logged in
- **Accounts Test Suite:** Added comprehensive tests for authentication
  - 7 tests covering registration, login, and authenticated user redirects
  - Tests verify the multi-backend authentication works correctly
  - All tests passing - ready for production deployment

**New in v2.9:**
- **Social Login Infrastructure (Google & GitHub):** Prepared OAuth authentication system
  - Installed and configured django-allauth for social authentication
  - Added Google OAuth provider with PKCE support
  - Added GitHub OAuth provider
  - Created custom adapters (YoCodeAccountAdapter, YoCodeSocialAccountAdapter)
    - Auto-links social accounts to existing users by email
    - Populates user profile from social data (name, email)
    - Generates unique usernames from email if needed
  - Updated login page with Google and GitHub login buttons
  - Updated register page with social signup options
  - Modern button design with provider logos (SVG icons)
  - OAuth redirect configuration for post-login navigation
  - Environment variable configuration for credentials:
    - GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET
    - GITHUB_CLIENT_ID, GITHUB_CLIENT_SECRET
  - **Note:** Feature is ready for activation - add OAuth credentials to .env to enable

**New in v2.8:**
- **Lesson 9 Visual Redesign:** Applied modern visual design to "Web Scraping Etico"
  - Cyan/sky gradient hero section with web/globe icon (web-related theme)
  - Learning objectives grid with cyan checkmarks
  - Ethics warning callout with amber/yellow styling (important legal/ethical considerations)
  - Library installation cards (requests, beautifulsoup4, lxml) with hover effects
  - 3-step process visualization explaining how web scraping works
  - Terminal-style code blocks with colored headers
  - Code breakdown cards explaining requests and BeautifulSoup functions
  - Element finding reference cards (find, find_all, select, etc.)
  - Best practices cards with colored icons (delays, user agents, robots.txt)
  - Practical exercise for price monitoring across e-commerce sites
  - Dark summary section with scraping function badges
  - Next lesson CTA with graduation theme (final lesson preview)
  - Mobile-responsive design throughout
- **Lesson 10 Visual Redesign:** Applied modern visual design to "Proyecto Final Corporativo"
  - Gold/amber gradient hero section with star icon (graduation/celebration theme)
  - Congratulations banner with checkmark badge celebrating course completion
  - Skills recap grid showing all 6 mastered skills with colored icons
  - System features cards (data reading, metrics, visualizations, scheduling)
  - Complete SistemaReportes class code example with full implementation
  - Step-by-step usage guide with numbered execution flow
  - "Next Level" suggestions section (email, dashboard, scheduling, PDF exports)
  - Graduation celebration section with motivational quote
  - "What's Next" action cards (4 paths: portfolio, problems, learning, certification)
  - Final thank you CTA with community engagement
  - Mobile-responsive design throughout

**New in v2.7:**
- **Lesson 7 Visual Redesign:** Applied modern visual design to "Reportes Automaticos"
  - Emerald/teal gradient hero section (professional reporting theme)
  - Learning objectives grid with green checkmarks
  - Library installation cards (matplotlib, pandas, openpyxl) with hover effects
  - Terminal-style code blocks with colored headers
  - Code breakdown cards explaining plt functions
  - Multiple chart type sections (bar, pie, line) with examples
  - Complete report project with output preview
  - Practice exercise with numbered task list
  - AI prompt suggestion for exercise
  - Dark summary section with matplotlib function badges
  - Next lesson CTA with gradient styling
  - Mobile-responsive design throughout
- **Lesson 8 Visual Redesign:** Applied modern visual design to "Dashboards Interactivos"
  - Purple/violet gradient hero section (modern interactive theme)
  - "Why Streamlit" callout with benefits
  - Learning objectives grid with purple checkmarks
  - Library cards (streamlit, pandas, plotly) with hover effects
  - Full dashboard code example with annotations
  - Code breakdown cards (st.metric, st.sidebar, st.plotly_chart, st.dataframe)
  - Step-by-step dashboard execution guide
  - Additional widgets section with quick reference
  - Streamlit Cloud sharing guide
  - Practice exercise for inventory dashboard
  - Dark summary section with Streamlit component badges
  - Next lesson CTA with gradient styling
  - Mobile-responsive design throughout

**New in v2.6:**
- **Lesson 5 Visual Redesign:** Applied modern visual design to "Depuracion con IA"
  - Rose/red gradient hero section (debugging theme)
  - Learning objectives grid with green checkmarks
  - Interactive error type cards (SyntaxError, NameError, TypeError, IndexError) with hover effects
  - Terminal-style code examples with colored headers
  - Visual traceback breakdown with numbered steps
  - AI debugging prompt template with example response
  - Print debugging section with "bug found" callout
  - Logic errors explanation with tip callout
  - Exercise section with error hints
  - Dark summary section with error type badges
  - Next lesson CTA with gradient styling
  - Mobile-responsive design throughout
- **Lesson 6 Visual Redesign:** Applied modern visual design to "Automatizacion de Excel" (first practical lesson)
  - Orange/accent gradient hero section with "PROYECTO PRACTICO" badge
  - Learning objectives grid with green checkmarks
  - Installation command with terminal styling
  - Code breakdown cards explaining pandas functions
  - Project section with highlighted callout
  - Filter/group quick reference cards
  - Exercise with numbered task list
  - Dark summary section with function badges
  - Next lesson CTA with gradient styling
  - Mobile-responsive design throughout

**New in v2.5:**
- **Lesson 3 Visual Redesign:** Applied modern visual design to "Tu Primer Script con IA"
  - Purple/violet gradient hero section with lesson badge
  - Learning objectives grid with green checkmarks
  - Interactive prompt formula cards with gradient backgrounds
  - Good vs bad prompt comparison cards with visual indicators
  - Terminal-style code blocks with gradient headers
  - Step-by-step timeline for code execution
  - Error handling section with styled prompt examples
  - Practice exercise section with gradient styling
  - Dark summary section with key takeaways
  - Next lesson CTA with gradient styling
  - Mobile-responsive design throughout
- **Lesson 4 Visual Redesign:** Applied modern visual design to "Entendiendo el Codigo"
  - Cyan/sky gradient hero section with lesson badge
  - Learning objectives grid with green checkmarks
  - Interactive data type cards with hover effects
  - Visual concept explanations with colored badges
  - Terminal-style code examples with colored headers
  - Indentation warning with red gradient styling
  - Loop comparison cards (for vs while)
  - Practice exercise with numbered steps
  - Visual summary with concept badges
  - Mobile-responsive design throughout

**New in v2.4:**
- **Lesson 2 Visual Redesign:** Applied modern visual design to second lesson
  - Emerald/teal gradient hero section
  - Tool overview cards for Python and VS Code with hover effects
  - Platform-specific installation guides (Windows/Mac tabs)
  - Terminal-style code blocks with colored headers
  - Step-by-step visual timeline for setup
  - Color-coded troubleshooting section
  - Mobile-responsive design throughout
- **Landing Page Enhancement:** Updated landing page to match lesson visual style
  - Enhanced animated gradient hero with decorative elements
  - Animated gradient text effect for headlines
  - Stat cards with gradient backgrounds and shine effects
  - AI assistant badges with interactive hover states
  - Improved curriculum section with lesson card hovers
  - New CSS animations and transitions
  - Better mobile responsiveness

**New in v2.3:**
- **Enhanced Lesson Design:** Completely redesigned first lesson with modern visual elements
  - Gradient hero sections with brand colors
  - Interactive AI assistant cards with hover effects (ChatGPT, Claude, Gemini)
  - Visual code examples with terminal-style headers
  - Step-by-step practical exercises with visual timeline
  - Color-coded limitation awareness cards
  - Dark summary sections with key takeaways
  - Improved navigation CTAs between lessons

**New in v2.2:**
- **Video Lesson Support:** Enhanced video player component with YouTube/Vimeo URL parsing, proper embed attributes, and lazy loading
- **Lesson Resource Downloads:** Secure resource download endpoint with type-specific icons (PDF, code, template, dataset)
- **Quiz Functionality:** Complete quiz system with multiple choice questions, scoring, attempt tracking, and results review
- **Certificate Generation:** PDF certificate generation using ReportLab with course completion verification (80% threshold)
- **Certificate Verification:** Public verification page for validating certificate authenticity

**New in v2.1:**
- Enhanced landing page design with improved navbar (sticky, backdrop blur effects)
- Redesigned social proof section with icons, badges, and AI compatibility indicators
- Generalized AI references throughout the platform (ChatGPT, Claude, Gemini support)
- Improved CTAs for better conversion

**New in v2.0:** Integrated AI Assistant powered by Google Gemini to answer student questions about course content in real-time.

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
- [x] Landing page (index.html) - Full marketing page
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
