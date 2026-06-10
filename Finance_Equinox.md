# Equinox — Venture Plan & 6-Month Financial Model

**Codename:** Equinox (the venture-builder layer on top of YoCode.mx)
**Author:** Solutions Architect / Venture Builder (with Claude Code)
**Date:** 2026-05-31
**Companion to:** `Equinox.md` (the brief), `PRD_YoCodeV3.md` (the YoCode stack this reuses)
**Status:** Plan for discussion. No code written yet, per the brief.

---

## 0. Acknowledgment of the framework

Understood. The thesis: YoCode is not one product, it is a **repeatable instructional-hub boilerplate** (Python + Django + SQL, single-site, AI-agent-assisted "vibecoding") that we can re-point at hyper-targeted verticals. Each new platform does two jobs: (1) a structured single-site learning journey (Lessons/Modules) and (2) an integrated AI agent that helps the user *actually build* the specific tool for their industry. The strategy is **verticalization**: move from "learn to use AI" to "build your industry's exact solution with AI."

This document does what §5 of the brief asks: a strategic evaluation, the **repeatable per-niche framework**, the 10 niches scored and sequenced, and the part you added: the **architecture path decision**, **pricing (299–599 MXN/mo)**, and a **6-month financial model against a 200,000 MXN budget**.

The single most important reframe: you are switching the business model from YoCode's **$1,999 MXN one-time** to a **299–599 MXN/month subscription**. That changes the engineering critical path (recurring billing) and the financial physics (MRR, churn, CAC payback). Both are handled below.

---

## 1. Strategic evaluation: why these are real "low-hanging fruit" for *our* stack

Our unfair advantage is not the idea, it is that **90% of every new platform already exists and is paid for**:

- **Lessons engine** (`apps/content`): structured, numbered, track-colored lessons with `ai_context` per lesson. A new vertical = a new lesson set. We even have a **Gemini lesson generator** (admin can prompt a full design-compliant lesson) so authoring a 4-lesson curriculum is hours, not weeks.
- **AI agent** (`apps/assistant`): a configurable system prompt + a course-context builder that feeds the agent the vertical's lessons. Re-point it by changing one config + the lesson content.
- **Payments** (`apps/payments`): Stripe is wired (today one-time). Recurring is an extension, not a rebuild.
- **Auth, admin panel, notifications, certificates, PDF generators, and a full Gemini marketing engine** (content + images + sales PDFs + event kits) already ship. **The marketing engine is the secret weapon for "gain clients rapidly"**: it mass-produces the per-niche social posts, images, and sales sheets that fill the funnel at near-zero marginal cost.
- **A white-label/licensing model already exists** (the "Licencia" / former franchise program). Equinox is essentially us *being our own first licensees*, ten times over.

Why the **niches** clear the bar: each one is a relational-schema CRUD app + a few API/AI orchestrations (dashboards, trackers, generators, reminders). That is exactly what Django + SQL does best and exactly what the agent can scaffold. **No from-scratch ML.** The "job to be done" is always a concrete micro-SaaS / internal tool the user walks away with.

The honest caveat: the brief's 10 niches optimize for *willingness to pay*, but a **299–599 MXN/mo volume play** also needs *reachable, large, pain-heavy audiences in MX/LATAM*. Some of the developer/clinical niches are high-value but thin and high-friction at a low price point. So below I **re-rank** them for *this* model and flag where a niche wants a different price or a later slot.

---

## 2. The architecture decision (the "best path")

You asked which path scales YoCode's scope properly. Three options, then the recommendation.

| Path | What it is | Build cost now | Ops at 10 niches | Isolation / per-niche brand+SEO |
|------|------------|----------------|-------------------|----------------------------------|
| **A. Multi-tenant** (subdomains/tenants, one codebase) | `equinox-condos.mx`, `equinox-dive.mx`… each a tenant of one deploy | **High** (real refactor: tenancy, per-tenant data scoping, branding, billing) | Low (one codebase) | Strong (own domains/brands) |
| **B. Config-driven hub** ("Equinox Academies": verticals as scoped tracks in ONE deploy) | One site, a `Vertical` model scopes lessons + AI config + branding + plan; users subscribe to a vertical | **Low** (reuse ~95% of YoCode; add a scoping layer + Stripe subscriptions) | Low | Weak (shared umbrella brand) |
| **C. Fork-per-niche** (clone repo per niche, deploy each) | Independent copy per niche | Low per niche | **High** (N codebases drift; bug fixes × N) | Strong |

**Recommendation: stage B → A.**

1. **Phase 1 (months 1–4): Path B, "Equinox Academies."** Add a `Vertical`/`Academy` scoping layer to the existing platform (each vertical = its own lesson set, AI system prompt + context, accent color, landing copy, and subscription plan). This is the genuine *engineering* low-hanging fruit: it reuses the entire YoCode codebase and lets us validate 3–5 niches at the **lowest possible build cost and one ops surface**. Cross-sell between verticals is a bonus.
2. **Phase 2 (months 5–6+): graduate proven winners to Path A (multi-tenant) or a selective Path C fork** only when a niche has product-market fit and needs its own domain/brand/SEO to scale. Don't pay the multi-tenant refactor tax before a niche earns it.

**The real critical path is billing, not tenancy.** Switching to 299–599 MXN/mo requires **Stripe Subscriptions** (recurring), the **Stripe customer portal** (self-serve cancel/update), and webhook handling for `invoice.paid`, `invoice.payment_failed` (dunning), and `customer.subscription.deleted`. Budget this as the #1 engineering item. Everything else (vertical scoping, per-niche content) is fast because the boilerplate already exists.

---

## 3. The repeatable per-niche framework (the blueprint we reuse 10×)

For every niche, fill in this exact template before writing a line of code. This is the "dive into them one by one" framework from the brief, extended with monetization.

1. **Target audience** — who they are, and *where to physically find them* (the channel matters more than the avatar).
2. **Pain / urgency** — the expensive, recurring, emotional problem.
3. **Job to be done** — the one tool they build and keep.
4. **Marketing message** — the "build your industry's exact solution" one-liner.
5. **Core relational schema** — the 4–7 Django models they learn to build (this *is* the curriculum spine).
6. **4-lesson curriculum** — mapped to the existing `Lesson` structure (hero → outcomes → steps → takeaway).
7. **AI agent role** — what the specialized system prompt helps generate/debug.
8. **Price tier** — 299 (entry) or 599 (pro/B2B), and the upsell.

### Worked example A — Property Tech / Administración de condominios  ★ launch first
- **Audience:** administradores de condominios y fraccionamientos, mesas directivas, despachos de administración. **Find them:** grupos de Facebook de administradores, CANACO, asociaciones de condóminos, LinkedIn, ferias inmobiliarias.
- **Pain:** opacidad de cuotas, morosidad, reportes manuales en Excel, desconfianza de los condóminos.
- **JTBD:** un tablero financiero de transparencia (cuotas, pagos, mantenimiento, reportes).
- **Message:** "Construye el tablero financiero de tu condominio en un fin de semana. Transparencia total para tu mesa directiva, sin contratar a un programador."
- **Schema:** `Condominio`, `Unidad`, `Residente`, `Cuota` (mes, monto, estado), `Pago`, `Gasto`, `Mantenimiento`.
- **Curriculum:** (1) Modela tu condominio. (2) Registra cuotas y pagos con estados. (3) Tablero de transparencia (saldos, gráficos, reportes). (4) Automatiza recordatorios y reportes por WhatsApp/correo.
- **AI role:** genera los modelos, las consultas del tablero, las plantillas de recordatorio y los reportes; depura.
- **Price:** 599 (alto dolor, B2B-ish), entry 299.

### Worked example B — Expedition / Local travel itinerary engines
- **Audience:** agencias de viajes locales, tour operators, guías independientes. **Find them:** grupos de turismo, asociaciones de agencias, Instagram de turismo regional.
- **Pain:** armar itinerarios y cotizaciones a mano, lento, poco personalizado, se pierden ventas.
- **JTBD:** un generador de itinerarios día por día + cotización lista para el cliente.
- **Message:** "Genera itinerarios personalizados día por día en minutos y manda cotizaciones que cierran ventas."
- **Schema:** `Viaje`, `Dia`, `Actividad`, `Proveedor`, `Cliente`, `Cotizacion`.
- **Curriculum:** (1) Modela viajes y días. (2) Generador de itinerario con IA. (3) Proveedores y costos. (4) Cotización/PDF para el cliente.
- **AI role:** genera itinerarios día por día, calcula costos, arma el PDF.
- **Price:** 599.

### Worked example C — Dive shop logistical CRM
- **Audience:** dive shops, instructores PADI/SSI. **Find them:** comunidades de buceo, ferias, Instagram de buceo.
- **Pain:** control caótico de certificaciones, equipo y tallas (neopreno) en Excel.
- **JTBD:** CRM de alumnos + certificaciones + inventario y tallas de equipo + bitácoras.
- **Message:** "Lleva el control de certificaciones, equipo y tallas de tus alumnos sin Excel caótico."
- **Schema:** `Alumno`, `Certificacion`, `Curso`, `Equipo`, `Talla` (neopreno), `Bitacora`, `Renta`.
- **Curriculum:** (1) Alumnos y certificaciones. (2) Inventario y tallas. (3) Bitácoras de buceo. (4) Rentas y mantenimiento.
- **AI role:** genera el esquema, la lógica de tallas, los recordatorios.
- **Price:** 299–599.

---

## 4. The 10 niches, scored and sequenced for the 299–599/mo volume model

Scored 1–5 on five axes (5 = best fit). **Fit score** = sum (max 25). "Tier price" = the price band this niche realistically sustains.

| # | Niche | MX market reach | Pain/urgency | WTP @ 299–599 | Build speed (Django/SQL) | Findability | **Fit /25** | Tier | When |
|---|-------|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| 1 | **Property tech / admin de condominios** | 5 | 5 | 5 | 5 | 4 | **24** | 599 | **Wave 1** |
| 4 | **Local travel itinerary engines** | 4 | 4 | 4 | 5 | 4 | **21** | 599 | **Wave 1** |
| 2 | **Dive shop CRM** | 3 | 4 | 4 | 5 | 4 | **20** | 299–599 | **Wave 1/2** |
| 3 | Adventure-sports transport/routing (guides) | 3 | 4 | 3 | 4 | 4 | 18 | 299 | Wave 2 |
| 5 | Music instruction + tablature | 4 | 3 | 3 | 2* | 4 | 16 | 299 | Wave 2 (reframed**) |
| 8 | Clinical / clinic admin coordination | 3 | 5 | 4 | 3 | 3 | 18 | 599 | Wave 3 (de-risk***) |
| 7 | Technical documentation hubs | 3 | 3 | 4 | 4 | 3 | 17 | 599+ | Wave 3 (B2B) |
| 6 | DBA / schema-migration assistants | 2 | 4 | 4 | 4 | 3 | 17 | 599+ | Wave 3 (B2B) |
| 10 | Serverless API prototyping | 2 | 3 | 3 | 4 | 3 | 15 | 599+ | Wave 3 (B2B) |
| 9 | Cybersecurity recon scripting | 2 | 4 | 4 | 3 | 2 | 15 | 599+ | Wave 3 (ethics/legal gate) |

\* Tablature transcription touches audio→notation, the one place that risks "complex ML." \*\* **Reframe music to "instructor student-CRM + lesson/curriculum builder"** for v1 and defer true tablature. \*\*\* Clinical is regulated/liability-heavy: launch only the **non-clinical admin/coordination** tool (scheduling, patient-contact ops, metrics) and have the lawyers gate the copy. \+ The four developer/B2B niches (6, 7, 9, 10) are high-WTP but **thin and high-friction at a low price** in MX; sell them later at the **599+ tier** or as the higher-margin top of the ladder, not as the rapid-volume engine.

**Launch order (the actual decision):** Wave 1 = **Condominios, Itinerarios, Buceo**. These three have the best mix of reachable audience, urgent pain, and a clean Django schema. Prove the model on them, then add Adventure-guides + Music(reframed) in Wave 2, and treat the dev/clinical set as a Wave-3 high-tier ladder.

**"Even-lower-hanging" wildcards (optional, MX volume monsters):** asesores inmobiliarios (listing/CRM tools), gimnasios y entrenadores (member + rutina + cobros), restaurantes/fondas (catálogo WhatsApp + inventario), contadores independientes (clientes + fechas límite), organizadores de eventos (presupuesto + invitados + proveedores). These overlap YoCode's existing "Herramientas reales" clusters and may convert even faster than half the brief's list. Keep them in the back pocket.

---

## 5. Pricing & packaging

Two tiers, monthly, prices **IVA-included** (MX consumer norm):

- **Básico — 299 MXN/mo:** the vertical's learning track + AI agent (capped daily generations) + core templates. The "gain clients rapidly" door-opener.
- **Pro — 599 MXN/mo:** unlimited agent usage, all templates, the per-niche generators (dashboards/itineraries/exports), priority support, and the downloadable artifacts.

Assume a **60/40 Básico/Pro mix → blended ARPU ≈ 419 MXN/mo**. Annual prepay (2 months free) to crush churn once a niche proves out. The 599 cap respects your instruction; the dev/clinical Wave-3 niches can introduce a **999+ "Equipo"** tier later without breaking the rapid-acquisition promise on the consumer waves.

---

## 6. The 6-month financial model (200,000 MXN budget)

### 6.1 Unit economics (per subscriber)
- **Gross ARPU:** 419 MXN/mo (blended).
- **Net contribution:** after Stripe MX (~3.6% + 3 MXN) and reserving IVA, plan on **~80% contribution margin** for opex decisions → **~335 MXN net/sub/mo**.
- **Churn assumption:** 10%/mo base (8% optimistic, 12% conservative) → average lifetime ~8–12 months.
- **LTV (base):** ~419 × 0.80 × 10 months ≈ **3,350 MXN**.
- **Target CAC:** ≤ 250 MXN blended (organic content engine carries half the funnel). **LTV:CAC ≈ 13:1; payback < 1.5 months.** Even at conservative churn + 300 CAC, ~9:1.

### 6.2 Subscriber & MRR projection (3 scenarios)
Active subscribers at month-end (new adds minus churn on the prior base), and month-6 gross MRR:

| Month | Conservative (churn 12%) | Base (churn 10%) | Optimistic (churn 8%) |
|------|:--:|:--:|:--:|
| M1 | 25 | 40 | 60 |
| M2 | 72 | 116 | 175 |
| M3 | 143 | 234 | 351 |
| M4 | 236 | 391 | 583 |
| M5 | 338 | 562 | 836 |
| **M6 active** | **447** | **746** | **1,110** |
| **M6 gross MRR** | **~187k** | **~313k** | **~465k** |
| **6-mo gross revenue collected** | **~528k** | **~875k** | **~1.30M** |
| **6-mo net (~80%)** | **~422k** | **~700k** | **~1.04M** |

(Assumes Wave-1 niches launch M1–M3, Wave-2 adds in M4–M6, marketing scaled into winners. New-adds per month — base: 40/80/130/180/210/240.)

### 6.3 How the 200,000 MXN is spent (6 months)

| Bucket | MXN | Notes |
|--------|----:|-------|
| Billing build (Stripe Subscriptions + portal + dunning) + `Vertical` scoping layer | 45,000 | The #1 engineering item; mostly founder + part-time dev, vibecoded |
| Per-niche content + AI configuration (3–5 niches) | 25,000 | Bulk-produced by the existing YoCode lesson + marketing engines, so cheap |
| Paid acquisition (Meta / TikTok / Google), scaled to winners | 80,000 | ~13k/mo avg, light early, scale from M3 |
| Tools, domains, hosting upgrade, Stripe/legal setup | 15,000 | Lawyers/accountants already retained |
| Founder ops / part-time support / community | 15,000 | |
| Contingency buffer | 20,000 | |
| **Total** | **200,000** | |

### 6.4 Cash trajectory & breakeven (base case)
Net contribution vs total monthly outflow (build front-loaded, marketing paced):

| Month | Net contribution | Outflow | Net cash/mo | Cumulative (excl. budget) |
|------|----:|----:|----:|----:|
| M1 | ~13k | ~35k | **−22k** | −22k |
| M2 | ~39k | ~35k | +4k | −18k |
| M3 | ~78k | ~30k | +48k | +30k |
| M4 | ~131k | ~30k | +101k | +131k |
| M5 | ~188k | ~30k | +158k | +289k |
| M6 | ~250k | ~30k | +220k | +509k |

**Read-out:** the 200k budget is **more than enough** — peak cumulative burn before ops turns positive is ~22k (month 1). By ~month 2–3 the model self-funds; the 200k becomes a **growth accelerant**, not survival runway. **The binding constraints are CAC and churn, not cash.** If both hold, you exit month 6 at **~313k MRR (base)** with a healthy cash balance and reinvest into Path A / new waves.

### 6.5 Sensitivities (what actually moves the outcome)
- **Churn is king.** 8% vs 12% swings month-6 MRR by ~2.5×. Annual-prepay + onboarding-to-first-win are the levers.
- **CAC.** Lean hard on the **YoCode marketing engine** (organic content/images/sales PDFs per niche) to keep blended CAC ≤ 250.
- **Niche pick.** One great Wave-1 niche (condominios) can outproduce two mediocre ones. Kill underperformers by month 3; don't fund all 10.

---

## 7. Risks & mitigations

| Risk | Mitigation |
|------|-----------|
| Subscription billing is the only real new build | Scope it first; use Stripe's hosted portal + Checkout subscription mode (low custom code); reuse the existing webhook pattern |
| Low price → churn eats growth | Annual prepay (2 mo free), onboarding to a "first tool built" win in week 1, in-product nudges |
| Spreading thin across 10 niches | Hard rule: max 3 live niches until one hits ~150 paying subs; kill the bottom by M3 |
| Clinical/cyber legal exposure | Defer to Wave 3; lawyers gate the copy; ship only non-clinical/defensive-framed tools |
| Brand dilution under one umbrella | Path B uses "Equinox Academies · [Niche]" sub-brands; graduate winners to their own domain (Path A) |
| Support load at volume | AI agent + templated docs absorb tier-1; the marketing engine already exists to scale top-of-funnel without headcount |

---

## 8. 6-month roadmap

- **Weeks 1–3:** Build Stripe **Subscriptions + customer portal + dunning**; add the `Vertical` scoping layer (lessons + AI config + branding + plan per vertical). Stand up "Equinox Academies" shell.
- **Weeks 3–6:** Author **Condominios** (4 lessons + agent config + landing) using the YoCode lesson generator; spin the marketing engine to mass-produce its launch content. Soft launch (M1).
- **Month 2:** Launch **Itinerarios**; begin paid tests on the winning Condominios creatives.
- **Month 3:** Launch **Buceo**; cut the weakest niche/creatives; double down on the best. Decide annual-prepay rollout.
- **Month 4:** Add Wave-2 (Adventure-guides or Music-reframed); start the Path-A graduation spike for the strongest niche.
- **Months 5–6:** Scale paid into proven CAC; introduce a 999+ "Equipo" tier for any B2B/dev niche; ship the first standalone-domain (Path A) vertical.

### Immediate next 2 weeks (decision-dependent)
1. Confirm the **architecture path** (recommend B→A) and the **Wave-1 three niches**.
2. Confirm **pricing tiers** (299/599) and umbrella brand ("Equinox Academies" vs per-niche brands).
3. Greenlight the **Stripe Subscriptions** build as item #1.
4. Point the YoCode marketing engine at Condominios to pre-build the launch funnel.

---

## 9. Open decisions for you (let's brainstorm)

1. **Path:** start on the config-driven hub (B) and graduate winners to multi-tenant (A)? Or do you want a standalone fork (C) for the very first niche to test a clean brand?
2. **Wave-1 three:** Condominios + Itinerarios + Buceo, or swap one for a "wildcard" volume niche (inmobiliarios / gimnasios / restaurantes)?
3. **Brand:** one umbrella ("Equinox Academies") for speed, or distinct brands per niche for positioning?
4. **Pricing:** 60/40 Básico/Pro at 299/599 with annual-prepay, or a single 399 flat to simplify acquisition?
5. **Engineering capacity:** is this you vibecoding solo, or do we budget the ~45k for a part-time dev to ship Stripe Subscriptions faster?

My recommendation if you want one sentence: **Build Stripe Subscriptions + a `Vertical` layer on the existing YoCode codebase, launch Condominios + Itinerarios + Buceo under an "Equinox Academies" umbrella at 299/599, lean on the marketing engine for cheap acquisition, kill losers by month 3, and graduate the winner to its own domain — the 200k is plenty and the model self-funds by month 2–3.**
