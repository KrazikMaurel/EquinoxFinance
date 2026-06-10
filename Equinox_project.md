# Equinox Project — How to Spin Up New Vertical Platforms (Master Runbook)

**Purpose:** the single instruction file for building new AI-powered learning platforms ("verticals") by forking the complete YoCode infrastructure. It tells **the human operator** exactly what to do and tells **Claude Code** exactly how to do it, using the two ready-made prompts.

**Read this once, then follow Part 1 every time you create a vertical.**

---

## 0. The document map (what each file is for)

| File | Role |
|------|------|
| `Equinox.md` | The strategic brief: verticalization thesis + the 10 niche directions. |
| `Finance_Equinox.md` | The business case + 6-month financial model + per-niche framework. |
| `P_Equinox.md` | The build-approach decision (fork-first → consolidate) + the 3-course vertical blueprint + the copy-and-rename runbook. |
| **`Equinox_project.md`** (this file) | The master runbook: how to actually run a build with the prompts. |
| `singlelesson_prompt.md` | Paste-into-Claude-Code prompt to build a **1-lesson** rebranded platform (validation/smoke test). |
| `multilesson_prompt.md` | Paste-into-Claude-Code prompt to build a **3-course / 15-lesson** production vertical with a capstone tool. |
| `PRD_YoCodeV3.md` | The inherited architecture (apps, models, Gemini assistant, auth, Stripe, settings, lesson seeding, marketing engine, PDFs). |
| `design_rules.md`, `lessons_desing.md`, `pdf_desing.md` | The non-negotiable design rules the new platform must obey. |

**Mental model:** YoCode is a **factory boilerplate**. Each vertical is a *copy* of the factory, rebranded, with a new `seed_lessons.py` curriculum and a specialized AI agent. Auth, admin, payments, notifications, the Gemini assistant, the marketing studio, certificates and PDF generators are inherited unchanged. The prompts automate the rebrand + curriculum + verification; you provide the parameters, the secrets, and the deploy.

---

## 1. THE HUMAN OPERATOR — step-by-step (do this every build)

### Step 1 — Copy the YoCode folder into a clean fork
Copy the whole `yocode` folder to a new sibling folder named for the vertical. **Exclude runtime/local state** so the fork boots clean.

PowerShell (Windows), from the folder that contains `yocode`:
```powershell
# robocopy mirrors the tree but skips local state (db, media files, caches, git, venv)
robocopy .\yocode .\equinox-finanzas /E /XD __pycache__ .git venv media\marketing media\lessons /XF db.sqlite3 db.sqlite3.* *.pyc
```
Then inside the new fork: keep `media/` as an EMPTY folder (Django needs it), and confirm there is **no** `db.sqlite3`.

> If you prefer manual copy: copy everything, then delete in the copy: `db.sqlite3` (+ `.bak`), the contents of `media/`, every `__pycache__`, `.git/`, and `venv/`.

### Step 2 — Create a fresh virtual environment + install deps
```powershell
cd .\equinox-finanzas
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Step 3 — Create a `.env` (secrets are YOURS to set, never Claude's)
Copy `.env.example` to `.env` and set, at minimum:
```
SECRET_KEY=<a fresh 50-char random key>
DEBUG=True              # for local build; False in production
SITE_URL=https://equinoxfinanzas.mx
PROJECT_NAME=Equinox Finanzas
GEMINI_API_KEY=<your key>      # can reuse the YoCode key
# Stripe (test keys to start)
STRIPE_PUBLIC_KEY=pk_test_...
STRIPE_SECRET_KEY=sk_test_...
STRIPE_WEBHOOK_SECRET=whsec_...
# Email (can reuse the Workspace)
EMAIL_HOST_USER=...
EMAIL_HOST_PASSWORD=...
```
**Why this matters:** `SITE_URL` must be the real domain or password-reset and email links break (`PRD_YoCodeV3.md §5`). Claude Code will NOT set secrets; it only tells you which ones to set.

### Step 4 — Decide single-lesson vs multi-course (see Part 3) and fill the PARAMETERS
Open the chosen prompt file (`singlelesson_prompt.md` or `multilesson_prompt.md`) and fill in its PARAMETERS block: platform name, domain, industry, target audience, brand accent color, the lesson/course topics, the capstone tool, and pricing.

### Step 5 — Run Claude Code with the prompt
Open Claude Code **inside the new fork folder** and paste the entire prompt (PARAMETERS already filled). Claude Code will rebrand, write the new `seed_lessons.py`, specialize the AI agent, boot a clean DB, run the tests, and report back. Review its report.

### Step 6 — Set up the local instance (commands Claude tells you to run)
```powershell
python manage.py migrate
python manage.py seed_lessons
python manage.py createsuperuser
python manage.py runserver
```
Open `http://127.0.0.1:8000/` and walk the flow: landing → register → (grant yourself access in `/administracion/`) → dashboard → lesson(s) → AI assistant → marketing studio.

### Step 7 — Verify it works (front + back)
- `python manage.py check` clean (CKEditor warning is fine).
- `python manage.py test` → `OK`.
- The landing reflects the new industry; lessons render per `lessons_desing.md`; the AI agent answers in-domain.

### Step 8 — Deploy
New PythonAnywhere app (or VPS) + the domain. Set production `.env` (DEBUG=False, real Stripe keys, real SITE_URL). `collectstatic`, `migrate`, `seed_lessons`, create superuser. Point the in-fork marketing studio at the vertical to mass-produce launch content.

---

## 2. CLAUDE CODE — standing instructions (the role you play on every build)

You are operating **inside a fresh copy of the YoCode platform** to produce a new rebranded vertical. The pasted prompt (`singlelesson_prompt.md` or `multilesson_prompt.md`) is your task spec; these are the standing rules that always apply.

1. **Read before you write.** Read `PRD_YoCodeV3.md`, `lessons_desing.md`, `design_rules.md`, `pdf_desing.md` (and `P_Equinox.md` for the multi build). Understand the apps and the lesson anatomy before changing anything.
2. **Reuse, never rebuild.** Auth (`apps/accounts`), admin (`apps/administration`), Stripe (`apps/payments`), notifications, the Gemini assistant (`apps/assistant`), the marketing engine (`apps/marketing`), certificates and PDF generators, and `apps/core` are INHERITED and working. If you catch yourself rewriting them, stop. Only change: branding files, `seed_lessons.py`, the `AIAssistantConfig` prompt, landing/legal/email copy, and (only if explicitly requested) Stripe Subscriptions.
3. **Obey the design rules.** Every lesson's `content` HTML must follow `lessons_desing.md §1` anatomy exactly (prose wrapper → hero → outcomes → steps → tip/warning → takeaway), with the correct track gradient + light shade, Heroicons v2, `stroke-width="1.5"`, `aria-hidden` on decorative svg, `p-5 md:p-7`, `ml-0 md:ml-16` sub-blocks. Spanish (Mexico), informal `tú`, **zero em-dashes**. Optimize every view for mobile AND desktop.
4. **Never handle secrets.** Do not invent or hardcode SECRET_KEY, Stripe keys, GEMINI_API_KEY, or passwords. Tell the human exactly which `.env` values and which `createsuperuser` command they must run.
5. **Fix tests, don't gut them.** The YoCode suite asserts YoCode-specific lessons/branding. Update those assertions to the new platform's curriculum + brand. KEEP all auth/payments/assistant/marketing/PDF coverage. End with `python manage.py check` clean and `python manage.py test` → `OK`.
6. **Verify the real thing.** Confirm the landing, dashboard, lesson detail page(s), certificate flow and assistant page render (200), the AI agent is on-domain, and (multi build) sequential unlocking works and Course 3 ends with the finished capstone tool.
7. **Report precisely.** List files changed, the lessons created and that they pass the `lessons_desing.md` checklist, confirmation the inherited infra is untouched and working, the test result, and the exact human commands for secrets + superuser. For the multi build, also generate `PRD_<PlatformName>.md` (only what differs from the base, linking back to `PRD_YoCodeV3.md`).
8. **No new dependencies.** Everything needed is in `requirements.txt`. Never crash on a missing asset (fall back to the wordmark text).

---

## 3. Which prompt to use, and when

| Use… | When | Result |
|------|------|--------|
| `singlelesson_prompt.md` | First time on a new niche, or to smoke-test that a fork boots cleanly | Rebranded platform + 1 published lesson; full infra verified working |
| `multilesson_prompt.md` | Building the real product for a validated niche | Rebranded platform + 3 courses (15 lessons) + capstone tool + per-vertical PRD |

**Recommended path per vertical:** run the **single-lesson** prompt first (10-minute confidence check that the copy + rebrand + infra all work), then run the **multi-lesson** prompt to author the full curriculum. You can skip straight to multi once you've done one vertical and trust the flow.

---

## 4. Worked example — `equinox-finanzas`

1. `robocopy .\yocode .\equinox-finanzas /E /XD __pycache__ .git venv ... /XF db.sqlite3 ...`
2. venv + `pip install -r requirements.txt` + `.env` (SITE_URL=`https://equinoxfinanzas.mx`, PROJECT_NAME=`Equinox Finanzas`).
3. Fill `multilesson_prompt.md` PARAMETERS:
   - BRAND_ACCENT: `emerald`
   - COURSE_1 "Finanzas potenciadas con IA" (5 lessons), COURSE_2 "Excel + IA: domina y automatiza" (5), COURSE_3 "Construye tu herramienta financiera" (5).
   - CAPSTONE_TOOL: "una calculadora de flujo de efectivo con tablero de KPIs".
   - PRICING: keep one-time for v1 (or 299/599 subscriptions if your base already has them).
4. Paste the prompt into Claude Code inside `equinox-finanzas`. It rebrands, writes the 15 lessons, specializes the agent, boots the DB, runs tests, generates `PRD_EquinoxFinanzas.md`, and reports.
5. You run migrate/seed/createsuperuser/runserver, verify, then deploy to `equinoxfinanzas.mx`.

Repeat for `equinox-inmobiliaria`, `equinox-contadores`, etc. (see `Finance_Equinox.md §4` for the ranked niches).

---

## 5. The "golden base" discipline (so 10 forks don't rot)

Forking is fast but N copies can drift. Follow these three rules (from `P_Equinox.md §3`):
1. **One canonical base.** Keep a pristine, always-current `equinox-base` (a clean YoCode + any core fixes, e.g. Stripe Subscriptions). Always fork **from the base**, never from another vertical.
2. **Isolate what varies.** Vertical-specific changes live only in: `.env`, `yocode/settings.py` (name/brand), `static/images` (logo/colors), `apps/content/management/commands/seed_lessons.py` (curriculum), the landing/legal templates, and the `AIAssistantConfig` seed. Everything else is core. Propagating a core fix = copy app code, leave those files alone.
3. **Abstract only after pain.** Once ~3 verticals are live and syncing hurts, extract a shared core / multi-tenant. Not before.

---

## 6. Checklists

### Pre-flight (human, before running Claude Code)
- [ ] Folder copied and cleaned (no `db.sqlite3`, empty `media/`, no `.git`/`venv`/caches).
- [ ] Fresh venv + `pip install -r requirements.txt` succeeds.
- [ ] `.env` created with SECRET_KEY, SITE_URL, PROJECT_NAME, GEMINI_API_KEY, Stripe + email values.
- [ ] PARAMETERS block in the chosen prompt fully filled.

### Post-build (verify before deploy)
- [ ] `python manage.py check` clean (CKEditor warning OK).
- [ ] `python manage.py test` → `OK`.
- [ ] Landing reflects the new industry; brand name/logo/colors updated; no "YoCode" leftovers in visible copy.
- [ ] Dashboard renders the course(s); lessons match `lessons_desing.md` (hero, steps, takeaway, no em-dashes, mobile + desktop).
- [ ] AI assistant answers in-domain.
- [ ] Auth (register/login/password-reset), payments checkout, admin panel, marketing studio all work.
- [ ] (Multi) `PRD_<PlatformName>.md` generated; sequential unlocking works; Course 3 ends with the capstone tool.

---

## 7. Common pitfalls & fixes
- **Tests fail on old YoCode content/branding:** expected — update those specific assertions to the new lessons/brand; keep infra coverage. (Do not delete auth/payments/assistant test classes.)
- **Password-reset / email links point to localhost:** `SITE_URL` not set to the real domain in `.env`.
- **Lesson renders but looks off on mobile:** a `lessons_desing.md §7.8` violation (fixed padding, missing `overflow-x-auto`, `ml-0 md:ml-16`).
- **AI agent answers generically:** `AIAssistantConfig.system_prompt` not specialized, or lessons left `status='draft'` so the context builder can't see them (publish them).
- **Em-dashes slipped into lesson copy:** forbidden everywhere; replace with `:`, `,`, or `·`.
- **Logo missing crashes a page:** never allowed; fall back to the "{PlatformName}" wordmark text.

---

## 8. Secrets the human must always set (Claude never does)
`SECRET_KEY`, `SITE_URL`, `PROJECT_NAME`, `GEMINI_API_KEY`, `STRIPE_PUBLIC_KEY`, `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, and the superuser (`python manage.py createsuperuser`).

---

## 9. One-screen cheat sheet
1. `robocopy` the folder → clean it.  2. venv + `pip install -r requirements.txt`.  3. `.env` with your secrets + `SITE_URL` + `PROJECT_NAME`.  4. Fill PARAMETERS in `singlelesson_prompt.md` (validate) or `multilesson_prompt.md` (build).  5. Paste the prompt into Claude Code inside the fork.  6. `migrate` → `seed_lessons` → `createsuperuser` → `runserver`.  7. `manage.py check` + `test`.  8. Deploy + point the marketing studio at it.  9. Keep `equinox-base` canonical; fork from it every time.
