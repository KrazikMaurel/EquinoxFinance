# YoCode — Marketing Image Engine v2 — Build Plan

> ## ⛔ DECISION (2026-06-01): CANVA DEPRECATED — in-platform engine adopted
> Canva Connect was evaluated and **rejected**: Brand Template autofill requires a
> **Canva Enterprise** plan (custom quote, 100-seat minimum, **~$18k–$50k/yr**) — far
> beyond budget for a solo founder. **We now build everything in-platform, for free.**
>
> **Implemented (Phase 1):** the marketing image generator's new primary tier renders an
> on-brand **HTML/CSS template → PDF (WeasyPrint) → PNG (PyMuPDF)**, with the existing
> Gemini "Nano Banana" image and the deterministic Pillow card as automatic fallbacks
> (the ladder never hard-fails). Files: `apps/marketing/html_image_service.py`,
> `templates/marketing/image_html/social_card.html`, wired into
> `image_service.generate_marketing_image()`. The Canva client (`canva_service.py`) was
> **removed**; the analysis below (esp. §7b) is kept as the decision record.
>
> Sections referencing "Canva / Tier 1 / Enterprise" below are **historical** — read §0,
> §7b, and this banner for the current approach.

**Status:** PHASE 1 IMPLEMENTED (in-platform HTML engine). Canva path deprecated.
**Last updated:** 2026-06-01
**Owner:** Founder / super-user (admin-only feature)
**Companion to:** `PRD_YoCodeV3.md`, `gemini_marketing_studio_plan.md`, `Marketing.md`, `Brand_Esp.md`, `design_rules.md`, `pdf_desing.md`
**Author intent (from `bugs.md` #0):** an in-platform marketing engine that creates all marketing images, templates and announcements — *more suitable, more visually appealing, more professional* social-media imagery in seconds — reusable across all future "YoCode-like" platforms.

---

## 0. TL;DR (read this first)

Today YoCode already generates marketing images two ways (see `apps/marketing/image_service.py`):

1. **Nano Banana** — Gemini image model (`gemini-2.5-flash-image-preview`) renders an illustrated PNG from a prompt.
2. **Pillow composer** — a deterministic, on-brand gradient card (logo + headline + subtext + CTA). Always works, never fails.

The weakness: **Nano Banana output is inconsistent** (text inside AI images is often garbled, logo placement is unreliable, brand colors drift) and the **Pillow card, while reliable, looks templated** — it cannot match the polish of a designed Canva asset.

**The plan:** insert **Canva** as the new top tier. Gemini stops trying to *draw* the whole poster and instead becomes the **art director / copy strategist**: it produces a structured creative brief (copy + layout intent + imagery direction). We then **autofill a pre-designed Canva Brand Template** with that brief and **export a finished PNG**. Gemini-generated imagery (Nano Banana) becomes an *ingredient* (a background/hero asset uploaded into the Canva design), not the whole output.

Result is a **three-tier degradation ladder** — Canva → Nano Banana → Pillow — so quality goes way up *and* the feature still never hard-fails.

```
┌──────────────────────────────────────────────────────────────────┐
│  Tier 1  CANVA AUTOFILL  (best: designer-grade, perfect brand)     │
│          Gemini brief ─▶ autofill Brand Template ─▶ export PNG      │
│          (optional: Nano Banana hero image uploaded as Canva asset) │
├──────────────────────────────────────────────────────────────────┤
│  Tier 2  NANO BANANA     (good: AI illustration, current behavior)  │
├──────────────────────────────────────────────────────────────────┤
│  Tier 3  PILLOW COMPOSER (reliable: branded card, current fallback) │
└──────────────────────────────────────────────────────────────────┘
```

**Critical dependency:** Canva's **Autofill API + Brand Template API require a Canva Enterprise organization**. See §9. If Enterprise is not available, we still ship the *Canva-export* path against manually-created designs, or defer Tier 1 and ship the Gemini-brief improvements to Tiers 2–3 first.

---

## 1. The goal, stated plainly

> Open the Image Studio, type a topic, pick a platform → get a **publish-ready, designer-quality, perfectly on-brand image** in ~20–40 seconds → download → post.

Concretely v2 must:

- **Look professionally designed**, not "generated": real typography, real layout grids, brand colors locked, logo placed correctly every time.
- **Keep text crisp and correct** (AI image models still mangle Spanish text — Canva renders real fonts, so headlines are always legible and accent-correct: á, é, í, ó, ú, ñ, ¡, ¿).
- **Stay 100% on-brand automatically** — YoCode palette, fonts, logo, voice (Spanish-MX, informal *tú*, **no em-dashes** per `design_rules.md §33`).
- **Never hard-fail** — if Canva is down, unconfigured, or out of quota, silently fall to Nano Banana, then to the Pillow card. The admin always gets an image.
- **Reuse existing infrastructure** — the `apps/marketing` app, `MarketingStudioConfig`, the isolated token budget, `AdminRequiredMixin`, `RateLimitMixin`, `AdminAuditLog`. This is an *extension* of the existing image pipeline, not a parallel one.
- **Be portable** — built as a self-contained `apps/marketing/canva_service.py` client so the same engine drops into future YoCode-like platforms by swapping brand templates + env vars.

**Out of scope for v2:** auto-posting to IG/TikTok/LinkedIn, video generation, multi-user team seats, a full drag-and-drop editor inside YoCode. The admin downloads the PNG and posts manually (a "Edit in Canva" deep-link is a Phase 3 stretch — see §8).

---

## 2. Why combine Gemini + Canva (instead of either alone)

| Capability | Gemini alone (Nano Banana) | Pillow alone | **Gemini + Canva (v2)** |
|---|---|---|---|
| Layout quality | Unpredictable | Templated, rigid | **Designer-grade, art-directed** |
| Text legibility / accents | Often garbled | Perfect | **Perfect (real fonts)** |
| Brand consistency | Drifts | Locked | **Locked (Brand Kit + Template)** |
| Imagery richness | Rich illustration | Flat gradient | **Rich (AI hero) + designed frame** |
| Reliability | Flaky | 100% | **100% (degradation ladder)** |
| Copy quality | n/a (separate text call) | n/a | **Gemini strategist drafts copy** |

The two tools are complementary: **Gemini is great at language and ideation, weak at typesetting; Canva is great at typesetting and brand control, but needs someone to feed it copy and creative direction.** Gemini becomes the brain, Canva becomes the hands.

Everything around it already exists in YoCode:
- The marketing app, models, studio UI, budget isolation, audit log, rate limiting (`apps/marketing/`).
- The Gemini client pattern (`from google import genai`) used in `image_service._generate_copy` and `_nano_banana`.
- The brand voice + palette codified in `models.THEME_GRADIENTS`, `Brand_Esp.md`, `design_rules.md`.

This is **reuse + one new external integration (Canva)** — effort **L**, not XL.

---

## 3. The hybrid pipeline (end-to-end)

### 3.1 Conceptual flow

```
ADMIN INPUT                    GEMINI (art director)              CANVA (designer)
────────────                   ─────────────────────             ─────────────────
topic, platform,        ──▶    1. Draft copy (headline/      ──▶  3. Pick Brand Template
purpose, theme,                   subtext/cta) — already            for (platform, layout)
style, extra notes                exists in _generate_copy()   ──▶  4. (optional) Upload Nano
                                2. NEW: produce a structured        Banana hero image as a
                                   "creative brief": layout            Canva asset
                                   archetype, imagery prompt,    ──▶  5. Autofill template data
                                   accent color, which template       fields (text + image refs)
                                   family to use                 ──▶  6. Export design → PNG
                                                                 ──▶  7. Download PNG bytes
                                                                       save to MarketingImage.image
```

### 3.2 Step-by-step

1. **Copy generation (exists).** Reuse `image_service._generate_copy(params)` → `{headline, subtext, cta}`, already on-brand with the deterministic fallback.

2. **Creative brief (new, small Gemini call).** A new `_generate_creative_brief(params, copy)` asks Gemini for a compact JSON: which **layout archetype** fits (`hero_left`, `centered_bold`, `quote_card`, `stat_spotlight`, `event_invite`), a one-line **imagery prompt** for the hero image, and the **accent color** to use. This maps the free-text topic onto a finite set of templates we actually have in Canva. (Can be merged into the copy call to save a round-trip — see §6.3.)

3. **Template resolution.** `canva_service.resolve_brand_template(platform, archetype)` maps `(platform, archetype)` → a configured Canva `brand_template_id` (stored in `MarketingStudioConfig`, see §5). Each template exposes named **data fields** (e.g. `headline`, `subtext`, `cta`, `hero_image`, `accent`).

4. **Hero image (optional).** If the chosen archetype wants imagery, call the existing `_nano_banana()` to render a clean **background/hero** (no text in it — much more reliable than asking the model to render a full poster), then `POST /v1/asset-uploads` to push those bytes into Canva and get an `asset_id`.

5. **Autofill.** `POST /v1/autofills` with `brand_template_id` + a `data` map:
   ```json
   {
     "brand_template_id": "DAF...",
     "data": {
       "headline": { "type": "text", "text": "Construye tu app sin programar" },
       "subtext":  { "type": "text", "text": "En español, paso a paso." },
       "cta":      { "type": "text", "text": "Empieza gratis" },
       "hero_image": { "type": "image", "asset_id": "Msd..." }
     }
   }
   ```
   Poll `GET /v1/autofills/{jobId}` until `status: success` → yields a `design.id`.

6. **Export.** `POST /v1/exports` with the `design_id` and `format: { type: "png" }`. Poll `GET /v1/exports/{jobId}` until `success` → returns a signed download `url`.

7. **Persist.** Download the PNG bytes, `MarketingImage.image.save(...)`, set `generation_source='canva'`, store `canva_design_id`, `canva_template_id`, token/credit metadata, `status='ready'`. Redirect to the existing `image_detail` view — **no UI change required** for the result page.

### 3.3 The degradation ladder (the part that makes it safe)

`generate_marketing_image()` becomes an orchestrator that tries tiers in order and **logs which tier produced the asset**:

```
try Tier 1 (Canva) ── if CANVA_ENABLED and template resolves and job succeeds ──▶ source='canva'
   └─ on ANY failure (no Enterprise, no token, API error, timeout, quota) ─┐
try Tier 2 (Nano Banana) ── existing _nano_banana() ──▶ source='nano_banana'  │
   └─ on failure ─┐                                                            │
try Tier 3 (Pillow) ── existing compose_image() ──▶ source='composed'  ◀──────┘
   (cannot fail — no network, no key)
```

This preserves today's guarantee ("the feature never fails") while adding a much better best-case. Each tier is independently feature-flagged.

---

## 4. Architecture & new files

```
apps/marketing/
├── image_service.py        # MODIFIED: generate_marketing_image() becomes the
│                           #   tiered orchestrator; keep _generate_copy,
│                           #   _nano_banana, compose_image as-is (Tiers 2/3).
├── canva_service.py        # ✅ SCAFFOLDED (2026-06-01): thin Canva Connect client
│                           #   + the Tier-1 pipeline:
│                           #   - CanvaClient (auth, asset upload, autofill
│                           #     create/poll, export create/poll, download)
│                           #   - OAuth helpers (PKCE, code exchange, refresh)
│                           #   - generate_canva_image(params, copy, brief) -> bytes|None
│                           #   - resolve_brand_template(platform, archetype)
│                           #   Imports clean pre-migration; returns None until
│                           #   models + OAuth views + flag are wired.
├── canva_oauth.py          # NEW: OAuth 2.0 + PKCE connect/callback views + token store
├── brief_service.py        # NEW (small): _generate_creative_brief() Gemini call
├── models.py               # MODIFIED: + CanvaConnection, + MarketingImage fields,
│                           #   + MarketingStudioConfig Canva fields, + 'canva' source
├── views.py                # MODIFIED: ImageStudio passes new options; add Canva
│                           #   connect/disconnect/status admin views
├── urls.py                 # MODIFIED: + canva/connect, canva/callback, canva/status
├── prompts.py              # MODIFIED: + creative-brief prompt template
└── templates/marketing/
    ├── image_studio.html   # MODIFIED: "Calidad" selector (Auto / Canva / IA / Plantilla)
    │                       #   + a small "Canva conectado ✓ / Conectar" status chip
    └── canva_settings.html # NEW: connect Canva, map templates, show credit usage
```

**Design principles**
- `canva_service.py` is **self-contained and dependency-light** (uses `requests` or stdlib `urllib`; no Canva SDK lock-in) so it ports to future platforms by changing env + template IDs only.
- **No second Gemini client.** Brief + copy reuse the existing `genai.Client(api_key=...)` pattern already in `image_service.py`.
- Every Canva call is wrapped so **any exception returns `None`** and the orchestrator drops to the next tier (never a 500 for the admin).

---

## 5. Data-model changes

### 5.1 `MarketingStudioConfig` (singleton) — add Canva config

```python
# Tier-1 controls (all optional; feature is off until configured)
canva_enabled            = BooleanField(default=False)   # master switch for Tier 1
canva_brand_template_map = JSONField(default=dict)       # {"ig_post:hero_left": "DAF...", ...}
canva_default_quality    = CharField(default='auto')     # auto | canva | nano_banana | composed
canva_monthly_export_cap = PositiveIntegerField(default=200)  # cost guard (Canva export credits)
canva_exports_this_month = PositiveIntegerField(default=0)
canva_exports_reset_date = DateField(null=True, blank=True)
```

`canva_brand_template_map` keys are `"{platform}:{archetype}"`; this is what `resolve_brand_template()` reads. Admin edits it from `canva_settings.html` — no code deploy to add/swap a template.

### 5.2 New `CanvaConnection` model (OAuth token store)

```python
class CanvaConnection(models.Model):
    """Stores the Canva OAuth tokens for the connected admin/brand. Singleton-ish:
    one connection per platform install. Tokens are refreshed automatically."""
    access_token   = models.TextField()
    refresh_token  = models.TextField()
    expires_at     = models.DateTimeField()
    scope          = models.TextField(blank=True)
    connected_by   = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    canva_user_id  = models.CharField(max_length=128, blank=True)
    created_at     = models.DateTimeField(auto_now_add=True)
    updated_at     = models.DateTimeField(auto_now=True)

    def is_expired(self): ...
    def needs_refresh(self): ...   # refresh ~60s before expiry
```

> **Security:** tokens are secrets. Encrypt at rest (e.g. `django-fernet-fields` or app-level Fernet keyed from `SECRET_KEY`/env), never log them, never expose via admin list_display. See §10.

### 5.3 `MarketingImage` — add provenance fields

```python
# extend generation_source choices: + ('canva', 'Canva (plantilla de marca)')
canva_design_id   = models.CharField(max_length=128, blank=True)
canva_template_id = models.CharField(max_length=128, blank=True)
layout_archetype  = models.CharField(max_length=40, blank=True)  # hero_left, quote_card, ...
hero_image_source = models.CharField(max_length=20, blank=True)  # 'nano_banana' | '' (none)
```

Add a `used_canva` property mirroring the existing `used_ai_image`. The existing `image_detail.html` can show a small badge: *"Diseñada con Canva"* / *"Generada con IA"* / *"Plantilla de marca"*.

### 5.4 Migration

One migration adds the fields above + `CanvaConnection`. No backfill needed — defaults keep current behavior (Canva disabled → identical to today).

---

## 6. The Gemini "art director" prompt (new)

### 6.1 What it returns

A compact JSON brief that *constrains* Gemini to our real templates (so output is always renderable):

```json
{
  "archetype": "hero_left",
  "accent": "accent",
  "needs_hero_image": true,
  "hero_prompt": "fondo abstracto degradado naranja a rosa, formas suaves, sin texto, espacio limpio a la izquierda",
  "headline": "Construye tu primera app hoy",
  "subtext": "Sin saber programar. En español, paso a paso.",
  "cta": "Empieza gratis"
}
```

### 6.2 Prompt rules (extends `prompts.py`)

- Choose `archetype` **only** from the configured set for that platform (we inject the list).
- `accent` **only** from `IMAGE_THEMES` keys (so it maps to the existing palette in `THEME_GRADIENTS`).
- `hero_prompt` must say **"sin texto"** (no text) — Canva renders the text; the AI image is only the backdrop. This is the key trick that fixes garbled-text-in-AI-images.
- Same voice rules as today: Spanish-MX, informal *tú*, **no em-dashes**, short punchy headline (≤ 8 words).
- Return **JSON only** — reuse `content_service._parse_gemini_json` + `_strip_em_dashes` already imported in `image_service.py`.

### 6.3 Cost note
The brief can be **merged into the existing copy call** (`_generate_copy`) by extending its JSON schema with `archetype` / `accent` / `needs_hero_image` / `hero_prompt`. That keeps Tier 1 at **one** Gemini text call + one optional Nano Banana call — same budget profile as today plus the hero image. Recommended for v2.

---

## 7. Canva Connect integration spec

### 7.1 Auth — OAuth 2.0 + PKCE (one-time admin connect)

- New env: `CANVA_CLIENT_ID`, `CANVA_CLIENT_SECRET`, `CANVA_REDIRECT_URI`.
- Scopes requested (verified against canva.dev):
  `design:content:write design:meta:read brandtemplate:content:read brandtemplate:meta:read asset:write asset:read`
- Flow: admin clicks **"Conectar Canva"** in `canva_settings.html` → `marketing:canva_connect` redirects to Canva authorize URL (with PKCE `code_challenge`) → Canva redirects back to `marketing:canva_callback` → exchange code for tokens → store in `CanvaConnection`.
- **Token refresh:** `CanvaClient` checks `needs_refresh()` before each call and refreshes transparently via the refresh token.

### 7.2 The four Canva calls (all async jobs except upload)

| Step | Method / endpoint | Notes |
|---|---|---|
| Upload hero | `POST /v1/asset-uploads` | Body = raw image bytes + metadata header. Returns `asset.id`. Poll if async. |
| Autofill | `POST /v1/autofills` → `GET /v1/autofills/{jobId}` | Body: `brand_template_id` + `data` map (§3.2). Poll → `design.id`. |
| Export | `POST /v1/exports` → `GET /v1/exports/{jobId}` | Body: `design_id` + `format:{type:"png"}`. Poll → signed `url`. |
| Download | `GET {signed url}` | Plain HTTPS GET → PNG bytes. |

**Polling:** exponential backoff, cap ~30s total per job; on timeout → return `None` → ladder drops to Tier 2. Never block the request thread longer than a sane budget (consider a small in-request poll loop now; move to Celery/async only if needed later — current generators are synchronous, so match that for v2).

### 7.3 Brand Templates (the design assets)

These are **created once in Canva** by a designer (or the founder) for each `(platform, archetype)` we support, with **named, autofill-enabled data fields** matching §3.2 (`headline`, `subtext`, `cta`, `hero_image`, `accent`). Suggested starter set:

| Platform | Archetypes (v2 starter) |
|---|---|
| `ig_post` (1080×1080) | `hero_left`, `centered_bold`, `quote_card` |
| `ig_story` (1080×1920) | `hero_full`, `event_invite` |
| `linkedin` (1200×627) | `pro_banner`, `stat_spotlight` |
| `whatsapp` (1080×1080) | `centered_bold` |

The template IDs land in `MarketingStudioConfig.canva_brand_template_map`. Adding a new look later = design it in Canva + paste its ID in settings. **No deploy.**

---

## 7b. Low-budget alternatives to Canva (added 2026-06-01)

Canva Enterprise (custom quote, **100-seat minimum, ~$18k–$50k/yr**) is overkill for a
solo founder. The good news: **the value of "Tier 1" was never Canva specifically** — it
was *"fill a pre-designed template with text + an image and get a crisp, on-brand PNG."*
That capability is available far cheaper, or for free. The `canva_service.py` architecture
(create job → poll → download) ports to any of these with minimal change.

### Option A — $0/month, self-hosted (RECOMMENDED to start)
Improve what YoCode **already has**, no new vendor:

1. **Gemini "Nano Banana" (already integrated).** Cost is just Gemini API tokens
   (≈ a few US cents per image), not a subscription. Improve it by prompting for a
   **text-free background only** and laying our own text on top (fixes garbled text).
2. **HTML/CSS → PNG with WeasyPrint, or SVG → PNG with cairosvg** — both are pure-Python,
   run **in-process on PythonAnywhere** (no browser, no SaaS), and are **free**. We already
   render branded **PDFs** with reportlab (`lesson_pdf.py`, `event_pdf.py`, `sales_pdf.py`);
   this is the *same skill* pointed at images. Design templates in HTML/Tailwind-ish CSS or
   SVG with `{{ placeholders }}`, fill in the Gemini copy, rasterize → designer-grade output
   with **crisp real fonts** (perfect Spanish accents).
3. **Enhanced Pillow composer** — more layout archetypes for the existing free Tier-3 card.

> Note: a **headless browser** (Playwright/Puppeteer) would give pixel-perfect HTML→PNG, but
> PythonAnywhere's sandbox makes running Chromium impractical — hence WeasyPrint/cairosvg
> (no browser needed) or an external HTML-to-image API instead.

### Option B — ~$0–$29/month, "Canva-like but API-first" SaaS
Same autofill-a-template→export flow as the Canva plan, **without Enterprise**. Reuses
`canva_service.py` almost verbatim (swap endpoints/auth):

| Service | Entry price | Free tier | Notes |
|---|---|---|---|
| **APITemplate.io** | $29/mo (1,000 renders) | **50/mo free** | Image **and** PDF; good middle ground. |
| **Placid.app** | $19/mo (500 renders) | trial only (no permanent free) | Cheapest paid; credit rollover. |
| **htmlcsstoimage.com** | free 50/mo, then ~$10/1,000 | **50/mo free** | You design in HTML/CSS (familiar); cheapest at low volume. |
| **Templated.io** | low-cost | free tier | Canva-like editor + API. |
| ~~Bannerbear~~ | $49/mo | none | More than we need (adds video). |
| ~~Canva Enterprise~~ | ~$18k–$50k/yr | n/a | **Rejected: too expensive.** |

### Recommendation
**Start with Option A (free).** Ship: Gemini text-free background + a small set of
**HTML/SVG templates rendered with WeasyPrint/cairosvg** as the new high-quality tier, on
top of the existing Pillow fallback. $0/month, no OAuth, no Enterprise, works on
PythonAnywhere today. If volume/quality later justifies it, **add APITemplate.io or Placid
(~$19–$29/mo)** as a drop-in upgrade using the same service pattern. Park the Canva
Enterprise path indefinitely. The `canva_service.py` already written stays as a reference
implementation of the pattern (and is reusable for Placid/APITemplate).

---

## 8. Phased rollout

**Phase 0 — Decisions & access (blocking).** Confirm Canva **Enterprise** availability (§9). Create a Canva developer integration, get client id/secret, design the first 2–3 Brand Templates with named fields.

**Phase 1 — Plumbing (no UI promise).** `canva_service.py` + `canva_oauth.py` + `CanvaConnection` + config fields + migration. Admin can connect Canva and we can run an end-to-end autofill→export from a Django shell. Feature flag **off**.

**Phase 2 — Wire into the studio.** Extend `_generate_copy` into the creative brief; make `generate_marketing_image()` the tiered orchestrator; add `canva_settings.html` (connect + template map + usage). Add a **"Calidad"** selector to `image_studio.html`: *Auto (recomendado) · Canva · IA · Plantilla*. Default **Auto** = the full ladder. Ship to admin behind `canva_enabled`.

**Phase 3 — Polish & stretch.** Per-archetype previews in the studio; "Editar en Canva" deep-link (open the generated `design_id` in Canva for manual tweaks); A/B variant generation (autofill the same brief into 2 templates, show both); monthly export-credit dashboard. *Stretch:* schedule/auto-post integrations.

---

## 9. Risks, dependencies & decisions needed

| # | Risk / dependency | Mitigation |
|---|---|---|
| 1 | **Autofill + Brand Template APIs require a Canva Enterprise org.** This is the single biggest gate. **Pricing (2026):** Canva does **not** publish Enterprise pricing — it is custom-quoted by sales with a **100-seat minimum**; reported real contracts land roughly **$8–$20 per user / month** (typical annual deals ~$18k–$50k). Sales contact required for an exact quote. By contrast Canva **Pro (~$15/mo)** and **Teams/Business (~$10/user/mo)** are self-serve but **do NOT** include the Autofill/Brand-Template APIs. | Confirm before Phase 1. If no Enterprise: (a) ship Tiers 2–3 improvements now (better hero prompts, more Pillow layouts), and/or (b) use only the **Export API** against a small set of manually-duplicated designs (less automated), and revisit Enterprise later. |
| 2 | Canva export **credits / rate limits** → cost. | `canva_monthly_export_cap` guard + monthly counter; ladder falls back to free Tiers 2/3 when cap hit. |
| 3 | Latency: autofill + export are async jobs (could be several seconds). | In-request polling with a hard ~30s budget; show a spinner; on timeout drop to Tier 2 so the admin still gets an image fast. |
| 4 | OAuth token storage = secrets at rest. | Encrypt tokens (§10); never log; restrict admin exposure. |
| 5 | Brand Template field names must match our `data` keys exactly. | Document the required field names; `canva_settings.html` shows a validation check ("template missing field: cta"). |
| 6 | Nano Banana hero still occasionally low quality. | Prompt it for **background only, no text**; if upload fails, autofill a solid/gradient brand color instead — template still looks designed. |
| 7 | Portability to future platforms. | Keep all brand specifics in config/env + template IDs; `canva_service.py` carries zero YoCode-hardcoded strings. |

**Open decisions for the founder:**
1. **Is a Canva Enterprise plan available / acquirable?** (Determines whether Tier 1 ships now or is deferred.)
2. Who designs the initial Brand Templates — founder in Canva, or a contractor? (Quality of Tier 1 = quality of these templates.)
3. Synchronous polling acceptable for v2, or invest in async/Celery now? (Recommend: synchronous, match existing generators.)
4. Default quality = **Auto** (ladder)? (Recommended.)

---

## 10. Security, cost & guardrails (reuse what exists)

- **Access:** admin-only — `AdminRequiredMixin` on every new view (studio, settings, connect, callback). Same as the current image studio.
- **Rate limit:** keep `RateLimitMixin` on `GenerateImageView`; add a separate limiter on the Canva connect/callback routes.
- **Audit:** extend the existing `_audit(...)` calls — log `generated_marketing_image ... source=canva design_id=...`, `canva_connected`, `canva_disconnected`.
- **Budget isolation:** Gemini text/brief calls keep counting against the marketing token budget (`MarketingStudioConfig.daily_token_budget`) — already isolated from the AI-tutor budget. Canva exports counted separately via `canva_monthly_export_cap`.
- **Secrets:** `CANVA_CLIENT_SECRET` + OAuth tokens in env / encrypted DB, never in git, never logged. Add to `.env.example` as placeholders.
- **Fail-safe:** every external call wrapped; **the admin can never get a 500** — worst case is the Pillow card, exactly like today.

---

## 11. Testing plan

- **Unit (mocked Canva):** `resolve_brand_template` mapping; ladder selection (Canva → Nano → Pillow) under each failure mode; token refresh logic; brief JSON parsing + em-dash stripping.
- **Unit (no network):** Tier 3 still produces a valid PNG (existing `compose_image` tests stay green).
- **Integration (live, manual, behind a flag):** one real end-to-end connect → autofill → export → download against a sandbox template.
- **Regression:** with `canva_enabled=False`, `generate_marketing_image()` output is **byte-for-byte the same path as today** (Nano Banana → Pillow). This is the safety net that lets us merge Phase 1 with zero user-visible change.

---

## 12. Summary

We turn Gemini into the **art director** and Canva into the **designer**, stacked on top of today's reliable Pillow fallback:

- **Quality up:** designer-grade, perfectly on-brand, crisp Spanish text.
- **Risk flat:** the existing never-fail guarantee is preserved via the degradation ladder.
- **Reuse-first:** same app, same budget isolation, same admin gating, same audit log — one new external integration (Canva) and a few model fields.
- **Portable:** a clean `canva_service.py` + config-driven templates drop into the next YoCode-like platform with only env + template-ID changes.

**Next action:** answer the four open decisions in §9 — above all, **confirm Canva Enterprise access** — then start Phase 1 plumbing.
