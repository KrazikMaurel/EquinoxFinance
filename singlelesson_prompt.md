# Prompt — Single-Lesson Boilerplate Platform (paste into Claude Code)

**How to use:** manually copy the complete `yocode` folder, rename it (e.g. `equinox-<vertical>`), open it in Claude Code, fill in the PARAMETERS block below, and paste this whole prompt. It produces a working, rebranded platform with ONE published lesson, on the full YoCode infrastructure. Use it to smoke-test that a new vertical boots end to end before you write a full curriculum (see `multilesson_prompt.md` for the full course).

---

## PROMPT (copy from here down)

You are working **inside a fresh copy of the YoCode platform** (a Django + SQL + Gemini "instructional hub" boilerplate). Your job is to turn this copy into a new, rebranded, single-lesson learning platform for a specific industry, **reusing 100% of the existing infrastructure**. Do NOT rebuild anything that already exists.

### CONTEXT YOU MUST READ FIRST
Before touching code, read these files in this repo to learn the architecture and the rules:
- `PRD_YoCodeV3.md` — the full stack: apps (`accounts`, `core`, `landing`, `content`, `payments`, `administration`, `notifications`, `assistant`, `marketing`), data models, the Gemini AI assistant, auth, Stripe, settings, and how lessons are seeded.
- `lessons_desing.md` — the MANDATORY lesson-HTML design rules (anatomy, hero gradient contract, callouts, Spanish-MX tone, no em-dashes, mobile rules).
- `design_rules.md` — site-wide design system (Heroicons v2, `stroke-width="1.5"`, `icon-glass`, color tokens).
- `pdf_desing.md` — PDF rules (only relevant if you touch PDFs; you inherit them as-is).

### PARAMETERS (the human fills these in before running)
- PLATFORM_NAME: e.g. "Equinox Finanzas"
- DOMAIN: e.g. "equinoxfinance.mx"
- INDUSTRY / NICHE: e.g. "finanzas para profesionales y dueños de negocio"
- TARGET_AUDIENCE: e.g. "contadores, analistas financieros, dueños de PyME, estudiantes de finanzas en México"
- BRAND_ACCENT: a Tailwind color family for the brand accent (e.g. `emerald`, `cyan`, `violet`) — pick one that is NOT YoCode's default blue/orange so it feels distinct.
- LESSON_TOPIC: the single lesson to build, e.g. "Usa la IA para crear un presupuesto mensual en minutos"
- PRICE_DISPLAY + PRICE_CENTS + CURRENCY: e.g. "$299", 29900, "MXN" (keep the inherited one-time Stripe checkout for this smoke test; recurring billing is a separate task, see `P_Equinox.md §2.6`).

### YOUR GOAL
A running, rebranded platform where: the landing page reflects {INDUSTRY}; a paid/trial user sees ONE published lesson built to `lessons_desing.md`; the AI assistant answers in-domain for {INDUSTRY}; and **auth, the admin panel, payments, notifications, the marketing studio, certificates and PDF generators all still work unchanged**.

### WHAT YOU INHERIT — DO NOT REBUILD
Keep and reuse exactly as-is: user registration/login/password-reset (`apps/accounts`), the admin panel (`apps/administration`), Stripe checkout + webhooks (`apps/payments`), email/notifications (`apps/notifications`), the Gemini chat assistant (`apps/assistant`), the marketing engine (`apps/marketing`), certificates and all PDF generators, the core mixins/rate-limiting/CSP (`apps/core`). Touch ONLY what is listed under TASKS.

### TASKS (do them in order)
1. **Rebrand (small, known set of files):**
   - `yocode/settings.py`: set `PROJECT_NAME='{PLATFORM_NAME}'`, reset `PROJECT_VERSION='1.0'`. Set `COURSE_PRICE_*` / pricing constants to {PRICE_*} if present.
   - `.env`: do NOT commit secrets; if a `.env` exists, set `SITE_URL=https://{DOMAIN}` and `PROJECT_NAME`. (Generating a real SECRET_KEY / Stripe keys is the human's job; note what they must set.)
   - Brand color tokens: wherever the `brand`/`accent` Tailwind tokens are defined (the tailwind config block in `templates/base.html` and/or `static/css/custom.css`), point the primary accent to {BRAND_ACCENT}. Keep semantic tokens (success green, warning amber, etc.) intact.
   - Logo: the brand logo lives in `static/images/` (`logo-primary-*.png`, `yocodemx.png`). If the human has not dropped a new logo, leave the files but replace the visible wordmark text "YoCode" with "{PLATFORM_NAME}" in templates; otherwise reference the new logo. Never crash on a missing asset.
   - Landing copy: rewrite `apps/landing/templates/landing/index.html` hero + value props for {INDUSTRY} and {TARGET_AUDIENCE}. Update footer/brand strings and the legal pages (`privacy.html`, `terms.html`) names to {PLATFORM_NAME}. Keep the structure, design system, and responsiveness.
2. **Replace the curriculum with ONE lesson:**
   - In `apps/content/management/commands/seed_lessons.py`, remove the YoCode lessons and define a SINGLE lesson dict:
     - `number=1`, `lesson_type='foundation'`, `status='published'`, `estimated_duration` in [25,50], unique `slug` auto-generated.
     - `title`, `subtitle`, `description` for {LESSON_TOPIC}.
     - `ai_context`: 2-3 sentences summarizing the lesson for the AI tutor (must be non-empty).
     - `content`: the full lesson HTML body following `lessons_desing.md §1` anatomy EXACTLY: outer `<div class="prose prose-slate max-w-none">`, then HERO (gradient + icon-glass + estimated time), WHAT YOU'LL LEARN (2-4 concrete outcomes), 3-6 STEP cards, at least one TIP/WARNING callout, and a TAKEAWAY band. Use the {BRAND_ACCENT}-appropriate hero gradient + matching light shade. Heroicons v2 paths, `stroke-width="1.5"`, `aria-hidden` on decorative svg, Spanish-MX informal `tú`, NO em-dashes, `p-5 md:p-7`, `ml-0 md:ml-16` sub-blocks.
   - Keep the dashboard working with a single lesson (it should render one course card).
3. **Specialize the AI assistant:**
   - Set `AIAssistantConfig.system_prompt` (seed it in `seed_lessons.py` or a small data migration / admin step) to a domain prompt: "Eres el asistente de {PLATFORM_NAME}, ayudas a {TARGET_AUDIENCE} a {INDUSTRY} con IA, en español de México…". The context builder already feeds it the published lesson(s), so it becomes on-domain automatically. Keep `model_name='gemini-2.0-flash'`.
4. **Boot a clean instance:**
   - Remove any copied `db.sqlite3`; run `python manage.py migrate`, then `python manage.py seed_lessons`, then create a superuser path (document the command, do not hardcode a password).
5. **Verify it actually works (front + back):**
   - `python manage.py check` must pass (CKEditor end-of-life warning is acceptable).
   - Run `python manage.py test`. The YoCode suite has tests that assert YoCode-specific lessons/branding; **update those assertions** to match the new platform's single lesson + brand (do NOT delete whole test classes for auth/payments/assistant/marketing — keep their coverage; only fix the content/branding expectations). All tests must pass.
   - Smoke-check by rendering: the landing page, the dashboard (one lesson), and the lesson detail page all return 200; the AI assistant page loads for a paid/trial user.

### DELIVERABLE / REPORT
When done, report: the files changed, the lesson you created (title + that it passes the `lessons_desing.md` checklist), confirmation that auth/admin/payments/assistant/marketing are untouched and working, the test result (`Ran N tests … OK`), and the exact commands the human must run to set secrets (SECRET_KEY, Stripe keys, GEMINI_API_KEY, SITE_URL) and create a superuser before going live.

### GUARDRAILS
- Reuse, don't rebuild. If you find yourself rewriting auth/payments/admin, stop.
- Follow `lessons_desing.md` and `design_rules.md` exactly; optimize every view for mobile AND desktop.
- Spanish (Mexico), informal `tú`, no em-dashes anywhere.
- Never break on a missing logo/asset (fall back to the wordmark text).
- Do not invent new dependencies; everything you need is already in `requirements.txt`.
