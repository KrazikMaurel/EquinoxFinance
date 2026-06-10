# Equinox Finance - Next Steps (refactor completion plan)

**Status as of this milestone:** the YoCode fork is renamed (outer folder `equinoxfinance/` + Django package `equinoxfinance/`), rebranded to Equinox Finance (emerald), has an SVG logo + Equinox-branded raster logos, one published finance lesson, a specialized financial-consultant AI agent, finance-reframed emails/landing, and a green test suite. This file lists what remains to turn it into the full production platform.

Legend: **[P1]** launch-blocking · **[P2]** important before public launch · **[P3]** polish / cleanup.

---

## 1. Curriculum: full 3-course / 15-lesson build  **[P1]**

Today there is ONE lesson (smoke-test). The product needs the full curriculum from `multilesson_prompt.md`:

- **Course 1 - Finanzas potenciadas con IA** (lessons 1-5, `lesson_type='foundation'`).
- **Course 2 - Excel + IA: domina y automatiza** (lessons 6-10, `lesson_type='practical'`).
- **Course 3 - Construye tu herramienta financiera** (lessons 11-15, `lesson_type='practical'`) building the capstone tool incrementally.
- **Capstone tool:** an intelligent financial dashboard / cash-flow + KPI calculator (Python + Streamlit/openpyxl, per `equinox_finance.md` and the allowed tool set in `lessons_desing.md §7.7`). Lesson 11 starts it; 12-15 each add a piece; lesson 15 ends with the finished tool.

Each lesson must follow `lessons_desing.md` anatomy exactly (hero with track gradient + light shade, outcomes, 3-6 steps, tip/warning, takeaway), Heroicons v2 `stroke-width="1.5"`, Spanish-MX `tú`, no em-dashes. Author in `apps/content/management/commands/seed_lessons.py`.

**Coupled work:**
- **Sequential unlocking / dashboard sections:** relabel the three dashboard course sections to the Course 1/2/3 names; confirm "complete N-1 to unlock N" still holds (re-add the navigation-flow test that was simplified in `apps/administration/tests.py::SeedLessonsPublishedTests`).
- **Lesson-guide PDF library:** `apps/content/lesson_pdf.py::_LESSON_GUIDE_CONTENT` still holds YoCode's curated content for lessons 1-21 (the downloadable per-lesson guide PDFs). Rewrite these entries to the finance curriculum. The test `apps/content/tests.py::test_curated_lesson_library_covers_all_21_lessons` pins the key set, so update keys + content together. **Until this is done, the downloadable guide for the current lesson 1 still renders YoCode "AI assistants" content.**

---

## 2. Stripe Subscriptions 299 / 599  **[P1]**

Decision was recurring subscriptions (Básico $299/mes, Pro $599/mes). Currently only display constants exist (`SUBSCRIPTION_BASIC_*` / `SUBSCRIPTION_PRO_*` in `settings.py`) and the inherited one-time Checkout is repriced to $599. To finish (per `P_Equinox.md §2.6`):

- `mode='subscription'` Stripe Checkout with two prices/products.
- Hosted customer portal for plan changes / cancellation.
- Webhooks: `invoice.paid`, `invoice.payment_failed`, `customer.subscription.deleted` -> update access (`UserProfile.has_paid` / access-expiry logic in `apps/payments` + `apps/accounts`).
- Update the access gate so Básico vs Pro can gate content tiers if desired.
- Landing/pricing + email copy: switch the one-time "pago único" framing to monthly tiers (currently the landing/emails still say "pago único"/"acceso de por vida").

---

## 3. Marketing studio finance reframe  **[P2]**

`apps/marketing/` (the in-platform content/image/sales-sheet/event-brochure generator) still carries YoCode branding and "build software with AI" content (~80 references across `content_service.py`, `event_service.py`, `image_service.py`, `html_image_service.py`, `prompts.py`, `sales_service.py`, templates, and model defaults).

- Reframe the generator prompts and default copy to finance (`apps/marketing/prompts.py` and the service modules).
- Default hashtags `#YoCode` -> `#EquinoxFinance` (`apps/marketing/models.py` defaults + `tests.py` fixtures).
- The event **brochure PDF brand mark** renders a hardcoded `yocode.mx` (asserted by `apps/marketing/tests.py:589`) - switch to `equinoxfinance.mx` in the brochure generator and the test.
- Sales-sheet / image-studio templates under `apps/marketing/templates/marketing/` still use YoCode framing.

---

## 4. Franchise / MVP business pages - decide keep vs remove  **[P2]**

`apps/landing/templates/landing/franchise.html` and `mvp.html` (plus their forms, services, emails, and the franchise/MVP admin tabs) are YoCode's **agency business model** (licensing the platform / building MVPs for clients), with USD pricing ($2,500 / $6,500 / $15,000 / $3,999). This is unrelated to teaching finance with AI.

- **Decide:** remove these pages/flows for Equinox Finance, or repurpose them (e.g., "Equinox para empresas" B2B training). If removing, also remove the franchise/MVP routes, forms (`apps/landing/forms.py`), proposal services (`proposal_service.py`, `mvp_proposal_service.py`), the related emails, and admin tabs, and update their tests.
- These pages still contain coding/agency copy and USD prices that were intentionally left untouched in this pass.

---

## 5. Brand assets cleanup  **[P3]**

- New: `static/images/logo-mark.svg`, `logo-primary.svg` (wired to favicon + nav/footer). `logo-primary.png` and `yocodemx-black.png` were regenerated as Equinox-branded rasters (used by emails + certificates) via Pillow.
- **Rename the certificate logo file:** `static/images/yocodemx-black.png` still has the YoCode filename (referenced in `apps/content/certificate_generator.py::draw_yocode_logo`, line ~106). Rename the file to e.g. `logo-wordmark-black.png` and update the path + the function name `draw_yocode_logo` -> `draw_brand_logo`.
- Delete now-unused YoCode rasters if confirmed unreferenced: `yocodemx.png`, `logo-black-2026-02-13.png`, `logo-primary-2026-02-13.png`, `logo-primary-trans.png`.
- Optional: commission/produce a designed logo to replace the Pillow-rendered PNGs (the SVG is the source of truth).

---

## 6. Internal code identifiers and docs  **[P3]**

Not user-facing, left intentionally to avoid churn, but rename for a fully clean codebase:
- Class names: `YoCodeAccountAdapter`, `YoCodeSocialAccountAdapter` (`apps/accounts/adapters.py` + `settings.AUTHENTICATION` + tests), `YoCodeLoginRequiredMixin` (`apps/core/mixins.py`, imported across apps).
- Docstrings/comments mentioning "YoCode" in `apps/*/` (adapters, mixins, security_middleware, scheduler, test docstrings, `general_test.py`).
- Inherited design/spec docs keep YoCode naming on purpose (base reference): `PRD_YoCodeV3.md`, `PRD_YoCode.md`, `design_rules.md`, `lessons_desing.md`, `email_design.md`, `pdf_desing.md`, `Brand*.md`, `Yocode_agent.md`. Create Equinox-specific versions only where they diverge (we already have `PRD_EquinoxFinance.md`).

---

## 7. Secrets, domain, deploy  **[P1]**

Human-only (never committed). In `.env`:
- Fresh 50-char `SECRET_KEY`; `DEBUG=False` for production; `SITE_URL=https://equinoxfinance.mx`.
- Real Stripe keys + webhook secret (live, once subscriptions are built).
- A real `admin@equinoxfinance.mx` mailbox, then set `EMAIL_HOST_USER` / `EMAIL_HOST_PASSWORD` / `ADMIN_EMAIL` (today they still use the working `admin@yocode.mx` Gmail so dev email sends).
- `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` if Google social login is wanted.

Deploy: new PythonAnywhere app (or VPS) + domain, `pip install -r requirements.txt`, `collectstatic`, `migrate`, `seed_lessons`, `createsuperuser`.

---

## 8. Verification checklist before "ready to test"

- [x] `python manage.py check` clean (only CKEditor warning).
- [x] `python manage.py migrate` + `seed_lessons` succeed from the renamed `equinoxfinance/` path.
- [x] Full test suite green.
- [x] No "yocode" Python module path remains (`equinoxfinance.settings` everywhere); no user-visible "YoCode" in templates.
- [x] SVG logo + emerald palette across site and emails; emails use the new logo + emerald header.
- [ ] (after curriculum) walk landing -> register -> grant access -> dashboard (3 courses) -> lessons -> AI assistant -> certificate -> marketing studio.
- [ ] (after subscriptions) Stripe Checkout (subscription) + portal + webhooks verified in Stripe test mode.

---

## Quick how-to (local run)

```powershell
cd C:\Users\carlo\OneDrive\Desktop\Equinox_Finance\equinoxfinance
..\venv\Scripts\Activate.ps1
python manage.py migrate
python manage.py seed_lessons
python manage.py createsuperuser
python manage.py runserver
```
Then grant your user access in `/administracion/` and walk the flow.
