# YoCode — Marketing Content Studio (Gemini-Powered) — Build Plan

**Status:** PROPOSAL — for discussion. **Nothing is built yet.** This document is the plan to approve before any code is written.
**Last updated:** 2026-05-30
**Companion to:** `PRD_YoCodeV3.md`, `Marketing.md`, `features_debt.md §4.5`, `design_rules.md`, `pdf_desing.md`
**Author intent (from `bugs.md` #3):** an in-platform feature, powered by Gemini, that lets the super-user generate fully-formed, ready-to-share marketing content from anywhere — so that no matter where the founder is, they can create marketing assets and publish them directly. **The strategic goal right now: go get as many clients as possible.**

---

## 1. The goal, stated plainly

Turn the marketing strategy in `Marketing.md` from "founder manually writes everything" into **"open the studio, pick a goal, get publish-ready content in 30 seconds, copy/download, post."**

The feature must:
- Produce **ready-to-share** assets, not raw model dumps: a TikTok script with hook + beats + CTA, an IG caption with hashtags, a LinkedIn post, a carousel outline, an email.
- Be usable **from a phone** (founder is mobile, often away from a desk).
- Stay **on-brand** automatically (voice, Spanish-MX, no em-dashes, the positioning in `Marketing.md §1`).
- Reuse the **existing Gemini infrastructure** (`apps/assistant/gemini_service.py`) — not a parallel integration.
- Be **super-user only** at launch (it's an internal growth tool first; a sellable B2B feature later).

Out of scope for v1 (explicitly): auto-posting to TikTok/IG/LinkedIn APIs, image/video *generation*, multi-user team accounts, scheduling. v1 generates **text/script/caption assets** the founder copies or downloads and posts manually. (Direct-publish is a Phase 3 stretch — see §9.)

---

## 2. Why this fits YoCode (not a bolt-on)

- The Gemini pipeline already exists and is battle-tested for **structured generation**: the franchise/MVP proposal generators (`apps/landing/proposal_service.py`, `mvp_proposal_service.py`) already ask Gemini for **structured JSON**, persist it, have a **deterministic fallback** when the API is down, and render branded **PDFs**. The studio is the *same shape* of feature pointed at marketing instead of proposals.
- Admin-gating, audit logging (`AdminAuditLog`), and rate limiting (`core.rate_limit`) all exist and apply directly.
- The brand voice and copy rules are already codified (`Brand_Esp.md`, `design_rules.md §33` no em-dashes). The system prompt enforces them once, centrally.

This is **reuse, not greenfield** — which is why the effort is L, not XL.

---

## 3. Proposed architecture

### 3.1 New Django app: `apps/marketing`
Mirrors the structure of `apps/landing`'s proposal subsystem.

```
apps/marketing/
├── __init__.py
├── apps.py
├── models.py            # MarketingAsset, MarketingCampaign (optional), MarketingStudioConfig
├── views.py             # StudioView, GenerateAssetView, AssetListView, AssetDetailView, RegenerateView
├── urls.py
├── content_service.py   # generate_marketing_asset() — Gemini call + fallback (mirrors proposal_service.py)
├── prompts.py           # per-format prompt templates + brand system prompt
├── asset_pdf.py         # OPTIONAL: branded PDF export (per pdf_desing.md), Phase 2
├── admin.py
├── tests.py
└── templates/marketing/
    ├── studio.html       # the generator UI (mobile-first)
    ├── asset_list.html    # history / library
    └── asset_detail.html  # view + copy + regenerate one asset
```

### 3.2 Reuse, don't duplicate
- **Gemini calls** go through a thin wrapper over `apps.assistant.gemini_service.get_gemini_service()` (or a dedicated `MarketingGeminiService` that reuses the same client + retry/backoff logic). **Do not** instantiate a second `genai.Client`.
- **Config** (`MarketingStudioConfig` singleton) follows the `AIAssistantConfig` pattern: model name (`gemini-2.0-flash` default, `gemini-2.5-pro` for higher-quality long form), temperature (higher, ~0.9, for creative), max tokens, enabled flag, and the **brand system prompt**.
- **Token budget**: marketing generations count against a *separate* daily budget (so they never starve the learner-facing AI tutor's 1M/24h org budget). New field on the config.
- **Access control**: `AdminRequiredMixin` from `core.mixins`. Log every generation to `AdminAuditLog` with a new action `generated_marketing_asset`.
- **Rate limit**: `RateLimitMixin` on `GenerateAssetView` (e.g. 20/min) to prevent runaway cost.

---

## 4. Data model (proposed)

```python
class MarketingAsset(models.Model):
    # --- Inputs (what the user asked for) ---
    asset_type = CharField(choices=ASSET_TYPES)      # tiktok_script, ig_caption, ig_carousel,
                                                     # linkedin_post, email, youtube_script, x_thread
    business_line = CharField(choices=LINES)         # course | franchise | mvp | general
    goal = CharField(choices=GOALS)                  # awareness | trial_signup | purchase | b2b_lead
    topic = CharField(max_length=300)                # founder's free-text idea / angle
    content_pillar = CharField(choices=PILLARS, blank=True)  # maps to Marketing.md §3 pillars
    tone = CharField(default='energetico')           # energetico | profesional | educativo
    extra_instructions = TextField(blank=True)

    # --- Output (what Gemini returned, structured) ---
    title = CharField(max_length=200)                # internal label
    hook = TextField(blank=True)                     # the first 2 seconds / opening line
    body = TextField()                               # script beats / caption / post body
    cta = TextField(blank=True)                      # call to action
    hashtags = TextField(blank=True)                 # space-separated, channel-appropriate
    structured_payload = JSONField()                 # full parsed JSON (carousel slides, beats, etc.)
    raw_gemini_response = TextField()                # for debugging / regeneration

    # --- Metadata ---
    generated_by = ForeignKey(User)                  # the super-user
    gemini_model = CharField()                       # 'gemini-2.0-flash' or 'fallback'
    tokens_used = PositiveIntegerField(default=0)
    status = CharField(choices=[draft, ready, published, archived], default='ready')
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)


class MarketingStudioConfig(models.Model):  # singleton, mirrors AIAssistantConfig
    brand_system_prompt = TextField(default=DEFAULT_BRAND_PROMPT)
    model_name = CharField(default='gemini-2.0-flash')
    temperature = FloatField(default=0.9)
    max_output_tokens = PositiveIntegerField(default=2048)
    daily_generation_limit = PositiveIntegerField(default=200)   # per-day cap, separate from tutor
    daily_token_budget = PositiveIntegerField(default=500_000)   # separate from tutor's 1M
    is_enabled = BooleanField(default=True)
```

`MarketingCampaign` (optional, Phase 2): groups assets by campaign so the founder can generate "5 TikToks + 3 carousels + 1 email for the trial-signup push" in one batch.

---

## 5. The generation flow

```
Founder opens /studio/  (mobile-first form)
   │
   ▼
Picks: asset_type, business_line, goal, content_pillar, topic (free text), tone
   │
   ▼
GenerateAssetView.post()
   ├─ AdminRequiredMixin + RateLimitMixin gate
   ├─ check daily_generation_limit + daily_token_budget (MarketingStudioConfig)
   ├─ content_service.generate_marketing_asset(params)
   │     ├─ build prompt from prompts.py (brand system prompt + per-format template + inputs)
   │     ├─ call gemini_service (reuse client + retry/backoff)
   │     ├─ request STRUCTURED JSON (hook/body/cta/hashtags/slides...)
   │     ├─ parse + validate; on failure → _build_fallback_asset() (deterministic template)
   │     └─ return structured dict + tokens_used + model
   ├─ persist MarketingAsset
   ├─ AdminAuditLog: generated_marketing_asset
   └─ render asset_detail.html with copy buttons
   │
   ▼
Founder reviews → "Regenerar" (new variation) | edits inline | "Copiar" each block | "Descargar PDF" (Phase 2)
   │
   ▼
Posts manually to TikTok/IG/LinkedIn  (direct-publish = Phase 3)
```

**Key design decision — structured JSON like the proposal generators.** We ask Gemini for JSON (`{"hook": "...", "body": "...", "cta": "...", "hashtags": [...], "slides": [...]}`) so the UI can render copy-per-block (founder copies just the caption, or just the hashtags) instead of one blob. This mirrors `proposal_service.py` exactly and inherits its fallback discipline.

---

## 6. Prompt design (`prompts.py`)

- **One brand system prompt** (in `MarketingStudioConfig`, admin-editable) that encodes: positioning (`Marketing.md §1`), voice rules (Spanish-MX, `tú`, no em-dashes, no undefined jargon), the three proof-claims, and "output must be ready to publish."
- **Per-format templates** that specify the exact structure required for each `asset_type`:
  - `tiktok_script`: hook (first 2s) + 3–5 beats + on-screen text suggestions + CTA + 3–5 hashtags.
  - `ig_caption`: scroll-stopping first line + body + CTA + 8–12 hashtags.
  - `ig_carousel`: 5–8 slides, each with a headline + 1-line body; final slide = CTA.
  - `linkedin_post`: hook line + story/value + business-outcome framing + CTA (B2B-aware).
  - `email`: subject + preheader + body + single CTA (reuses `notifications` voice).
  - `youtube_script` / `x_thread`: analogous.
- Each template injects `business_line` + `goal` so a `franchise` + `b2b_lead` asset speaks to universidades/empresas, while a `course` + `trial_signup` asset speaks to individual learners.
- **Few-shot examples** from real winning content get added over time (a feedback loop: mark an asset "published + worked" → it becomes a few-shot example).

---

## 7. UI / UX (mobile-first, per `design_rules.md`)

- **`studio.html`**: a single-screen form, thumb-friendly. Big segmented controls for asset_type and goal, a free-text "tu idea" box, a generate button. Follows the design system (brand gradients, `icon-glass`, Heroicons v2, stroke-width 1.5, `p-5 md:p-7` responsive padding). No em-dashes.
- **Result view**: each output block (hook / body / cta / hashtags / each carousel slide) in its own card with a **one-tap "Copiar" button**. A "Regenerar" button for a fresh variation, and a "Regenerar con instrucciones" box (mirrors `AdminRefineProposalView` — founder types "hazlo más corto" → Gemini revises).
- **Library (`asset_list.html`)**: history of generated assets, filterable by line/goal/status, so the founder can reuse and track what's been published.
- **Optimized for both mobile and desktop** (explicit requirement): single-column thumb flow on phone, two-column (form + live result) on desktop.

---

## 8. Reliability, cost, security

- **Fallback (no silent failure).** If `GEMINI_API_KEY` is missing or Gemini is unreachable, `_build_fallback_asset()` returns a deterministic on-brand template the founder can edit — exactly like the proposal generators. The feature never hard-crashes.
- **Cost control.** Separate `daily_token_budget` + `daily_generation_limit` so the studio can never drain the learner-facing tutor budget. Default `gemini-2.0-flash` (cheap/fast); `gemini-2.5-pro` only when the founder opts into "alta calidad" for long-form.
- **Observability.** Token usage stored per asset; surface a small admin trend (ties into `features_debt.md §5` Gemini observability).
- **Security.** Super-user only (`AdminRequiredMixin`); rate-limited; every generation audit-logged. No user PII enters prompts. Generated content is internal until the founder chooses to publish.
- **Brand-safety.** The system prompt forbids em-dashes and undefined jargon; a lightweight post-check can flag/strip `—` before display (consistent with the existing `test_..._no_em_dashes` regression-test culture).

---

## 9. Phasing

| Phase | Scope | Effort |
|-------|-------|--------|
| **Phase 1 — MVP (approve to start)** | New `apps/marketing` app; `MarketingAsset` + `MarketingStudioConfig`; reuse Gemini service; 4 core formats (tiktok_script, ig_caption, ig_carousel, linkedin_post); structured-JSON generation + fallback; mobile-first studio UI with copy-per-block; super-user gating + audit + rate limit; tests. | **L** (1–2 wks) |
| **Phase 2 — Productivity** | Email + youtube + x_thread formats; "Regenerar con instrucciones"; asset library + status tracking; branded **PDF export** (`asset_pdf.py` per `pdf_desing.md`) for carousels/scripts; `MarketingCampaign` batch generation; few-shot learning loop. | **M** |
| **Phase 3 — Distribution (stretch)** | Direct-publish integrations (LinkedIn API first, then IG Graph / TikTok), scheduling, multi-channel one-click. Also: open the studio as a **sellable B2B feature** for franchise partners. | **L–XL** |

---

## 10. Testing contract (per platform convention)

Following the existing test discipline (427 tests, proposal-generator test pattern):
1. `test_generate_asset_returns_structured_payload` — valid JSON with required keys per format.
2. `test_fallback_when_gemini_unavailable` — missing API key → deterministic asset, no crash (mirror proposal fallback tests).
3. `test_studio_requires_admin` — non-super-users get 403 (IDOR/permission test).
4. `test_no_em_dashes_in_generated_or_fallback_content` — brand regression guard.
5. `test_token_budget_enforced` — generation blocked when daily budget exhausted; tutor budget untouched.
6. `test_rate_limit_on_generate_view` — excess requests throttled.
7. `test_audit_log_written_on_generation` — `generated_marketing_asset` entry created.
8. PDF tests (Phase 2) per `pdf_desing.md §9` if PDF export ships.

---

## 11. Open questions to resolve before building

1. **Direct-publish in scope for v1, or copy/paste only?** (Recommendation: copy/paste v1; APIs are Phase 3 — they add OAuth complexity and platform-review risk that would delay the core value.)
2. **Image/video generation?** (Recommendation: out of v1. Text/scripts first; evaluate Gemini image or a separate tool later. The founder shoots video; the studio writes the script + caption.)
3. **Which 4 formats for Phase 1?** (Recommendation: tiktok_script, ig_caption, ig_carousel, linkedin_post — covers the `Marketing.md` launch trio.)
4. **Separate Gemini budget number?** Propose 500k tokens/day for marketing, fully isolated from the tutor's 1M/24h.
5. **Should winning assets feed back as few-shot examples automatically, or curated by the founder?** (Recommendation: curated — founder marks "esto funcionó," it joins the example pool.)

---

## 12. Recommendation

Approve **Phase 1** as scoped: a super-user-only, mobile-first, Gemini-powered studio that generates publish-ready text assets for the four launch formats, reusing the proven proposal-generation architecture (structured JSON + fallback + audit + budget isolation). It is **low-risk reuse** of infrastructure that already works, directly serves the stated goal — *go get as many clients as possible* — and is the production engine behind the `Marketing.md` content plan. Defer direct-publish and media generation to later phases so v1 ships fast and starts compounding the content library now.

**Nothing here is built. This is the plan to discuss and approve first, per the request.**
