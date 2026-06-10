# Prompt — Multi-Course Vertical Platform (paste into Claude Code)

**Naming note:** you asked to save this in `singlelesson_prompt.md`; since that name already holds the single-lesson prompt, this multi-lesson prompt is saved as `multilesson_prompt.md` (rename if you prefer).

**How to use:** manually copy the complete `yocode` folder, rename it (e.g. `equinox-finanzas`), open it in Claude Code, fill in the PARAMETERS block, and paste this whole prompt. It produces a full, rebranded vertical platform with **3 sequential courses (15 lessons) that culminate in the user building a real industry tool**, on the complete YoCode infrastructure. This is the production version of `singlelesson_prompt.md`.

---

## PROMPT (copy from here down)

You are working **inside a fresh copy of the YoCode platform** (Django + SQL + Gemini instructional hub). Turn this copy into a complete, rebranded, multi-course vertical platform for a specific industry, **reusing 100% of the existing infrastructure**. Do NOT rebuild anything that already exists.

### CONTEXT YOU MUST READ FIRST
- `PRD_YoCodeV3.md` — the full stack (apps, models, the Gemini assistant, auth, Stripe, settings, lesson seeding, marketing engine, PDF generators).
- `lessons_desing.md` — MANDATORY lesson-HTML rules (anatomy, hero gradient/track contract, callouts, tone, no em-dashes, mobile rules).
- `design_rules.md` — site design system. `pdf_desing.md` — PDF rules (inherited as-is).
- `P_Equinox.md` — the vertical blueprint (the 3-course structure and the per-vertical framework). `Finance_Equinox.md` — the business model.

### PARAMETERS (the human fills these in)
- PLATFORM_NAME: e.g. "Equinox Finanzas"
- DOMAIN: e.g. "equinoxfinance.mx"
- INDUSTRY / NICHE + TARGET_AUDIENCE: e.g. "finanzas; contadores, analistas, dueños de PyME, estudiantes en México"
- BRAND_ACCENT: a Tailwind color family distinct from YoCode's blue/orange (e.g. `emerald`, `cyan`, `violet`).
- COURSE_1 (industry + AI): name + 5 lesson topics. e.g. "Finanzas potenciadas con IA".
- COURSE_2 (the workhorse skill, e.g. Excel/data/automation): name + 5 lesson topics. e.g. "Excel + IA: domina y automatiza".
- COURSE_3 (build THE industry tool — the capstone): name + 5 lesson topics that incrementally build one real tool. e.g. "Construye tu herramienta financiera" → a cash-flow / amortization / KPI calculator.
- CAPSTONE_TOOL: the exact tool the user finishes with (e.g. "una calculadora de flujo de efectivo con tablero de KPIs").
- PRICING: tiers + Stripe mode. Default: keep the inherited one-time checkout for v1; if recurring is requested, implement Stripe Subscriptions (299 Básico / 599 Pro) per `P_Equinox.md §2.6`.

### YOUR GOAL
A production-ready vertical platform where: the landing sells {INDUSTRY}; users progress through **3 courses = 15 lessons** (each built to `lessons_desing.md`), with sequential unlocking as the base platform already does; Course 3 ends with the user having built {CAPSTONE_TOOL}; the AI assistant is specialized for {INDUSTRY}; and **all inherited infrastructure (auth, admin, payments, notifications, assistant, marketing studio, certificates, PDFs) works unchanged**.

### WHAT YOU INHERIT — DO NOT REBUILD
Keep and reuse exactly as-is: `apps/accounts` (auth/registration/password-reset), `apps/administration` (admin panel incl. the AI lesson generator and the marketing studio entry), `apps/payments` (Stripe), `apps/notifications`, `apps/assistant` (Gemini chat), `apps/marketing` (content/image/sales-PDF/event generators), `apps/content` (Lesson model, dashboard, certificates), `apps/core`. Touch ONLY what is listed under TASKS.

### TASKS (in order)
1. **Rebrand** (same small file set as the single-lesson flow):
   - `yocode/settings.py`: `PROJECT_NAME='{PLATFORM_NAME}'`, `PROJECT_VERSION='1.0'`, pricing constants if used. `SITE_URL=https://{DOMAIN}` in `.env` (note the secrets the human must set).
   - Brand `accent`/`brand` Tailwind tokens (tailwind config in `templates/base.html` and/or `static/css/custom.css`) → {BRAND_ACCENT}; keep semantic colors.
   - Logo in `static/images/`; if no new asset, swap the visible "YoCode" wordmark to "{PLATFORM_NAME}". Never crash on a missing asset.
   - Landing (`apps/landing/templates/landing/index.html`) + legal pages + footer/email brand strings → {INDUSTRY}/{PLATFORM_NAME}. Preserve structure, design system, mobile + desktop responsiveness.
2. **Author the 3-course curriculum (15 lessons)** in `apps/content/management/commands/seed_lessons.py`:
   - Remove YoCode's lessons. Create 15 lesson dicts:
     - **Course 1 → lessons 1-5** (`lesson_type='foundation'`), **Course 2 → lessons 6-10** (`lesson_type='practical'`), **Course 3 → lessons 11-15** (`lesson_type='practical'`, the capstone build, indigo/{BRAND_ACCENT}-dark track).
     - Each lesson: unique `number`, auto `slug`, `title`/`subtitle`/`description`, non-empty `ai_context` (2-3 sentences), `estimated_duration` ∈ [25,50], `status='published'`.
     - Each `content` = full HTML body per `lessons_desing.md §1` anatomy: `prose` wrapper → HERO (track gradient + matching light shade + icon-glass + estimated time) → WHAT YOU'LL LEARN (2-4 concrete artifacts) → 3-6 STEP cards (verb-phrase headings, track-gradient number badges) → at least one TIP/WARNING callout → TAKEAWAY band. Use prompt/code blocks where the lesson teaches a prompt or Python snippet. Heroicons v2, `stroke-width="1.5"`, `aria-hidden`, Spanish-MX `tú`, NO em-dashes, `p-5 md:p-7`, `overflow-x-auto` code, `ml-0 md:ml-16` sub-blocks.
     - **Course 3 must be a continuous build:** lesson 11 starts {CAPSTONE_TOOL}, lessons 12-15 each add a piece, and the final TAKEAWAY confirms the finished tool. Tools mentioned limited to the allowed set in `lessons_desing.md §7.7` (ChatGPT/Claude/Gemini, VS Code, Excel/Sheets, Word/Docs, WhatsApp, Netlify Drop, Squoosh, Python with openpyxl/reportlab/requests/Streamlit).
   - **Dashboard:** relabel the three course sections to {COURSE_1/2/3} names with their track gradients; keep sequential unlocking (complete N-1 to unlock N) as the base platform implements it. (You may use `apps/content/views.py::OPERATIONAL_LESSON_NUMBERS` / track logic to group the courses.)
   - Tip: you may draft each lesson with the inherited **AI lesson generator** (`/administracion/lecciones/crear/` → "Generar con IA") and then hand-refine into `seed_lessons.py`, but the committed source of truth is `seed_lessons.py`.
3. **Specialize the AI assistant:** set `AIAssistantConfig.system_prompt` to the {INDUSTRY} domain ("Eres el asistente de {PLATFORM_NAME}…, ayudas a {TARGET_AUDIENCE} a construir {CAPSTONE_TOOL} y a dominar {INDUSTRY} con IA, en español de México"). Context builder auto-includes all 15 lessons. Keep `gemini-2.0-flash`.
4. **(If recurring billing requested) Stripe Subscriptions:** implement `mode='subscription'` Checkout + hosted customer portal + webhooks (`invoice.paid`, `invoice.payment_failed`, `customer.subscription.deleted`) at 299/599, per `P_Equinox.md §2.6`. Otherwise leave the inherited one-time checkout.
5. **Boot clean:** delete copied `db.sqlite3`; `migrate` → `seed_lessons` → document superuser creation.
6. **Verify (front + back):**
   - `python manage.py check` passes (CKEditor warning OK).
   - `python manage.py test` — **update** the YoCode content/branding test assertions to the new 15 lessons + brand; KEEP all auth/payments/assistant/marketing/PDF coverage. All tests pass.
   - Smoke-render: landing, dashboard (3 course sections), each of a few lesson detail pages, the certificate flow, and the assistant page → all 200. Confirm sequential unlocking works and Course 3's final lesson presents the finished {CAPSTONE_TOOL}.
   - Run the per-vertical PRD step: generate `PRD_{PLATFORM_NAME}.md` documenting only what differs from `PRD_YoCodeV3.md` (brand, audience, the 3-course curriculum + capstone, the specialized agent prompt, pricing) and linking back to the base PRD.

### DELIVERABLE / REPORT
Report: files changed; the 15-lesson outline (3 courses) and that each passes the `lessons_desing.md` checklist; the capstone tool the user ends with; confirmation auth/admin/payments/assistant/marketing/PDFs are intact; the test result (`Ran N tests … OK`); the generated `PRD_{PLATFORM_NAME}.md`; and the exact commands the human must run to set secrets and create a superuser before launch.

### GUARDRAILS
- Reuse, don't rebuild. Stop if you start rewriting auth/payments/admin.
- Follow `lessons_desing.md` + `design_rules.md` exactly; every view mobile AND desktop.
- Spanish (Mexico), informal `tú`, zero em-dashes.
- Sequential, coherent curriculum: Course 1 → 2 → 3 build on each other; Course 3 ships a real tool.
- No new dependencies; never crash on a missing asset.
