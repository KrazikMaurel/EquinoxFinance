# Equinox Verticals — Build Approach & Per-Vertical Blueprint

**Codename:** Equinox (vertical learning platforms on the YoCode boilerplate)
**Companion to:** `Equinox.md` (brief), `Finance_Equinox.md` (venture + 6-mo model), `PRD_YoCodeV3.md` (the base stack)
**Date:** 2026-05-31
**Status:** Build plan for discussion. Pick the approach, then Claude Code generates each vertical's PRD and content.

---

## 0. The question you asked: "which idea is best to proceed?"

You proposed: **copy the whole `yocode` folder, rename it `equinox-finance`, and work directly on the live platform.** That is the **fork-per-vertical** approach. Here is the honest verdict.

| | **Fork-per-vertical** (copy the folder) | **Config-hub** (one codebase, a `Vertical` layer) |
|---|---|---|
| Time to first vertical | **Hours** (copy, rebrand, reseed) | Days–weeks (build the scoping layer first) |
| Refactor needed | **None** | Real (scope lessons, AI config, billing, branding per vertical) |
| Per-vertical brand / domain / SEO | **Native** (each is its own site) | Weak (shared umbrella) unless you also add multi-tenant |
| Fits Claude-Code vibecoding on one folder | **Perfectly** | Works, but more moving parts |
| Cost at 10 live verticals | High (core fixes × N, drift) | Low (one codebase) |
| Right when… | You are validating PMF, want speed + independence | You have proven niches and need to scale ops |

**Recommendation: fork-first, then consolidate.** Build the first **2–3 verticals as folder copies** to validate the Mexican market fast and cheap. Each vertical is independent (own brand, domain, Stripe, content), which is exactly what you want for `equinox-finance`. **Only after 2–3 verticals prove out** (and you actually feel the maintenance pain) do you extract a shared core / multi-tenant. This is "build → learn → abstract": you will know precisely what varies per vertical by then, so the abstraction will be correct instead of premature.

The one discipline that makes forking safe is in §3 (the "golden base" rule). Follow it and the fork approach scales fine to ~5–8 verticals before consolidation pays off.

---

## 1. What a vertical *is* (the `equinox-finance` example)

A **vertical** = one forked YoCode platform, rebranded to an industry, containing **3 sequential courses** that build on each other and end in the user shipping an industry tool. Your finance example, mapped onto YoCode's existing lesson/track system (so **zero schema change**):

- **Curso 1 — Finanzas potenciadas con IA** (lecciones 1–5, track "Fundamentos", azul):
  usar ChatGPT/Claude/Gemini para análisis financiero, presupuestos, interpretar estados financieros, flujo de efectivo, prompts financieros reutilizables.
- **Curso 2 — Excel + IA: domina y automatiza** (lecciones 6–10, track "Proyectos reales", naranja):
  fórmulas y tablas dinámicas, limpieza de datos, automatización con IA + Python (`openpyxl`), reportes que se generan solos.
- **Curso 3 — Construye tu herramienta financiera** (lecciones 11–15, track capstone, indigo):
  el proyecto: con todo lo anterior + el agente IA, construyes una **calculadora/herramienta financiera real** (amortización de créditos, proyector de flujo de efectivo, tablero de KPIs, simulador de inversión). Cada lección agrega una pieza hasta tener la herramienta completa.

**Why 3 courses works:** YoCode's dashboard already renders a "course grid" + "next step" + "extras" with per-track gradients. You just relabel the three section headers and reseed the lessons. The **AI agent** auto-specializes by pointing `AIAssistantConfig.system_prompt` at finance and letting the context builder feed it the new lessons. The capstone (Curso 3) is the differentiator that turns "a course" into "a tool you keep."

**This template repeats for every vertical:** Course 1 = "the industry + AI", Course 2 = "the workhorse skill (Excel/data/automation)", Course 3 = "build THE industry tool". (e.g. `equinox-inmobiliaria`: AI for real estate → spreadsheets/CRM data → build a listing+lead CRM.)

---

## 2. How to create a vertical (the copy-and-rename runbook)

Concrete steps against the real YoCode codebase. ~half a day per vertical once you've done one.

### 2.1 Fork the folder
Copy the project, **excluding** runtime/local state:
- Copy `yocode/` → `equinox-finance/`.
- **Delete in the copy:** `db.sqlite3` (+ `.bak`), `media/` contents, all `__pycache__`, `.git/` (then `git init` fresh), and `venv/` (recreate, or share one).
- **Keep:** all `apps/`, `templates/`, `static/`, `manage.py`, `requirements.txt`, `.env.example`, the design docs.

### 2.2 Fresh environment (`.env`)
- New `SECRET_KEY`, new `DB_*` (fresh DB), `SITE_URL=https://equinoxfinance.mx` (correct domain so password-reset + email links work — see `PRD_YoCodeV3.md §5`), `GEMINI_API_KEY` (can reuse), `EMAIL_*` (can reuse the Workspace, or a vertical inbox), **new Stripe keys/products**.

### 2.3 Rebrand (small, known set of files)
- `yocode/settings.py`: `PROJECT_NAME='Equinox Finanzas'`, reset `PROJECT_VERSION='1.0'`.
- `static/images/`: swap the logo (keep an Equinox-Finance logo; the marketing image engine already reads `logo-primary-*.png`).
- Brand color tokens (Tailwind accent / the gradient tokens) → the vertical's accent.
- `apps/landing/templates/landing/index.html` + legal pages: finance positioning + the new value prop.
- Footer/brand strings, `notifications` email templates.

### 2.4 Content (the real work, but AI-assisted)
- Rewrite the 15 lessons in `apps/content/management/commands/seed_lessons.py` for the 3 finance courses, **or** use the built-in **AI lesson generator** (`/administracion/lecciones/crear/` → "Generar con IA") to draft each design-compliant lesson, then refine. Run `python manage.py seed_lessons`.
- Relabel the dashboard's three course-section headers (Curso 1/2/3) and set each track gradient.

### 2.5 Specialize the AI agent
- Set `AIAssistantConfig.system_prompt` (admin or a seed) to the finance domain ("Eres el asistente de Equinox Finanzas, ayudas a construir herramientas financieras con IA…"). The context builder auto-includes the new lessons, so the agent is instantly on-domain.

### 2.6 Billing → the one real new build
- Switch `apps/payments` from one-time Stripe Checkout to **Stripe Subscriptions**: create the vertical's products/prices (**299** Básico / **599** Pro), use Stripe Checkout in `mode='subscription'` + the **hosted customer portal** (self-serve cancel/update), and handle webhooks `invoice.paid`, `invoice.payment_failed` (dunning), `customer.subscription.deleted`. This is the only component that didn't already exist; build it once in the base and every fork inherits it.

### 2.7 Deploy
- New PythonAnywhere app (or VPS) + domain. `collectstatic`, migrate, seed, create superuser. Point the in-fork **marketing engine** (`/administracion/estudio/`) at the vertical to mass-produce launch content.

---

## 3. The "golden base" discipline (so forking does not rot)

The only real risk of forking is **N codebases drifting**. Neutralize it with three rules:

1. **One canonical base.** Keep a pristine, always-current **`equinox-base`** (a clean YoCode with Stripe Subscriptions + any core fixes). You always fork *from the base*, never from another vertical.
2. **Isolate what varies.** All vertical-specific content lives in a known short list: `.env`, `settings.py` (name/brand), `static/images` (logo/colors), `seed_lessons.py` (content), the landing/legal templates, and the `AIAssistantConfig` seed. **Everything else is core.** To propagate a core fix, you copy the app code and leave those files alone.
3. **Abstract only after pain.** When you have ~3 live verticals and syncing hurts, *then* extract the shared core into the config-hub / multi-tenant (Path B/A). You'll know exactly what to abstract.

---

## 4. Give Claude Code the vertical's PRD (generation prompt)

For each fork, have Claude Code generate `PRD_Equinox<Vertical>.md` so the platform has its own spec. Paste this prompt inside the new folder:

> "You are working in the `equinox-finance` fork of the YoCode platform (see `PRD_YoCodeV3.md` for the inherited architecture). Create `PRD_EquinoxFinance.md`: a streamlined PRD for this vertical. Reuse the YoCode stack description by reference; only document what is DIFFERENT for this vertical: (1) the brand + positioning + target audience (finance professionals, accountants, analysts, students in Mexico); (2) the 3-course curriculum (Finanzas+IA / Excel+IA / Construye tu herramienta financiera) with the lesson list and the capstone tool; (3) the AI agent's specialized system prompt; (4) the subscription pricing (299 Básico / 599 Pro, Stripe Subscriptions); (5) any new models the capstone tool teaches the user to build. Follow `design_rules.md`, `lessons_desing.md`, `pdf_desing.md`. Do not restate the whole YoCode PRD; link to it."

The vertical PRD skeleton it should produce: Brand & positioning · Target audience & channels · 3-course curriculum (15 lessons) · Capstone tool spec · AI agent prompt · Subscription/pricing · What's different from the base · Launch checklist.

---

## 5. Financial projection — 10 verticals, 6 months, Mexico only

**Question:** net income if we stand up **10 verticals over the next 6 months**, Mexican market only.

### 5.1 Assumptions (transparent)
- Two tiers, IVA-included: **299** Básico / **599** Pro, 60/40 mix → **blended ARPU = 419 MXN/mo**.
- **Net contribution ≈ 80%** of gross (after Stripe MX ~3.6%+3 MXN and reserving IVA) → ~335 MXN net/sub/mo.
- **Churn 10%/mo** (base). Subscriber counts below are already net of churn.
- **Launch ramp** (verticals live, cumulative): M1: 2 · M2: 3 · M3: 5 · M4: 7 · M5: 9 · M6: 10.
- **Per-vertical subscriber curve by months-since-launch** (a blended niche MX vertical): 35 → 80 → 130 → 175 → 205 → 230. (Broad verticals like finance/real-estate beat this; narrow ones like dive trail it.)

### 5.2 Active subscribers and revenue by month (base case)

| Month | Verticals live | Total active subs | Gross MRR (×419) |
|------|:--:|:--:|--:|
| M1 | 2 | 70 | 29,330 |
| M2 | 3 | 195 | 81,705 |
| M3 | 5 | 410 | 171,790 |
| M4 | 7 | 710 | 297,490 |
| M5 | 9 | 1,075 | 450,425 |
| **M6** | **10** | **1,470** | **615,930** |

- **6-month gross revenue collected:** ≈ **1,646,670 MXN**
- **6-month net contribution (80%):** ≈ **1,317,000 MXN**

### 5.3 Operating costs over the 6 months

| Bucket | MXN |
|--------|----:|
| Core build (Stripe Subscriptions + base hardening) | 40,000 |
| Per-vertical content/rebrand/config (10 × 8k, AI-assisted) | 80,000 |
| Marketing / acquisition (cash, organic-heavy via the engine) | 250,000 |
| Tools, hosting (10 deploys), domains | 30,000 |
| Ops / part-time support | 70,000 |
| **Total costs** | **470,000** |

### 5.4 NET INCOME (6 months, Mexico only)

> ## Base case: ≈ **847,000 MXN net income** in the first 6 months.
> (net contribution ~1,317,000 − costs ~470,000)

| Scenario | M6 exit gross MRR | 6-mo net income |
|----------|--:|--:|
| Conservative (churn 12%, ~150 subs/mature vertical, slower ramp) | ~370k/mo | **~400,000 MXN** |
| **Base (churn 10%, ~230 subs/mature vertical)** | **~616k/mo** | **~847,000 MXN** |
| Optimistic (churn 8%, ~320 subs/mature vertical, faster ramp) | ~860k/mo | **~1,300,000 MXN** |

**Headline number:** with 10 verticals live by month 6 in the Mexican market, the base case is **≈ $847,000 MXN net income in 6 months**, exiting at **~$616k MXN/mo gross MRR (~$490k net/mo)**. Because the model self-funds by ~month 2–3, the external cash needed stays near your **200k budget**, while reinvested MRR funds the rest.

**Maturing run-rate (the bigger prize):** once all 10 verticals season (~months 9–12) at ~230 subs each = ~2,300 subs → **~963k MXN/mo gross (~770k net/mo)**, i.e. an annualized run-rate approaching **~7–9M MXN/yr net** before further scaling. The 6-month window only captures the ramp; the asset value is the seasoned MRR.

### 5.5 What moves the number
- **Churn** dominates (8% vs 12% ≈ 3× swing). Annual prepay (2 months free) + a week-1 "first tool built" win.
- **Subs per vertical** depends on niche breadth: lead with broad MX verticals (finance, inmobiliaria, contadores, marketing) to lift the average.
- **CAC** stays low only if you run the **marketing engine** hard (per-vertical posts/images/sales PDFs at near-zero marginal cost).
- **Don't fund all 10 equally:** kill the bottom 2–3 by month 3, pour the budget into the top 3–4.

---

## 6. Recommended sequence

1. **Build once in `equinox-base`:** Stripe Subscriptions + customer portal + dunning. (#1 priority.)
2. **Fork vertical #1 = `equinox-finance`** (3 courses above), rebrand, seed content via the AI lesson generator, specialize the agent, deploy, launch with the marketing engine.
3. **Forks #2–#3** (recommend broad MX volume niches: `equinox-inmobiliaria`, `equinox-contadores` or `equinox-condominios`). Reuse the runbook.
4. **Review at month 3:** kill the weakest, double down on the best, decide if/when to consolidate to the config-hub.
5. **Scale to 10** on the proven playbook; graduate the strongest vertical to its own brand/domain.

---

## 7. Decisions to confirm
1. **Approach:** fork-first (copy folder) for the first 2–3, then consolidate? (recommended) — or invest in the config-hub now?
2. **Vertical #1 courses:** the finance 3-course structure above as written, or adjust the capstone tool?
3. **Verticals #2–#3:** which two industries (recommend broad MX: inmobiliaria, contadores, condominios, marketing)?
4. **Billing:** confirm Stripe Subscriptions at 299/599 + annual prepay, built once in the base.
5. **Brand:** independent brands per fork (`equinoxfinance.mx`) vs an "Equinox" family identity.
