# YoCode — Features Debt & Future Enhancements Roadmap

**Last updated:** 2026-05-30
**Companion to:** `PRD_YoCodeV3.md` (source of truth for current platform state)
**Audience:** founder, product, and engineering (or Claude Code).
**Purpose:** the prioritized backlog of enhancements that would move YoCode from "a solid Spanish-language AI-automation course" to **the go-to resource in Latin America for learning to build with AI** — across all three business lines (B2C course, B2B franchise licensing, B2B MVP builds).

This document is opinionated. Each item states the **problem it solves**, the **expected impact**, a rough **effort** (S / M / L / XL), and **dependencies**. Nothing here is a commitment — it is a menu to sequence against revenue goals.

---

## 0. How to read this file

| Tag | Meaning |
|-----|---------|
| **Impact** | Estimated effect on the north-star metric (paid conversions + retention + B2B leads). H / M / L. |
| **Effort** | Engineering size. S (≤1 day), M (2–5 days), L (1–3 weeks), XL (>3 weeks). |
| **Line** | Which business line it serves: `B2C` (course), `Franchise`, `MVP`, or `All`. |
| **Status** | `idea`, `spec'd`, `in-progress`. Everything here starts as `idea`. |

The platform today (v3.78): a $1,999 MXN one-time course with 14+1 lessons, a Gemini-powered AI tutor (50 msgs/day), quizzes, certificates, Stripe payments, a custom admin, and Gemini-powered B2B proposal generation for franchise and MVP leads. The enhancements below build *on top of* that foundation; none require rebuilding it.

---

## 1. North-star framing — what "go-to resource" actually requires

To become the default place Spanish-speaking professionals learn to build with AI, YoCode needs to win on four fronts. Every enhancement below maps to one of these:

1. **Activation** — a first-time visitor reaches their first "I built something real" moment fast. (The free trial exists; the magic moment needs to be sharper.)
2. **Retention & habit** — users return weekly, not just to finish 10 lessons and leave. A course that ends is a course that gets forgotten.
3. **Proof & virality** — every learner produces shareable artifacts (a deployed tool, a certificate, a portfolio) that market YoCode for free.
4. **Breadth of catalog** — enough fresh, current content (new AI tools, new use cases) that YoCode is where you *keep coming back* as the AI landscape shifts monthly.

---

## 2. Tier 1 — High impact, build next (the next two quarters)

### 2.1 Learning streaks, XP, and a weekly habit loop
- **Problem:** the course has a finish line (10 lessons → certificate). After that, engagement falls off a cliff. There is no reason to open the app on a random Tuesday.
- **Enhancement:** lightweight gamification — daily/weekly streaks, XP per lesson + per quiz + per AI session, a "racha" counter on the dashboard, and a weekly email "tu racha está por terminar". Reuse `LessonProgress.time_spent_seconds` and quiz attempts as the XP source; add a small `UserActivity`/`StreakRecord` model.
- **Impact:** H · **Effort:** M · **Line:** B2C
- **Depends on:** existing `LessonProgress`, `notifications.email_service`.
- **Why it matters:** turns a one-time purchase into a daily-habit product, which is the precondition for word-of-mouth and for upsells.

### 2.2 "Construye en vivo" — interactive build sandbox
- **Problem:** lessons teach by reading + copy-pasting prompts. The promise ("describe tu idea → la IA construye → tú la usas") is told, not felt, until the user leaves the platform to run code.
- **Enhancement:** an embedded, sandboxed runner for the lesson's artifact — e.g. a Streamlit/Python preview pane or a "paste your output here and the AI checks it" panel powered by Gemini. Even a *guided* version (Gemini reviews the file the user produced and confirms "sí, quedó bien") closes the loop without a full code sandbox.
- **Impact:** H · **Effort:** L–XL · **Line:** B2C, Franchise
- **Depends on:** `assistant.gemini_service`, sandbox infra (or a constrained Gemini-eval path first).
- **Why it matters:** the single biggest activation lever. The "magic moment" becomes in-product instead of homework.

### 2.3 Public learner portfolio + shareable project gallery
- **Problem:** learners build real tools but the proof lives on their laptop. No social proof loop.
- **Enhancement:** each user gets a public `/u/<handle>` page listing completed lessons, certificate, and self-submitted projects (screenshot + 1-line description + optional live URL). One-click "compartir en LinkedIn/TikTok". Admin-moderated to prevent spam (reuse the `ContactMessage` testimonial-moderation pattern).
- **Impact:** H · **Effort:** M–L · **Line:** B2C
- **Depends on:** `Certificate`, a new `UserProject` model, moderation in `administration`.
- **Why it matters:** every shared portfolio is a free ad with built-in credibility. Feeds Tier-3 virality directly.

### 2.4 Catalog freshness engine — keep lessons current with the AI landscape
- **Problem:** `lessons_desing.md §11` already flags stale model names (GPT-4 vs current). AI tooling shifts monthly; a stale catalog erodes the "go-to" claim faster than anything.
- **Enhancement:** (a) a quarterly content-refresh checklist surfaced in the admin; (b) a "Novedades" lesson cluster that is explicitly a living feed of new tools (a new Gemini feature, a new automation use case) shipped as short 25-min extras. Pair with the new lessons-announcement email (`new_lessons_announcement` already exists).
- **Impact:** H · **Effort:** M (ongoing) · **Line:** B2C, Franchise
- **Depends on:** `seed_lessons.py`, `notifications`.
- **Why it matters:** retention reason #1 for a finished-the-course user is "there's always something new here."

### 2.5 Mobile PWA / installable experience
- **Problem:** 75%+ of homepage traffic is mobile (per PRD), but the experience is a website, not an app. No home-screen icon, no push, no offline lesson reading.
- **Enhancement:** ship a PWA manifest + service worker for offline lesson reading and an installable icon. Later: web-push for streak reminders (a free alternative to email for the habit loop).
- **Impact:** M–H · **Effort:** M · **Line:** B2C
- **Depends on:** static pipeline (WhiteNoise), `templates/base.html`.
- **Why it matters:** matches where the audience actually is and unlocks push as a retention channel.

---

## 3. Tier 2 — Strong bets, build after Tier 1

### 3.1 AI tutor upgrades: memory, voice, and proactive nudges
- **Enhancement:** (a) cross-session memory so the tutor remembers the user's project and goal (a `UserLearningProfile` summary the tutor reads); (b) voice input/output for mobile (Gemini supports it) so users can ask while cooking/commuting; (c) proactive nudges — when a user is stuck on a lesson for >N days the tutor opens with "¿Quieres que te ayude con la lección X?".
- **Impact:** M–H · **Effort:** L · **Line:** B2C, Franchise · **Depends on:** `assistant.context_builder`, `AIAssistantConfig`.

### 3.2 Tiered subscription / continuity revenue on top of the one-time course
- **Problem:** the business is one-time $1,999 MXN. No recurring B2C revenue, so LTV is capped at first purchase.
- **Enhancement:** an optional "YoCode Pro" continuity tier (higher AI limits, early access to new lessons, monthly live build sessions, premium templates library). Keep the course one-time to preserve the headline offer; layer subscription as additive.
- **Impact:** H (revenue) · **Effort:** L · **Line:** B2C · **Depends on:** `payments` (Stripe subscriptions), `UserProfile`.

### 3.3 Templates & "recetas" marketplace
- **Enhancement:** a library of ready-to-use prompt packs and project templates (factura generator, WhatsApp auto-responder, Excel cleaner) that learners can copy into their own work. Some free, some Pro-gated. Doubles as SEO surface and lead magnet.
- **Impact:** M–H · **Effort:** M–L · **Line:** B2C, Franchise · **Depends on:** `LessonResource` pattern.

### 3.4 Cohorts & community
- **Enhancement:** optional time-boxed cohorts ("Reto de 14 días") with a shared leaderboard and a graduation cohort wall. Community is the strongest retention moat a course can have. Start minimal: a cohort = a start date + a leaderboard scoped to that group.
- **Impact:** M–H · **Effort:** L · **Line:** B2C · **Depends on:** 2.1 (streaks/XP).

### 3.5 Referral program ("trae un amigo")
- **Enhancement:** give each paid user a referral link; referred purchase grants both a perk (e.g. Pro month, or a small account credit / bonus content). Track via a `Referral` model tied to `Payment`.
- **Impact:** H (CAC) · **Effort:** M · **Line:** B2C · **Depends on:** `payments`, public portfolio (2.3) for shareability.

### 3.6 Spanish-LATAM payment localization
- **Problem:** Stripe + MXN only. LATAM buyers want OXXO, SPEI, MercadoPago, installments ("meses sin intereses").
- **Enhancement:** add OXXO/SPEI via Stripe, evaluate MercadoPago, surface MSI on checkout.
- **Impact:** H (conversion in MX) · **Effort:** M · **Line:** B2C, Franchise · **Depends on:** `payments`.

---

## 4. Tier 3 — Compounding / platform bets (longer horizon)

### 4.1 Franchise self-serve portal
- **Today:** franchise proposals are admin-generated (Gemini) and handled manually. **Enhancement:** a partner portal where a franchisee configures branding, uploads their own content, and the Gemini agent re-themes the catalog — turning a high-touch sale into a scalable product. Reuses `FranchiseProposal` + the Gemini proposal pipeline as the seed.
- **Impact:** H (B2B scale) · **Effort:** XL · **Line:** Franchise.

### 4.2 Analytics & funnel instrumentation (first-party)
- **Enhancement:** a lightweight first-party event pipeline (lesson-start, lesson-complete, quiz-pass, AI-message, checkout-start, purchase) feeding an admin funnel view. Today's admin shows counts; this shows *conversion between steps* so product decisions are data-driven.
- **Impact:** M (enables everything else) · **Effort:** M–L · **Line:** All · **Depends on:** `administration`.

### 4.3 Certification credibility — verifiable + LinkedIn-add
- **Enhancement:** signed/verifiable certificates with a public verification URL and one-click "Add to LinkedIn profile" (LinkedIn certification deep-link). Turns the certificate into a marketing surface.
- **Impact:** M · **Effort:** S–M · **Line:** B2C · **Depends on:** `Certificate`, `certificate_generator`.

### 4.4 Multi-language expansion (Portuguese / Brazil)
- **Enhancement:** the architecture is Spanish-frontend-only by design, but the largest LATAM market is Portuguese-speaking. A pt-BR track is the biggest TAM expansion available. Gate behind product-market-fit proof in MX first.
- **Impact:** H (TAM) · **Effort:** XL · **Line:** All.

### 4.5 The marketing-content generator (see `Marketing.md` + the dedicated build plan)
- **Enhancement:** an in-platform, Gemini-powered studio that produces ready-to-share marketing content (TikTok scripts, IG captions, LinkedIn posts, carousels) so the super-user can create and publish from anywhere. **This has its own dedicated plan — see `gemini_marketing_studio_plan.md`.** Listed here for roadmap completeness; it is primarily a growth tool, secondarily a sellable B2B feature.
- **Impact:** H (growth velocity) · **Effort:** L · **Line:** All (internal first).

---

## 5. Reliability / "boring but essential" debt

These do not add features but protect the ones that exist:

- **Background job runner.** Trial expiry uses a polling thread / management commands. As volume grows, move to a real task queue (Celery/RQ or PythonAnywhere scheduled tasks formalized) for emails, proposal generation, and any future async Gemini work. **Effort:** M.
- **Gemini cost & quota observability.** Token usage is tracked per message and capped org-wide (1M/24h), but there is no dashboard trend or alerting before the ceiling. Add an admin chart + a "approaching budget" alert. **Effort:** S–M.
- **Quiz test coverage.** `quiz/tests.py` is ~3 lines vs 1,500+ for content. The assessment path is under-tested relative to its importance. **Effort:** S–M.
- **Search across lessons.** As the catalog grows past ~25 lessons, users need search. Start with a simple title/`ai_context` filter. **Effort:** S.
- **Accessibility audit pass.** The design system is disciplined; formalize a WCAG-AA audit so the "go-to resource" claim holds for all learners. **Effort:** M.

---

## 6. Suggested sequencing (next 2 quarters)

1. **2.1 Streaks/XP** + **4.2 Funnel analytics** — instrument and create the habit loop. (Foundation for everything.)
2. **2.3 Public portfolio** + **3.5 Referrals** — turn learners into a growth channel.
3. **2.2 Build sandbox (guided/Gemini-eval first)** — sharpen the activation magic moment.
4. **2.4 Catalog freshness** — make "always something new" true.
5. **4.5 Marketing studio** — accelerate top-of-funnel (per the dedicated plan).
6. **3.2 Pro tier** + **3.6 Payment localization** — expand revenue per user and conversion.

Everything in Tier 3 / §5 sequences opportunistically against the above.

---

## 7. Out of scope (deliberately not doing)

- A native iOS/Android app before the PWA (2.5) proves the mobile retention thesis.
- A general-purpose code IDE in-browser — the audience is non-technical; the *guided* sandbox (2.2) is the right altitude.
- English/US expansion before pt-BR — LATAM Spanish + Portuguese is the focused wedge.
- Replacing the one-time $1,999 offer with subscription — the headline offer is a conversion asset; subscription is additive only (3.2).
