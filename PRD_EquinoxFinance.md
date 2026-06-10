# PRD - Equinox Finance (vertical of the YoCode platform)

**Version:** 1.0 (smoke-test milestone)
**Base architecture:** inherits everything in [PRD_YoCodeV3.md](PRD_YoCodeV3.md). This document records ONLY what differs for the Equinox Finance vertical. When something is not mentioned here, the base PRD is authoritative.

---

## 1. What Equinox Finance is

An AI-powered learning platform that teaches finance professionals and business owners to structure, automate and analyze their numbers with AI, and to build their own financial dashboard. It is a rebranded fork of the YoCode instructional-hub boilerplate: same apps, auth, admin, Stripe, Gemini assistant, notifications, marketing engine, certificates and PDF generators, with a finance curriculum and a specialized financial-consultant AI agent.

- **Industry / niche:** finanzas potenciadas con IA.
- **Target audience:** contadores, analistas financieros, dueños de PyME, administradores de condominios, estudiantes de finanzas en Mexico.
- **Language / tone:** Spanish (Mexico), informal `tu`, zero em-dashes (inherited rule, see `lessons_desing.md` / `design_rules.md`).

## 2. Brand (differs from base)

| Item | YoCode (base) | Equinox Finance |
|------|---------------|-----------------|
| `PROJECT_NAME` (settings.py) | `YoCode.mx` | `Equinox Finance` |
| `PROJECT_VERSION` | 3.87 | 1.0 |
| Primary Tailwind `brand` scale (`templates/base.html`) | blue (`#2563eb` family) | emerald (`#10b981` / `#059669` family) |
| `accent` scale | orange | orange (kept; warm CTA + matches email CTA hex) |
| Wordmark | `yocodemx.png` logo image | text wordmark "Equinox" + "Finance" (emerald), with an emerald chart glyph. No logo asset yet: see §6. |
| Domain | yocode.mx | equinoxfinance.mx (set `SITE_URL` in `.env`) |

Semantic colors (success green, warning amber, error red, info blue) are unchanged.

## 3. Pricing (recurring subscriptions 299 / 599 — implemented)

- **Model:** recurring subscription, Básico **$299 MXN/mes** and Pro **$599 MXN/mes**.
- **Implemented (this build):** `mode='subscription'` Stripe Checkout with a two-tier selector (`apps/payments`), a hosted **customer billing portal** (`/pagos/portal/`, linked from the profile page), and subscription **webhooks** (`checkout.session.completed`, `invoice.paid`, `invoice.payment_failed`, `customer.subscription.updated`, `customer.subscription.deleted`). Access stays gated on `UserProfile.has_paid`: paying states (`active`/`trialing`) grant access, terminal states (`canceled`/`unpaid`/`incomplete_expired`) revoke it; a single failed payment only marks `past_due` (Stripe retries). New profile fields: `subscription_plan`, `subscription_status`, `stripe_subscription_id`, `subscription_current_period_end`.
- **Settings:** plan slug → Stripe Price id via `SUBSCRIPTION_PLANS` (`settings.py`); set `STRIPE_PRICE_BASIC` / `STRIPE_PRICE_PRO` in `.env` to the two recurring Price ids created in the Stripe Dashboard. When unset (local dev), Checkout creation fails gracefully with a generic error and grants no access.
- **Production checklist:** create the two monthly recurring Prices in Stripe, set the two `STRIPE_PRICE_*` env vars, configure the webhook endpoint (`/pagos/webhook/`) to send the five events above, and enable the Billing customer portal in the Stripe Dashboard.
- **Copy follow-up:** the purchase flow (checkout page + profile billing card) now uses monthly framing; some public landing/FAQ/email copy still says "pago único / acceso de por vida" and needs a monthly-subscription pass (see §6).

## 4. Curriculum (differs from base)

`apps/core/management/commands/seed_lessons.py` was replaced. Current smoke-test curriculum:

- **Lesson 1 (foundation, published, 35 min):** "Ordena y concilia tus finanzas con IA en minutos." Hero -> outcomes -> 4 steps (reunir movimientos, clasificar con prompt, conciliar duplicados/cargos raros, mini tablero de 3 KPIs) -> tip/warning -> takeaway. Built to `lessons_desing.md §1` anatomy, Fundamentos track gradient (now emerald), Heroicons v2, `stroke-width="1.5"`, no em-dashes.

**Full build (planned, see `multilesson_prompt.md`):** 3 sequential courses = 15 lessons:
1. Finanzas potenciadas con IA (lessons 1-5).
2. Excel + IA: domina y automatiza (lessons 6-10).
3. Construye tu herramienta financiera (lessons 11-15) culminating in the capstone tool.

**Capstone tool (planned):** an intelligent financial dashboard / cash-flow + KPI tool the user builds in Course 3 (Python with openpyxl/Streamlit, within the allowed tool set), aligned with `equinox_finance.md`.

## 5. AI assistant (differs from base)

`AIAssistantConfig.system_prompt` is seeded by `seed_lessons.py` as **Equinox Finance IA**, an advanced financial consultant for the target audience. It guides users to structure balance sheets, income statements and cash flows, clean/reconcile bank movements, detect duplicates and anomalies, and build a KPI dashboard. Spanish-MX, defines jargon, warns against sharing sensitive account data with public AI, and disclaims binding fiscal/legal advice. Model `gemini-2.0-flash` (unchanged). Context builder auto-includes published lessons.

## 6. Known follow-ups (not done in the smoke test)

1. **Stripe Subscriptions 299/599 — DONE in code** (see §3). Remaining: create the recurring Prices + set `STRIPE_PRICE_*`, configure the production webhook + Billing portal, and finish the **monthly-copy pass** on the public landing pricing section, FAQ pricing answer, and the notification email templates (they still say "pago único / acceso de por vida"; the checkout page and profile billing card are already converted).
2. **Full 15-lesson curriculum + capstone** (see §4).
3. **Logo asset:** drop a real Equinox Finance logo into `static/images/` and point the favicon (`logo-primary.png`) + email CID logo at it. Until then, the nav/footer use a text wordmark and the certificate/email logo image still renders the inherited art.
4. **Email + certificate + lesson-guide-PDF body copy:** brand strings and the course price are rebranded, but some narrative copy still uses YoCode-era "build software with AI" framing (dashboards/web pages) instead of finance framing. The curated lesson-guide PDF library (`apps/content/lesson_pdf.py::_LESSON_GUIDE_CONTENT`) and the marketing brochure brand mark still carry YoCode content and need a finance pass.
5. **Admin email recipient:** `ADMIN_EMAIL` / `EMAIL_HOST_USER` still point at the working `admin@yocode.mx` Gmail; switch to an `admin@equinoxfinance.mx` mailbox in `.env` once it exists.

## 7. Verification status (smoke test)

- `python manage.py check`: clean (CKEditor end-of-life warning only).
- `python manage.py seed_lessons`: creates published Lesson 1 + configures the finance assistant.
- Public pages (landing, FAQ, privacy, terms) render 200; landing shows the Equinox Finance brand, emerald palette and $599 pricing, with no "YoCode" leftover. Gated pages correctly redirect unpaid users to `/pagos/checkout/` (payments access control intact).
- Test suite updated for the new brand/price/curriculum (see the build report). Inherited auth/payments/assistant/marketing/PDF coverage kept.
