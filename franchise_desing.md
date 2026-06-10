# YoCode — Franchise Page Design Rules

**Last updated:** 2026-05-25 (v3.65)
**Companion to:** `design_rules.md`, `lessons_desing.md`, `pdf_desing.md`, `PRD_YoCode.md`
**Audience:** the engineer (or Claude Code) writing or refreshing the B2B funnel pages — `/franquicia/` and its mirror `/mvp/` (v3.56).
**Purpose:** the **single source of truth for what the franchise page (and its mvp twin) must look like.** Use this file to audit `apps/landing/templates/landing/franchise.html` and `apps/landing/templates/landing/mvp.html` whenever a section is added, refreshed, or reviewed. Every rule below is testable: open the page, run through the audit checklist in §11, fix what doesn't match.

This document does **not** override `design_rules.md` — it specializes it for the B2B sales-funnel surfaces. Whenever something is unspecified here, fall back to `design_rules.md`. The franchise page has a stricter palette than the rest of the site; rules below take precedence when they conflict.

---

## 0. Why this page is special

`/franquicia/` is the highest-revenue surface on the platform. Each conversion is a paid academy build (four-to-five figures). Mobile is the founders' explicit **primary** sales channel for the B2B funnel (per v3.20 / v3.61). Therefore:

- **Mobile-first is non-negotiable.** Every component must look as polished at 375 px as at 1280 px. Test at 375 px before declaring a section done.
- **Visual sophistication matters more than on the rest of the site.** Enterprise prospects evaluate sellers by their own website's polish.
- **Copy must read as honest and disciplined.** No marketing fluff, no contradictions with the hosting/domain disclaimer, no jargon B2B decision-makers in Mexico won't understand.

The `/mvp/` page mirrors this same skeleton (v3.56 contract) with different copy — same chrome, different product. Both must follow this document.

---

## 1. Page anatomy (mandatory order)

The franchise page body has exactly these sections, in this order. Skipping or reordering is a design violation.

```
1. HERO                     — slate-900 dark, back-nav pill, eyebrow, H1, subtitle,
                              primary CTA, trust line, trust-stats row, audience chips.
2. WHY YOCODE               — white, comparison panel + 3 numbered benefit cards.
3. QUÉ TE ENTREGAMOS        — slate-900 dark, 8 feature cards in 2-col mobile /
                              4-col desktop grid.
4. PLAN DE INVERSIÓN        — white, "Incluido en cada plan" trust strip + 3 tier
                              cards + "Not sure?" CTA capture band + hosting
                              footnote. Anchored with id="planes".
5. CTA BAND                 — slate-900 dark, single H2 + paragraph + primary CTA.
```

Light/dark alternation is part of the contract: **dark → light → dark → light → dark.** Inserting two consecutive light or dark sections is a violation — break the rhythm only if you also delete the section that lost its alternation partner.

---

## 2. Color palette

The franchise page uses a **strictly disciplined** subset of the site palette. **Do not** introduce any color outside this table without first updating this document.

### 2.1 Brand colors

| Token | Hex | Use |
|-------|-----|-----|
| `brand-50` | `#eff6ff` | Eyebrow pill background (light), trust-strip panel background, benefit-card outcome footer band |
| `brand-100` | `#dbeafe` | Eyebrow pill border (light), chip backgrounds, trust-strip border |
| `brand-200` | `#bfdbfe` | Featured comparison-card border, dividers on brand-tinted panels |
| `brand-300` | `#93c5fd` | Eyebrow pill text on dark, hover border on light cards |
| `brand-400` | `#60a5fa` | Hover border on dark cards (`brand-400/50`) |
| `brand-500` | `#3b82f6` | Decorative blur orbs (`brand-500/10`), eyebrow pill bg on dark (`brand-500/15`) |
| `brand-600` | `#2563eb` | Primary blue. Solid icon-glass chips, primary headings highlights |
| `brand-700` | `#1d4ed8` | Eyebrow text (light), secondary CTA text, ghost button text |
| `brand-800` | `#1e40af` | Ghost button hover text |
| `brand-900` | `#1e3a8a` | Strong text in benefit-card outcome footers |

### 2.2 Accent colors (orange)

| Token | Hex | Use |
|-------|-----|-----|
| `accent-50` | `#fff7ed` | Featured tier price-block background |
| `accent-100` | `#ffedd5` | Featured tier price-block pill border, chip backgrounds |
| `accent-200` | `#fed7aa` | Featured tier price-block border |
| `accent-300` | `#fdba74` | Hero H1 accent highlight (`text-accent-300` not used; use `accent-400`) |
| `accent-400` | `#fb923c` | H1/H2 accent highlights on dark surfaces |
| `accent-500` | `#f97316` | **Primary CTA fill**, "Recomendado" badge, "Incluido en cada plan" floating badge, hero CTA |
| `accent-600` | `#ea580c` | CTA hover, featured tier price text, H2 accent on light |
| `accent-700` | `#c2410c` | Featured tier eyebrow text |

### 2.3 Slate (neutral)

| Token | Hex | Use |
|-------|-----|-----|
| `slate-50` | `#f8fafc` | Comparison-panel left (muted) card bg, tier-1/3 price-block bg, "Not sure?" CTA band bg |
| `slate-100` | `#f1f5f9` | Card-internal dividers, tier-3 chip backgrounds |
| `slate-200` | `#e2e8f0` | Card borders (light), muted X-mark chip backgrounds, divider lines |
| `slate-300` | `#cbd5e1` | Hover border on muted cards, accent-orange CTA hover ring |
| `slate-400` | `#94a3b8` | Trust-line muted text, very-muted body on dark cards |
| `slate-500` | `#64748b` | Muted body text on light (footnotes, captions) |
| `slate-600` | `#475569` | Subtitle/body text on light surfaces |
| `slate-700` | `#334155` | Body text on light surfaces (trust-strip labels, bullet text) |
| `slate-800` | `#1e293b` | Body strong text on light (rare) |
| `slate-900` | `#0f172a` | **Hero / dark sections background**, body strong text on light, tier-3 icon chip, tier-3 button |

### 2.4 Semantic colors (extremely sparing)

| Token | Hex | Use |
|-------|-----|-----|
| `green-400` | `#4ade80` | Hero trust-line check icon |
| `green-500` | `#22c55e` | "Included" check overlay on trust-strip chips |

### 2.5 Forbidden colors

Anything not listed above. Specifically:
- ❌ No `purple-*`, `pink-*`, `emerald-*`, `cyan-*`, `amber-*`, `red-*` on the franchise page. Those belong to the lesson clusters (`lessons_desing.md` §8) and would visually scramble the franchise palette.
- ❌ No `indigo-*` (reserved for the "Trabajo profesional" lesson track per `lessons_desing.md` §2).
- ❌ No inline `bg-[#...]` arbitrary hex values. If you need a new tone, add it here first.

---

## 3. The no-gradient rule (§32 from `design_rules.md`, made explicit)

**The franchise page does not use background gradients.**

- ❌ Forbidden: `bg-gradient-to-br from-... to-...` on any section, card, panel, button background, or eyebrow pill.
- ✅ Allowed exception #1: the **"Volver al inicio" back-nav pill** in the hero uses `bg-gradient-to-r from-accent-500 to-accent-600`. This is the single intentional gradient on the page and must not be replicated elsewhere.
- ✅ Allowed exception #2: **decorative blur orbs** on dark sections use solid color tokens with opacity (e.g. `bg-brand-500/10 blur-3xl`). These are ambient color, not gradients, and must always live inside a `<div aria-hidden="true">` wrapper.

Why: enterprise B2B buyers read gradients as "marketing template." Solid colors with disciplined accent shadows read as "engineered software." The rule was set in v3.55 and reinforced through v3.56 / v3.62 / v3.63 / v3.64.

---

## 4. Layout primitives

### 4.1 Section container

```html
<section class="bg-{white|slate-900} {text-white} py-{12|16} sm:py-20 lg:py-24 {relative overflow-hidden}">
    <!-- decorative orbs (dark sections only) -->
    <div class="max-w-{3xl|5xl|6xl} mx-auto px-4 sm:px-6 lg:px-8 {relative z-10}">
        ...
    </div>
</section>
```

Rules:
- **Container width:** `max-w-6xl` for full-width grids and 3-card layouts. `max-w-5xl` for the trust strip and the "Not sure?" CTA band. `max-w-3xl` for centered section headers and the final CTA band copy column.
- **Horizontal padding:** always `px-4 sm:px-6 lg:px-8`. Never less, never more.
- **Vertical padding:** `py-16 sm:py-20 lg:py-24` standard. `py-12 sm:py-20 lg:py-24` for sections where mobile density has been deliberately compacted (e.g. the dark "Qué te entregamos" §7). `py-14 sm:py-16` for the closing CTA band.
- **Dark sections** add `relative overflow-hidden` so the blur orbs don't bleed.
- **Dark sections** wrap content in `<div class="... relative z-10">` so it sits above the orbs.

### 4.2 Decorative blur orbs (dark sections only)

```html
<div aria-hidden="true" class="absolute top-0 left-0 w-full h-full pointer-events-none">
    <div class="absolute top-10 left-10 w-72 h-72 bg-brand-500/10 rounded-full blur-3xl"></div>
    <div class="absolute bottom-0 right-10 w-96 h-96 bg-accent-500/10 rounded-full blur-3xl"></div>
    <!-- optional third orb -->
    <div class="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[600px] bg-brand-600/5 rounded-full blur-3xl"></div>
</div>
```

Rules:
- Always 2 or 3 orbs. Two is the standard; three is reserved for the hero (which has more vertical space).
- Colors are always `brand-500/10` (cool side) and `accent-500/10` (warm side). The optional third is `brand-600/5`.
- Positions vary by section to avoid identical-looking dark backgrounds. Standard placements: top-left + bottom-right; or top-1/4 + bottom-1/4.
- **`aria-hidden="true"` on the wrapper is mandatory.** The orbs are decorative; screen readers must skip them.
- `pointer-events-none` on the wrapper so the orbs never block clicks.

### 4.3 Section header (centered)

```html
<div class="text-center max-w-3xl mx-auto mb-8 sm:mb-12 md:mb-14">
    <span class="inline-flex items-center gap-2 {eyebrow-pill-classes}">
        <svg class="w-4 h-4 flex-shrink-0" ...><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="..."/></svg>
        {Eyebrow Text}
    </span>
    <h2 class="text-3xl sm:text-4xl md:text-5xl font-bold text-{white|slate-900} leading-tight mb-3 sm:mb-4">
        {Main heading with} <span class="text-accent-{400|600}">{accent highlight}</span> {rest of heading}.
    </h2>
    <p class="text-{slate-300|slate-600} text-base sm:text-lg leading-relaxed">
        {One-paragraph positioning. Use <strong> for the load-bearing phrase.}
    </p>
</div>
```

Rules:
- Eyebrow → H2 → Subtitle, in that order. Always centered, `max-w-3xl mx-auto`.
- H2 scale is fixed: `text-3xl sm:text-4xl md:text-5xl`. Never larger, never smaller. The H1 hero heading is one tier up (`text-3xl sm:text-4xl md:text-5xl lg:text-6xl`).
- H2 always carries exactly **one** `<span class="text-accent-{400|600}">` highlight — never two. `accent-400` on dark surfaces, `accent-600` on light.
- Subtitle is `text-base sm:text-lg leading-relaxed`. Color is `slate-300` on dark, `slate-600` on light.
- Bottom margin: `mb-8 sm:mb-12 md:mb-14`. Compact (`mb-8`) on mobile because subsequent grids absorb the gap.

### 4.4 Eyebrow pill (variants)

**Light section variant:**
```html
<span class="inline-flex items-center gap-2 bg-brand-50 text-brand-700 text-base font-semibold px-4 py-1.5 rounded-full mb-4 sm:mb-5 border border-brand-100">
```

**Dark section variant:**
```html
<span class="inline-flex items-center gap-2 bg-brand-500/15 text-brand-300 text-base font-semibold px-4 py-1.5 rounded-full mb-4 sm:mb-5 border border-brand-500/30">
```

**Hero variant (accent-orange, "Para empresas y socios"):**
```html
<span class="inline-flex items-center gap-2 bg-accent-500/15 text-accent-300 text-base font-semibold px-4 py-1.5 rounded-full mb-6 border border-accent-500/30">
```

Rules:
- Always `inline-flex items-center gap-2` so the icon never separates from the label.
- Always `text-base font-semibold` (16 px). Never `text-sm` — the design system minimum is `text-base`.
- Always carries a leading `w-4 h-4` Heroicons v2 outline SVG with `stroke-width="1.5"` + `aria-hidden="true"`.
- Padding `px-4 py-1.5`. Radius `rounded-full`.

---

## 5. Cards

### 5.1 Light-surface card (default)

```html
<div class="feature-card group bg-white rounded-2xl p-6 md:p-7 border border-slate-200 hover:border-brand-300 hover:shadow-xl hover:-translate-y-1 transition-all relative overflow-hidden">
    {card body}
</div>
```

Rules:
- `feature-card` class is **mandatory** if the card contains an `icon-glass` chip (so the spring-hover delight defined in `base.html` §13.5 / §12.13 fires).
- `group` class is **mandatory** if any child element uses `group-hover:*` modifiers (e.g., outcome-footer hover color shift).
- Base: `bg-white rounded-2xl p-6 md:p-7 border border-slate-200`.
- Hover: `hover:border-brand-300 hover:shadow-xl hover:-translate-y-1 transition-all`.
- Add `relative overflow-hidden` if the card has a number watermark or any absolute-positioned decoration.

### 5.2 Dark-surface card (glass-morphism)

```html
<div class="feature-card group bg-white/5 backdrop-blur-sm rounded-xl sm:rounded-2xl p-4 sm:p-6 border border-white/10 hover:border-brand-400/50 hover:bg-white/10 hover:-translate-y-1 transition-all relative">
    {card body}
</div>
```

Rules:
- `bg-white/5 backdrop-blur-sm border border-white/10` — the canonical glass-morphism pattern from `design_rules.md` §13.
- Mobile radius `rounded-xl`, desktop `rounded-2xl`. Mobile padding `p-4`, desktop `p-6`.
- Hover lifts the border to `brand-400/50` and the bg to `white/10`.
- Never use `bg-slate-800` for dark cards — the glass pattern with backdrop-blur is the contract.

### 5.3 Featured card (the recommended pricing tier; the right-side comparison card)

```html
<div class="feature-card bg-white rounded-2xl p-6 md:p-7 border-2 border-{brand-200|accent-500} {shadow-treatment} {hover-lift} transition-all relative flex flex-col {md:scale-[1.02]}">
```

Rules:
- Border is **always 2 px** (`border-2`) to visually rank above standard cards.
- Border color:
  - `border-accent-500` for the "Recomendado" pricing tier (highest emphasis).
  - `border-brand-200` for the "Lanzar con YoCode" comparison card (informational emphasis).
- Shadow treatment is colored:
  - Accent: `shadow-xl shadow-accent-500/10 hover:shadow-2xl hover:-translate-y-2`
  - Brand: `shadow-xl shadow-brand-500/10 hover:shadow-2xl hover:-translate-y-1`
- The pricing-tier featured card adds `md:scale-[1.02]` so it sits visually proud-of-center on desktop. The comparison-panel featured card does **not** scale (the panel needs both cards at equal width).
- Featured cards may carry a floating "badge" pill (see §5.4).

### 5.4 Floating badges on featured cards

```html
<span class="absolute -top-3 left-1/2 -translate-x-1/2 inline-flex items-center gap-1.5 bg-accent-500 text-white text-base font-semibold px-4 py-1 rounded-full shadow-md shadow-accent-500/30 whitespace-nowrap">
    <svg class="w-3.5 h-3.5" fill="currentColor" viewBox="0 0 24 24" aria-hidden="true"><path d="..."/></svg>
    {Badge text}
</span>
```

Rules:
- Position: `absolute -top-3 left-{1/2|6} -translate-x-1/2` (centered) or just `-top-3 left-6` (left-aligned).
- Background is **always** `bg-accent-500 text-white` (orange-on-white). Brand-blue is reserved for icon-glass chips, not floating badges.
- Add `whitespace-nowrap` so the badge never wraps mid-phrase on narrow viewports.
- Leading icon is filled, not outlined (because it's a small badge ornament): `fill="currentColor"`.
- Approved badge phrases: `Recomendado` (pricing tier 2), `Atajo inteligente` (comparison panel right card), `Incluido en cada plan` (trust strip header).

---

## 6. Icon containers and the `icon-glass` rule (§13.5 made explicit)

### 6.1 Saturated icon containers — `icon-glass` mandatory

A "saturated" container is one with a solid brand/accent/slate-900 background. The `icon-glass` CSS class (defined in `base.html`) adds the canonical inset highlight that makes the chip read as a polished button rather than a flat square.

```html
<div class="icon-glass w-{10|11|12|14} h-{10|11|12|14} bg-{brand-600|accent-500|slate-900} rounded-{lg|xl} flex items-center justify-center shadow-{md|lg} shadow-{color}-{500|600}/{20|30} {mb-N}">
    <svg class="w-{5|6|7} h-{5|6|7} text-white" ...><path stroke-width="1.5" .../></svg>
</div>
```

Rules:
- **Always white SVG icon (`text-white`) on a saturated container.** Never `text-brand-600` on `bg-brand-600`.
- Stroke-width on the inner SVG is always `1.5` (per §29.2). Exceptions only for tiny chip checks (see §6.3).
- Shadow color **must match** the bg color and use `/20` or `/30` alpha (e.g., `shadow-brand-600/30`).
- Size + radius pairs:
  - `w-10 h-10 rounded-lg` — mobile dense grids
  - `w-11 h-11 rounded-xl` — pricing tier headers, comparison-panel headers
  - `w-12 h-12 rounded-xl` — trust strip, "Qué te entregamos" desktop cards
  - `w-14 h-14 rounded-xl` — benefit cards on light, "Why YoCode" 3-card grid

### 6.2 Muted icon containers — `icon-glass` forbidden

A "muted" container is one with a light-tinted bg (`bg-brand-100`, `bg-slate-200`, `bg-amber-100`, etc.). These **must not** carry `icon-glass` — the inset highlight at low contrast reads as noise.

```html
<div class="w-{10|11|12} h-{10|11|12} bg-{brand-100|slate-200} rounded-{lg|xl} flex items-center justify-center {mb-N}">
    <svg class="w-{5|6} h-{5|6} text-{brand-700|slate-500}" ...><path stroke-width="1.5" .../></svg>
</div>
```

Rules:
- Inner icon color is the **700** shade matching the bg (`text-brand-700` on `bg-brand-100`).
- Muted containers carry **no shadow** (or, at most, no colored shadow — `shadow-sm` plain is acceptable but rare).

### 6.3 Tiny chip checks (the `stroke-width` exception)

For sub-`w-5` icons (e.g., the green-overlay "included" check, the bullet-list chip checks), the §29.2 exception applies:

```html
<span class="w-5 h-5 bg-brand-100 rounded-md flex items-center justify-center flex-shrink-0 mt-0.5">
    <svg class="w-3.5 h-3.5 text-brand-700" ...><path stroke-width="3" d="M5 13l4 4L19 7"/></svg>
</span>
```

Rules:
- `w-3.5 h-3.5` icons → `stroke-width="3"` (acceptable, the tiny size needs the bolder stroke for legibility).
- `w-3 h-3` icons inside a `w-5 h-5` chip → `stroke-width="3"`.
- Eyebrow-pill leading icons (`w-4 h-4`) → `stroke-width="2.5"` is acceptable for checks only; everything else uses `1.5`.
- **Zero `stroke-width="2"` anywhere.** That was the v2.74–v2.81 site-wide cleanup; do not regress.

---

## 7. The eight named composite components

These are the franchise page's reusable building blocks. Use the exact markup; do not invent variants.

### 7.1 Hero trust-stats row

A four-cell grid below the hero CTA showing the key promise numbers.

```html
<div class="mt-12 grid grid-cols-2 sm:grid-cols-4 gap-4 max-w-3xl mx-auto">
    <div class="bg-white/5 border border-white/10 rounded-xl py-4 px-3 text-center">
        <span class="block text-3xl font-bold text-white leading-none">{Stat}</span>
        <span class="block text-slate-300 text-base mt-1">{Label}</span>
    </div>
    <!-- × 4 -->
</div>
```

Rules:
- Always 4 cells, always `grid-cols-2 sm:grid-cols-4` (2 cols on phone, 4 on tablet+).
- Stat is `text-3xl font-bold leading-none`. Label is `text-base` mt-1.

### 7.2 Audience-segment chips row

Pills listing who the franchise program is built for, below the trust-stats row.

```html
<p class="mt-12 text-slate-400 text-base uppercase tracking-wider font-semibold mb-4">Hecho a la medida de</p>
<div class="flex flex-wrap items-center justify-center gap-3">
    <span class="inline-flex items-center gap-2 bg-white/5 text-slate-100 text-base font-semibold px-4 py-2 rounded-full border border-white/10">
        <svg class="w-4 h-4 text-brand-300" ...><path stroke-width="1.5" .../></svg>
        {Audience name}
    </span>
    <!-- repeat 4–6 times -->
</div>
```

### 7.3 Comparison panel (2-column "before/after")

A side-by-side panel that dramatizes a "without us vs with us" contrast. See `franchise.html` "Why YoCode" section.

Rules:
- `grid grid-cols-1 md:grid-cols-2 gap-5 md:gap-6` — stacks on mobile, side-by-side on tablet+.
- **Left card (muted, "el camino lento"):** `bg-slate-50 border border-slate-200`, muted icon chip (`bg-slate-200` + `text-slate-500`), slate `X` icons on bullets.
- **Right card (featured, "el atajo probado"):** `bg-white border-2 border-brand-200 shadow-xl shadow-brand-500/10` + `feature-card` + floating accent-orange "Atajo inteligente" badge + brand `✓` icons on bullets.
- Each card has a 3-row header (chip + eyebrow + bold name) followed by a 4-bullet list.
- Bullet list uses the `w-5 h-5` chip pattern from §6.3.

### 7.4 Numbered benefit cards (3-card grid with outcome footer)

```html
<div class="feature-card group bg-white rounded-2xl border border-slate-200 hover:border-brand-300 hover:shadow-xl hover:-translate-y-1 transition-all relative overflow-hidden flex flex-col">
    <span aria-hidden="true" class="absolute top-4 right-5 text-7xl font-extrabold text-brand-50 leading-none select-none pointer-events-none">{NN}</span>
    <div class="p-7 pb-6 flex-1 relative">
        <div class="icon-glass w-14 h-14 bg-brand-600 rounded-xl flex items-center justify-center shadow-md shadow-brand-600/20 mb-5">
            <svg class="w-7 h-7 text-white" ...></svg>
        </div>
        <h3 class="font-bold text-slate-900 text-lg md:text-xl mb-2">{Card title}</h3>
        <p class="text-slate-600 text-base leading-relaxed">{Card body with one <strong>}</p>
    </div>
    <div class="px-7 py-4 bg-brand-50 border-t border-brand-100 flex items-center gap-3 group-hover:bg-brand-100/70 transition-colors relative">
        <span class="icon-glass w-10 h-10 bg-brand-600 rounded-lg flex items-center justify-center shadow-md shadow-brand-600/30 flex-shrink-0">
            <svg class="w-5 h-5 text-white" ...></svg>
        </span>
        <div class="leading-tight">
            <p class="text-xs font-semibold text-brand-700 uppercase tracking-wider">{Eyebrow}</p>
            <p class="text-base text-brand-900 font-bold">{Outcome message}</p>
        </div>
    </div>
</div>
```

Rules:
- Always exactly 3 cards (`grid-cols-1 md:grid-cols-3 gap-6`).
- The `text-7xl text-brand-50` number watermark is decorative — `aria-hidden`, `select-none`, `pointer-events-none`.
- Footer band has its own full-width `bg-brand-50 border-t border-brand-100` panel that sits flush with the card edges (the parent card has no padding, only the inner two children do).
- Footer eyebrow + outcome use a 2-line layout: small uppercase eyebrow + bold brand-900 message.
- Hover shifts the footer to `bg-brand-100/70` — the card lift and the footer color shift must read as one motion.

### 7.5 Dark feature grid (the "Qué te entregamos" 8-card pattern)

```html
<div class="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-5 md:gap-6">
    <div class="feature-card group bg-white/5 backdrop-blur-sm rounded-xl sm:rounded-2xl p-4 sm:p-6 border border-white/10 hover:border-brand-400/50 hover:bg-white/10 hover:-translate-y-1 transition-all relative">
        <div class="icon-glass w-10 h-10 sm:w-12 sm:h-12 bg-brand-600 rounded-lg sm:rounded-xl flex items-center justify-center shadow-md sm:shadow-lg shadow-brand-600/30 mb-3 sm:mb-5">
            <svg class="w-5 h-5 sm:w-6 sm:h-6 text-white" ...></svg>
        </div>
        <p class="hidden sm:block text-xs font-semibold text-brand-300 uppercase tracking-wider mb-1">{Category}</p>
        <p class="font-bold text-white text-base md:text-lg leading-tight sm:leading-snug sm:mb-1.5">{Feature title}</p>
        <p class="hidden sm:block text-base text-slate-400 leading-snug">{Feature description}</p>
    </div>
    <!-- × 8 -->
</div>
```

Rules:
- **Mobile is `grid-cols-2` (2 columns), not `grid-cols-1`.** This is the v3.64 compaction contract.
- **Eyebrow + description are both `hidden sm:block`** — mobile shows only icon + title.
- Card padding doubles at sm: `p-4 sm:p-6`. Icon container doubles at sm: `w-10 h-10 sm:w-12 sm:h-12`.
- The 8 features (in display order) are: Marca, Inteligencia, Cobros, Métricas, Dispositivos, Comunicación, Privacidad, Contenido. Each maps to a Heroicons v2 outline path.

### 7.6 Trust strip ("Incluido en cada plan")

A bordered panel with a floating accent-orange header badge and 4 icon-chip + label pairs, each with a green-500 "included" check overlay.

```html
<div class="max-w-5xl mx-auto mb-10 md:mb-14 relative pt-3">
    <span class="absolute -top-0.5 left-1/2 -translate-x-1/2 inline-flex items-center gap-2 bg-accent-500 text-white text-xs sm:text-sm font-bold uppercase tracking-wider px-4 py-1.5 rounded-full shadow-lg shadow-accent-500/30 whitespace-nowrap z-10">
        <svg class="w-4 h-4 flex-shrink-0" ...><path stroke-width="2.5" d="M5 13l4 4L19 7"/></svg>
        Incluido en cada plan
    </span>
    <div class="bg-brand-50 border-2 border-brand-100 rounded-2xl p-5 sm:p-6 md:p-7 pt-7 sm:pt-8 md:pt-9 shadow-md shadow-brand-500/5">
        <div class="grid grid-cols-2 md:grid-cols-4 gap-4 md:gap-2 md:divide-x md:divide-brand-100">
            <div class="flex items-center gap-3 md:px-4 md:first:pl-0 md:last:pr-0">
                <div class="relative flex-shrink-0">
                    <span class="icon-glass w-12 h-12 bg-brand-600 rounded-xl flex items-center justify-center shadow-md shadow-brand-600/30">
                        <svg class="w-6 h-6 text-white" ...></svg>
                    </span>
                    <span aria-hidden="true" class="absolute -bottom-1 -right-1 w-5 h-5 bg-green-500 rounded-full border-2 border-brand-50 flex items-center justify-center shadow-sm">
                        <svg class="w-3 h-3 text-white" ...><path stroke-width="3" d="M5 13l4 4L19 7"/></svg>
                    </span>
                </div>
                <span class="text-base font-bold text-slate-900 leading-tight">{Item label}</span>
            </div>
            <!-- × 4 -->
        </div>
    </div>
</div>
```

Rules:
- Exactly **4 items**, no more no less. More dilutes the "shared floor" promise.
- The `green-500` overlay is `aria-hidden` since the header badge already communicates "included."
- Desktop adds vertical dividers between chips (`md:divide-x md:divide-brand-100`); mobile does not.
- Panel background is brand-50 (cool inset over the white pricing section), border is `border-2 border-brand-100` (double-strength).

### 7.7 Pricing tier card

```html
<div class="{bg-white|bg-white-with-featured-treatment} rounded-2xl p-7 border{|-2} border-{slate-200|accent-500|...} {shadow-treatment} hover:... transition-all flex flex-col">
    <!-- Floating badge (tier 2 only) -->
    <div class="flex items-center gap-3 mb-4 {mt-2 if floating badge}">
        <div class="icon-glass w-11 h-11 bg-{brand-600|accent-500|slate-900} rounded-xl flex items-center justify-center shadow-md shadow-{color}/30 flex-shrink-0">
            <svg class="w-5 h-5 text-white" ...></svg>
        </div>
        <div class="leading-tight">
            <p class="text-xs font-semibold text-{tier-color}-700 uppercase tracking-wider mb-0.5">Plan</p>
            <p class="text-lg font-bold text-slate-900">{Tier name}</p>
        </div>
    </div>
    <p class="text-slate-600 text-base mb-5 leading-relaxed">Ideal para {audience}.</p>
    <div class="bg-{slate-50|accent-50} border border-{slate-200|accent-200} rounded-xl p-4 mb-6">
        <p class="text-xs font-semibold text-{tier-color}-{500|700} uppercase tracking-wider mb-1">{Inversión|Inversión inicial}</p>
        <p class="text-{2xl-or-4xl} font-bold text-{slate-900|accent-600} leading-{tight|none} mb-3">{Price}</p>
        <div class="flex flex-wrap items-center gap-2">
            <span class="...pill 1...">Setup completo</span>
            <span class="...pill 2...">+ $X USD/mes</span>
        </div>
    </div>
    <ul class="space-y-3 text-base text-slate-700 mb-6 flex-1">{6 bullets}</ul>
    <a href="..." class="block w-full text-center {tier-specific button} font-semibold text-base px-6 py-3 rounded-xl transition-all">Agendar reunión</a>
</div>
```

Rules:
- Three tiers, in this order: **Lanzamiento → Crecimiento (featured) → A la Medida**.
- Tier-color tokens:
  - Tier 1 (Lanzamiento): brand-blue. Icon `bg-brand-600 icon-glass`. Price block `bg-slate-50 border-slate-200`. Button: ghost (`bg-white border-2 border-brand-600 text-brand-700`).
  - Tier 2 (Crecimiento, featured): accent-orange. Icon `bg-accent-500 icon-glass`. Price block `bg-accent-50 border-accent-200`. Button: solid accent-orange. Card has `border-2 border-accent-500`, `shadow-xl shadow-accent-500/10`, `md:scale-[1.02]`, and the "Recomendado" floating badge.
  - Tier 3 (A la Medida): slate-900. Icon `bg-slate-900 icon-glass`. Price block `bg-slate-50 border-slate-200`. Button: solid slate-900. Hover border `slate-400` instead of `brand-300`.
- Price block has **two pills** in a flex-wrap row: "Setup completo" + "+ $X USD/mes" (tier 1–2) or "Por alcance" + "SLA dedicado" (tier 3).
- Bullet list uses `w-5 h-5` chip checks with tier-colored backgrounds (brand-100 / accent-100 / slate-100).
- Always exactly 6 bullets per tier.
- Card is `flex flex-col` so the CTA pins to the bottom regardless of bullet count.

### 7.8 "Not sure?" CTA capture band

A horizontal capture band that catches undecided prospects with a 30-min meeting offer. Sits below the pricing grid.

```html
<div class="mt-12 max-w-4xl mx-auto bg-slate-50 border border-slate-200 rounded-2xl p-6 sm:p-7 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
    <div class="flex items-start sm:items-center gap-4">
        <div class="w-12 h-12 bg-brand-100 rounded-xl flex items-center justify-center flex-shrink-0">
            <svg class="w-6 h-6 text-brand-700" ...></svg>
        </div>
        <div>
            <p class="text-lg font-bold text-slate-900 leading-snug">¿No estás seguro qué plan te conviene?</p>
            <p class="text-base text-slate-600 leading-snug mt-1">Cuéntanos en una llamada de <strong class="text-slate-900">30 minutos</strong> y te recomendamos el correcto. Sin compromiso.</p>
        </div>
    </div>
    <a href="..." class="inline-flex items-center justify-center gap-2 bg-accent-500 hover:bg-accent-600 text-white font-semibold text-base px-6 py-3 rounded-xl shadow-md shadow-accent-500/30 hover:shadow-lg hover:shadow-accent-500/40 transition-all w-full sm:w-auto flex-shrink-0">Agendar reunión</a>
</div>
```

Rules:
- `flex-col sm:flex-row` so it stacks on mobile and lays out horizontally on tablet+.
- CTA button is `w-full sm:w-auto` so it spans the full width on mobile but hugs its label on desktop.
- Icon chip is **muted** (`bg-brand-100`, no `icon-glass`) per §6.2.
- Text contract: "30 minutos" + "Sin compromiso" must both appear (the test `test_franchise_page_discloses_hosting_and_drives_meeting` checks "30 minutos").

---

## 8. Buttons

The franchise page uses exactly four button styles. Inventing a fifth is a violation.

### 8.1 Primary CTA (accent-orange solid)

```html
<a class="inline-flex items-center justify-center gap-2 bg-accent-500 hover:bg-accent-600 text-white font-semibold text-base px-6 py-3 rounded-xl shadow-md shadow-accent-500/30 hover:shadow-lg hover:shadow-accent-500/40 transition-all">
    <svg class="w-5 h-5 flex-shrink-0" ...></svg>
    {Label}
</a>
```

Used everywhere: hero CTA, tier-2 button, "Not sure?" CTA, final CTA band, "Solicitar propuesta" links.

### 8.2 Ghost CTA (brand-blue outlined)

```html
<a class="block w-full text-center bg-white hover:bg-slate-50 text-brand-700 hover:text-brand-800 border-2 border-brand-600 hover:border-brand-700 font-semibold text-base px-6 py-3 rounded-xl transition-all">
    {Label}
</a>
```

Used: tier-1 ("Lanzamiento") "Agendar reunión" button.

### 8.3 Slate-dark CTA (tier-3, contract-grade)

```html
<a class="block w-full text-center bg-slate-900 hover:bg-slate-800 text-white font-semibold text-base px-6 py-3 rounded-xl shadow-md transition-all">
    {Label}
</a>
```

Used: tier-3 ("A la Medida") "Agendar reunión" button.

### 8.4 Back-nav pill (the one allowed gradient)

```html
<a class="group inline-flex items-center gap-2 bg-gradient-to-r from-accent-500 to-accent-600 hover:from-accent-600 hover:to-accent-700 text-white px-5 py-2.5 rounded-full font-semibold text-base md:text-lg mb-8 transition-all shadow-lg shadow-accent-500/30 hover:shadow-accent-500/40 hover:scale-105">
    <svg class="w-5 h-5 group-hover:-translate-x-1 transition-transform" ...><path d="M15 19l-7-7 7-7"/></svg>
    Volver al inicio
</a>
```

Used: top-left of the hero only. Per §31.1 of `design_rules.md`.

### 8.5 Size and shape contract

- All CTAs use `font-semibold text-base` (or `text-lg` for the largest hero CTA).
- All CTAs use `rounded-xl` (square buttons) or `rounded-full` (pill buttons — only for the back-nav and floating badges).
- All CTAs have `transition-all`.
- All CTAs with `shadow-*` use a colored shadow that matches the button bg (`shadow-accent-500/30` on accent buttons).

---

## 9. Typography

| Element | Mobile classes | Desktop classes | Color |
|---------|----------------|-----------------|-------|
| Hero H1 | `text-3xl sm:text-4xl md:text-5xl lg:text-6xl font-bold leading-tight` | (already covers all breakpoints) | `text-white` |
| Section H2 | `text-3xl sm:text-4xl md:text-5xl font-bold leading-tight` | (same) | `text-white` on dark, `text-slate-900` on light |
| Card H3 | `font-bold text-lg md:text-xl` or `text-base md:text-lg` | (same) | `text-white` on dark, `text-slate-900` on light |
| Subtitle / body lg | `text-base sm:text-lg leading-relaxed` | (same) | `text-slate-300` on dark, `text-slate-600` on light |
| Body | `text-base leading-relaxed` | (same) | `text-slate-400` on dark, `text-slate-600` on light |
| Bullet text | `text-base leading-relaxed` | (same) | `text-slate-700` |
| Eyebrow / category label | `text-xs font-semibold uppercase tracking-wider` | (same) | `text-brand-300` on dark, `text-brand-700` on light, `text-accent-700` for featured tier |
| Pill / chip text | `text-base font-semibold` | (same) | various |
| Footnote | `text-base` | (same) | `text-slate-500` |

**Minimum body text size is `text-base` (16 px) — never smaller.** Exceptions are documented per use:
- Eyebrow / category labels may use `text-xs` (12 px) because they're all-caps tracking-wider — readability is preserved.
- Pricing-tier price-block pills may use `text-xs` (12 px) — they're compact ornamentation, not body text.
- Trust-strip floating badge may use `text-xs sm:text-sm` — same reason.

**Forbidden:**
- ❌ `text-sm` (14 px) for any body text. Use `text-base` mobile + responsive scale.
- ❌ Hardcoded `text-[Xpx]` values.
- ❌ Em dashes (`—`, U+2014) anywhere — enforced by `apps/landing/tests.py::test_franchise_page_has_no_em_dashes`. Use `:`, `,`, `·` (middle dot), `.` plus capital letter, or `/` instead.

---

## 10. Mobile responsiveness contract

### 10.1 Breakpoint vocabulary

| Breakpoint | Min width | Used for |
|------------|-----------|----------|
| (default / mobile) | 0 px | 1- or 2-column grids, smaller padding, simpler card content |
| `sm:` | 640 px | 2-column grids, full padding, eyebrow + description revealed |
| `md:` | 768 px | 3-column grids, side-by-side comparison panels, "Recomendado" badge in full bloom |
| `lg:` | 1024 px | 4-column grids, larger horizontal padding, max-w containers fully expressed |

### 10.2 Mobile-first rules

- **Every grid declaration must start with a mobile-friendly column count.** `grid-cols-1` or `grid-cols-2` first; then `sm:`/`md:`/`lg:` to expand.
- **Every padding pair uses a `sm:` or `md:` step-up.** Examples: `p-4 sm:p-6 md:p-7`, `py-12 sm:py-20 lg:py-24`, `gap-3 sm:gap-5 md:gap-6`.
- **Every fixed dimension that affects layout uses responsive scaling.** Icon containers: `w-10 h-10 sm:w-12 sm:h-12`. Text scales: `text-3xl sm:text-4xl md:text-5xl`.
- **`hidden sm:block` and `hidden md:block` are first-class compaction tools.** When a section is dense on mobile, hiding the eyebrow + description is preferred over reducing text size below `text-base`.
- **Test at 375 px before declaring a section done.** The hero must not horizontally overflow; the comparison panel must stack vertically; the pricing tiers must stack vertically; the 8-card "Qué te entregamos" grid must be 2 columns; every CTA must be full-width or visibly tappable.

### 10.3 Approved compaction patterns

When mobile scroll becomes a problem (8+ cards in a stacked column, dense pricing comparison, etc.), apply these in order:

1. **Switch the grid from 1-col to 2-col on mobile.** Single biggest impact.
2. **Reduce padding by one step** (`p-6` → `p-4 sm:p-6`).
3. **Reduce icon container size by one step** (`w-12` → `w-10 sm:w-12`).
4. **Hide the category eyebrow on mobile** (`hidden sm:block`).
5. **Hide the description on mobile** (`hidden sm:block`) — but only if the title alone is self-explanatory.
6. **Tighten the section vertical padding** (`py-16` → `py-12 sm:py-20`).
7. **Tighten the section header bottom margin** (`mb-12` → `mb-8 sm:mb-12`).

Never use `text-sm` (14 px) as a compaction tool — see §9.

---

## 11. Audit checklist (single source of truth)

Run this list when reviewing the franchise page (or its `/mvp/` mirror). Every item is a **violation** if it fails.

### 11.1 Anatomy (§1)
- [ ] Page has exactly 5 sections in order: Hero → Why YoCode → Qué te entregamos → Plan de inversión → CTA band.
- [ ] Light/dark alternation: dark → light → dark → light → dark.
- [ ] Plan de inversión section has `id="planes"` so external links can deep-anchor.

### 11.2 Palette discipline (§2 + §3)
- [ ] Every color used appears in the §2 table. No `purple-*`, `pink-*`, `emerald-*`, `cyan-*`, `amber-*`, `red-*`, or `indigo-*`.
- [ ] No `bg-gradient-to-*` anywhere except the back-nav pill in the hero (§3 exception #1).
- [ ] All decorative blur orbs are inside `<div aria-hidden="true">` wrappers (§4.2).
- [ ] No inline `bg-[#hex]` arbitrary hex values.

### 11.3 Section structure (§4)
- [ ] Every section uses `max-w-{3xl|5xl|6xl} mx-auto px-4 sm:px-6 lg:px-8`.
- [ ] Every section uses an approved vertical-padding pair from §4.1.
- [ ] Every dark section uses `relative overflow-hidden` and wraps content in `relative z-10`.
- [ ] Every section header has the eyebrow → H2 → subtitle order, centered, `max-w-3xl mx-auto`.
- [ ] Every H2 has exactly one accent-color span highlight.

### 11.4 Cards (§5)
- [ ] Every card with an `icon-glass` chip carries the `feature-card` class.
- [ ] Every card with `group-hover:*` children carries the `group` class.
- [ ] Light cards use `bg-white rounded-2xl p-6 md:p-7 border border-slate-200 hover:border-brand-300 hover:shadow-xl hover:-translate-y-1 transition-all`.
- [ ] Dark cards use the glass-morphism pattern (`bg-white/5 backdrop-blur-sm border border-white/10`).
- [ ] Featured cards use `border-2` and a colored shadow.

### 11.5 Icons (§6 + lessons_desing.md §7.1)
- [ ] All outline icons use `stroke-width="1.5"` for sizes ≥ 16 px.
- [ ] `w-3.5` chip checks may use `stroke-width="2.5"` or `"3"`. `w-3` checks use `stroke-width="3"`. `w-4` eyebrow-pill checks may use `stroke-width="2.5"`.
- [ ] **Zero `stroke-width="2"` anywhere.**
- [ ] Every outline icon path comes from Heroicons v2 (no Lucide, no Feather).
- [ ] Every saturated icon container (`bg-brand-600`, `bg-accent-500`, `bg-slate-900`) carries `icon-glass`.
- [ ] Every muted icon container (`bg-brand-100`, `bg-slate-200`) does **not** carry `icon-glass`.
- [ ] Inner icon on saturated containers is `text-white`; on muted containers it's the `-700` shade matching the bg.
- [ ] Every `<svg>` whose meaning is conveyed by adjacent text has `aria-hidden="true"`.

### 11.6 Components (§7)
- [ ] Hero trust-stats row is 4 cells, `grid-cols-2 sm:grid-cols-4`.
- [ ] Comparison panel is 1-col mobile, 2-col `md:`; left muted, right featured with floating "Atajo inteligente" badge.
- [ ] Numbered benefit cards: exactly 3, with `text-7xl text-brand-50` number watermark and `bg-brand-50 border-t border-brand-100` outcome footer band.
- [ ] Dark feature grid: 8 cards, `grid-cols-2 lg:grid-cols-4`, eyebrow + description `hidden sm:block`.
- [ ] Trust strip ("Incluido en cada plan"): exactly 4 items, floating accent-orange badge, green-500 check overlays, `md:divide-x md:divide-brand-100`.
- [ ] Pricing tiers: exactly 3, in order Lanzamiento → Crecimiento (featured) → A la Medida. Tier 2 has `md:scale-[1.02]` and "Recomendado" badge.
- [ ] "Not sure?" CTA capture band sits below the pricing grid with `flex-col sm:flex-row` layout and `w-full sm:w-auto` CTA.

### 11.7 Buttons (§8)
- [ ] Exactly four button styles used: primary accent CTA, ghost brand CTA, slate-dark CTA, back-nav gradient pill.
- [ ] Every CTA has `transition-all` and a colored shadow that matches its background.
- [ ] No `text-sm` CTAs. All CTAs are `text-base` or `text-lg`.

### 11.8 Typography (§9)
- [ ] All body text is `text-base` minimum on mobile.
- [ ] Eyebrows / categories use `text-xs font-semibold uppercase tracking-wider` (exception per §9).
- [ ] No em-dashes (U+2014) anywhere. Use `:`, `,`, `·`, `.`, or `/`.

### 11.9 Mobile responsiveness (§10)
- [ ] Every grid declaration starts with a mobile-friendly column count.
- [ ] Every padding pair has a `sm:` or `md:` step-up.
- [ ] At 375 px, no horizontal overflow, every CTA tappable, every section readable without zoom.
- [ ] Compaction follows the §10.3 ordered playbook; `text-sm` is never used as a compaction tool.

### 11.10 Copy / vocabulary
- [ ] Uses `tú`, never `usted`.
- [ ] Forbidden vocabulary unless explicitly defined inline: `cohorte` / `cohortes`, `embebido`, `LMS con dashboard`, `dueñas` (as a verb). Enforced by `apps/landing/tests.py::test_franchise_page_avoids_banned_words`.
- [ ] Hosting/domain disclaimer is present: "Hosting y dominio los contratas tú directamente" (or equivalent containing both "Hosting y dominio" and "los contratas tú"). Enforced by `apps/landing/tests.py::test_franchise_page_discloses_hosting_and_drives_meeting`.
- [ ] "30 minutos" meeting offer is mentioned. Enforced by the same test.
- [ ] No claim that YoCode covers hosting cost (the v3.63 contradiction caught in `bugs.md`). The platform-wide policy is that hosting is the client's responsibility.

### 11.11 Tests (the regression guard)
- [ ] `apps/landing/tests.py::test_franchise_page_loads` returns 200 + uses the right template + contains "Para empresas y socios".
- [ ] `apps/landing/tests.py::test_franchise_page_has_no_em_dashes` passes (no U+2014).
- [ ] `apps/landing/tests.py::test_franchise_page_avoids_banned_words` passes.
- [ ] `apps/landing/tests.py::test_franchise_page_discloses_hosting_and_drives_meeting` passes.
- [ ] `apps/landing/tests.py::test_no_unrendered_template_syntax_leaks` passes — no leaked `{% %}` or `{{ }}` on the page.

---

## 12. The `/mvp/` mirror page

Per the v3.56 contract, `apps/landing/templates/landing/mvp.html` mirrors the same skeleton as `franchise.html`:

- Same 5-section anatomy (Hero → "Why YoCode" → "Qué te entregamos" → Pricing → CTA).
- Same palette (no purple, no pink, no gradients on backgrounds).
- Same components (comparison panel, benefit cards, pricing tiers).
- Same button library (primary accent CTA + ghost brand CTA + slate-dark CTA + back-nav pill).

**Differences allowed (by design):**
- Different copy. The page sells a one-shot "build your prototype" service, not a recurring academy. Headings, audience chips, bullet lists, and trust messages reflect that.
- Different tier names and prices (per the MVP product, defined in v3.53 / v3.57).
- Different audience-segment chips (founders, startups, internal teams — not universities, NGOs, professional associations).
- No "Plan de inversión / Incluido en cada plan" trust strip (the mvp product has a different pricing structure).

**Strict rules for the mirror (no exceptions):**
- The mvp page **must** follow §2 (palette), §3 (no gradients), §6 (icon discipline), §8 (button library), §9 (typography), §10 (mobile-first), §11 (audit checklist).
- The mvp page **must** match the franchise page's visual rhythm: same eyebrow pill markup, same H2 scaling, same card patterns, same back-nav pill.
- The mvp page **must** keep the dark/light alternation pattern even if its section count differs.

**Tests that apply to both pages:**
- `apps/landing/tests.py` covers both via parametrized URL names. When this document changes, audit both pages against §11 in the same release.

---

## 13. Audit workflow

When reviewing a section (yours or someone else's), the order is:

1. **Open the page in the browser** at `http://127.0.0.1:8000/franquicia/` (or `/mvp/`).
2. **Open `apps/landing/templates/landing/franchise.html`** at the section's HTML block.
3. **Run through §11's audit checklist top to bottom.** Note every violation.
4. **Mobile check:** open DevTools, toggle responsive mode, set width to 375 px. Re-run §11.9.
5. **Run the test suite:** `python manage.py test apps.landing` — every test must pass.
6. **Search for em-dashes:** `curl -s http://127.0.0.1:8000/franquicia/ | grep -c "—"` must return `0`.
7. **Search for forbidden colors:** if you've added a new component, grep the section for `purple-`, `pink-`, `emerald-`, `cyan-`, `amber-`, `red-`, `indigo-`. Any hit is a violation.
8. **Search for stroke-width=2:** `grep 'stroke-width="2"' apps/landing/templates/landing/franchise.html` must return nothing. If it does, see §11.5.
9. **Record findings** in a follow-up commit with a `PRD_YoCode.md` version bump and a clear changelog entry citing this document's rule numbers.

---

## 14. Adding a new component (workflow)

1. Decide which **§7 named component** the new piece is a variant of. If it's truly new (no existing analog), pause and discuss before adding — the franchise page's discipline depends on a small vocabulary.
2. Copy the closest existing component's markup as a starting point.
3. Adjust copy and the icon SVG path only — do not invent new color / shadow / border combinations.
4. Run through §11 line by line.
5. Add or update the **changelog entry** in `PRD_YoCode.md` with rule references (e.g., "added per §7.X").
6. If the new component introduces a recurring pattern that other components should use, **add it to §7 here first**, then ship the implementation.

---

## 15. Known good references

When in doubt, copy the markup from these living examples. They are the canonical implementations as of v3.65:

- **Hero:** [apps/landing/templates/landing/franchise.html](apps/landing/templates/landing/franchise.html#L16-L114)
- **Comparison panel:** [apps/landing/templates/landing/franchise.html](apps/landing/templates/landing/franchise.html) — search for `"Construirlo tú mismo"`.
- **Numbered benefit cards with outcome footer:** search for `"Tu contenido, sin construir nada"`.
- **Dark feature grid (compact mobile):** search for `"Qué te entregamos"`.
- **Trust strip ("Incluido en cada plan"):** search for `"Incluido en cada plan"`.
- **Pricing tier (featured):** search for `"Recomendado"`.
- **"Not sure?" CTA capture band:** search for `"¿No estás seguro qué plan te conviene?"`.
- **Final CTA band:** search for `"¿Listo para lanzar"`.

If any of those references no longer match this document, treat it as a regression and refresh either the page or this document in the same commit.

---

## 16. Contact-page conventions (`/franquicia/contacto/` and `/mvp/contacto/`)

The two contact pages are the **conversion surfaces** of the B2B funnel. Every visitor here has already decided to talk to the team; the page's only job is to capture a clean lead without losing them. They use a stricter layout than the landing pages because **form completion rate is the metric that matters**.

### 16.1 Page anatomy (mandatory)

```
1. HERO                     — slate-900 dark, back-nav pill ("Volver a planes"),
                              eyebrow + green "Respondemos hoy mismo" badge,
                              H1 + subtitle, 3-cell expectation strip (2min /
                              48h / 30min).
2. FORM + TRUST COLUMN      — slate-50 page background, white form card on
                              the left (3/5 on lg+), trust column on the
                              right (2/5 on lg+). Mobile stacks vertically
                              with the form first.
```

There is **no** light/dark alternation contract here — the contact page is a single hero + a single form-section, much shorter than the landing pages. The contact pages do not have a CTA band; the form itself is the CTA.

### 16.2 Hero (top section)

- `bg-slate-900 text-white relative overflow-hidden`, no gradient.
- Two decorative blur orbs in `aria-hidden` wrapper (one brand-500/15 top-right, one accent-500/15 bottom-left). The orbs use `/15` opacity (slightly stronger than the landing page's `/10`) because the contact-page hero is shorter and benefits from more visual interest.
- Back-nav pill ("Volver a planes" on franchise, "Volver" on mvp) uses the canonical accent-orange gradient pill (§8.4).
- Two badges side-by-side above the H1:
  - **Primary (accent):** `bg-accent-500/20 text-accent-300 border-accent-500/40` with an envelope icon + label (e.g. "Agendar reunión" or "Cuéntanos tu Prototipo").
  - **Secondary (green pulse):** `bg-green-500/15 text-green-300 border-green-500/30` with a pulsing dot + "Respondemos hoy mismo" or similar real-time signal.
- H1: `text-3xl sm:text-4xl md:text-5xl font-bold text-white leading-tight mb-4`. One sentence, lead-with-the-action.
- Subtitle paragraph: `text-base md:text-lg text-slate-300 leading-relaxed max-w-2xl`. Sets the expectation: who can use the form, how long it takes, what the response time is.
- **3-cell expectation strip:** `grid grid-cols-3 gap-3 sm:gap-4 mt-8 max-w-xl`. Each cell is `bg-white/5 border border-white/10 rounded-md px-3 py-2.5 sm:px-4 sm:py-3`. Inside: a bold `text-xl sm:text-2xl text-white` value + a `text-base text-slate-400` label. Three values pinned in this order: **time to fill (2 min) · response time (48 hrs) · meeting length (30 min)**. This is the funnel's load-bearing reassurance and must not be reordered or extended.

### 16.3 Form section: two-column layout (form + trust column)

```html
<div class="grid lg:grid-cols-5 gap-6 lg:gap-10">
    <form method="post" class="lg:col-span-3 bg-white rounded-2xl border border-slate-200 shadow-xl shadow-slate-300/30 overflow-hidden">
        {% csrf_token %}
        {{ form_section_01 }}
        {{ form_section_02 }}
        {{ form_section_03 }}
    </form>
    <div class="lg:col-span-2 space-y-5">
        {{ what_happens_next_card }}
        {{ sin_compromiso_card }}
        {{ pre_meeting_faq_card }}
        {{ direct_email_fallback_card }}
    </div>
</div>
```

Rules:
- Container is `max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12 md:py-16`. This is the **only** place on the franchise surfaces where `max-w-7xl` is used (the landing pages cap at `max-w-6xl`). The form needs more horizontal room because it's a single, dense surface.
- Grid is `grid lg:grid-cols-5 gap-6 lg:gap-10`. Stacks below `lg:`. Form takes 3 cols on `lg:`, trust column takes 2 cols. Never reverse the column order — the form is the primary action.
- Form card: `bg-white rounded-2xl border border-slate-200 shadow-xl shadow-slate-300/30 overflow-hidden`. The `overflow-hidden` is required because the inner sections use a subtle `bg-slate-50/50` tint (see §16.4) and need the rounded corners to clip cleanly.
- Trust column children stack with `space-y-5`. Order is fixed: timeline → trust card → pre-meeting FAQ → direct email fallback.

### 16.4 Form anatomy (3 numbered sections inside one form card)

The form is **always** broken into three visible sections. Each section has a numbered badge + eyebrow + helper sentence + the fields. The middle section uses a subtle `bg-slate-50/50` tint to give the eye a rhythm between blocks.

```html
<!-- Section 01 -->
<div class="p-6 md:p-8 border-b border-slate-100">
    <div class="flex items-start gap-3 mb-5">
        <span class="inline-flex items-center justify-center w-9 h-9 rounded-full bg-brand-100 text-brand-700 text-base font-bold flex-shrink-0">01</span>
        <div>
            <p class="text-base font-bold uppercase tracking-wider text-brand-700">{Section title}</p>
            <p class="text-base text-slate-500 mt-0.5">{Section helper sentence}</p>
        </div>
    </div>
    {{ field grid }}
</div>

<!-- Section 02 (tinted) -->
<div class="p-6 md:p-8 border-b border-slate-100 bg-slate-50/50">
    ...
</div>

<!-- Section 03 (contains the submit button) -->
<div class="p-6 md:p-8">
    ...
    <button type="submit" class="...primary CTA...">
    <p class="...privacy hint with green check...">
</div>
```

Section naming contract (franchise + mvp):
- **01 · Tu información** — full_name + email side-by-side.
- **02 · Tu organización** (franchise) / **02 · Tu proyecto** (mvp) — optional context fields: company, phone, stage/timeline/budget selects.
- **03 · Tu proyecto** (franchise) / **03 · Cuéntanos tu idea** (mvp) — the free-text "tell us about it" field + privacy notice + submit button.

Per-field rules:
- Field labels are `block text-base font-semibold text-slate-900 mb-1.5`. Required-field marker is `<span class="text-red-500" aria-label="obligatorio">*</span>`.
- Field input styling is controlled by the Django form (Tailwind classes injected via `apps/landing/forms.py`); do **not** add inline styling that conflicts with the form widget classes.
- Field rows use `grid grid-cols-1 sm:grid-cols-2 gap-4` for 2-up and `grid grid-cols-1 sm:grid-cols-3 gap-4` for 3-up. Mobile always stacks.

### 16.5 Submit button (primary CTA inside form)

Same shape as the landing-page primary CTA (§8.1) but **always solid `bg-accent-500`, never gradient**. Width is `w-full`. Size is one tier up from the landing page CTAs because it's the page's load-bearing action:

```html
<button type="submit" class="w-full inline-flex items-center justify-center gap-2 bg-accent-500 hover:bg-accent-600 text-white font-bold text-base md:text-lg px-7 py-4 rounded-xl mt-6 transition-all shadow-xl shadow-accent-500/40 hover:shadow-2xl hover:shadow-accent-500/50 hover:scale-[1.01]">
    <svg class="w-5 h-5" ...><path stroke-width="1.5" d="..."/></svg>
    {Label}
</button>
```

Below the button, a tiny privacy reassurance line in `text-base text-slate-500 mt-3 flex items-center justify-center gap-1.5` with a green check icon (`stroke-width="2.5"` per the w-4 chip exception): "Tu información está segura. Sin spam, nunca." Mandatory on both contact pages.

### 16.6 Trust column — four required cards

The right column contains exactly four cards, in this order:

1. **¿Qué sigue? timeline** — `bg-white border border-slate-200 rounded-2xl shadow-md shadow-slate-200/40 p-6 md:p-7`. Header: brand-600 `icon-glass` chip with clock icon + "¿Qué sigue?" h2. Body: an `<ol class="relative space-y-5">` with three steps; each step has a numbered badge (`w-8 h-8 rounded-full bg-slate-900 text-white` for steps 1–2, `bg-accent-500 text-white` for step 3 — the meeting moment), and a `ring-4 ring-white` so the badges read as floating dots over a vertical `bg-slate-200` connecting line (`<span aria-hidden="true" class="absolute left-4 top-2 bottom-2 w-px bg-slate-200"></span>`).
2. **Sin compromiso card** — `bg-slate-900 text-white rounded-2xl border border-slate-800 p-6 md:p-7 relative overflow-hidden shadow-lg shadow-slate-300/40`. Two decorative blur orbs (brand-500/15 + accent-500/10). Header: muted green chip + "Sin compromiso" h2. Body: a `<ul class="space-y-3">` with four bullets, each prefixed by a `w-5 h-5 bg-green-500/20` chip with a green check (`stroke-width="3"` per §11.5).
3. **"Antes de la llamada" mini-FAQ** — `bg-white border border-slate-200 rounded-2xl shadow-md shadow-slate-200/40 p-6 md:p-7`. Header: muted brand-100 chip with question-mark icon + "Antes de la llamada" h2. Body: a `<dl>` with **exactly three Q/A pairs** about the most common pre-meeting questions (timeline, hosting/domain ownership, plan flexibility). Each Q/A pair after the first opens with `pt-3 border-t border-slate-100`.
4. **Direct email fallback** — `bg-white border border-slate-200 rounded-2xl shadow-md shadow-slate-200/40 p-5 text-center`. Single paragraph: "¿Prefieres escribirnos directo?" + a `mailto:admin@yocode.mx` link. Always last in the column.

### 16.7 Error states (the documented semantic-red exception to §2.5)

Form validation messages and Django `messages` rendering **must** use red. The `red-*` ban in §2.5 applies to **decorative** color choices only; semantic error states (form validation, destructive-action confirmations) are exempt. The canonical patterns:

**Top-of-form error banner** (when `form.errors` is non-empty):

```html
<div class="mb-6 max-w-3xl mx-auto bg-red-50 border-2 border-red-200 rounded-xl p-4">
    <div class="flex items-start gap-3">
        <svg class="w-5 h-5 text-red-600 flex-shrink-0 mt-0.5" ...><path stroke-width="1.5" d="..."/></svg>
        <div>
            <p class="text-base font-bold text-red-900 mb-1">Por favor revisa los siguientes campos:</p>
            <ul class="text-base text-red-800 list-disc pl-5 space-y-1">
                {% for field in form %}
                    {% for error in field.errors %}
                        <li><strong>{{ field.label }}:</strong> {{ error }}</li>
                    {% endfor %}
                {% endfor %}
            </ul>
        </div>
    </div>
</div>
```

**Required-field marker:** always `<span class="text-red-500" aria-label="obligatorio">*</span>`.

**Inline field error:** always `<p class="text-red-600 text-base mt-1">{{ form.field.errors.0 }}</p>`.

**Django `messages` banner:**
- Error message: `bg-red-50 border-red-200 text-red-800`.
- Warning / info message: `bg-amber-50 border-amber-200 text-amber-900`. The `amber-*` ban is also lifted for semantic warnings, but **only** for `messages.warning` banners; never use amber for decorative purposes.

### 16.8 Mobile responsiveness (§10 specialised for contact pages)

- The 2-column layout collapses to a single stack below `lg:` (1024 px). Form first, then the four trust cards in order.
- Form sections always use `p-6 md:p-8` (slightly more than landing-page cards because the form fields need breathing room around them).
- The hero's 3-cell expectation strip stays `grid-cols-3` at every breakpoint — it's already compact and reads as a triplet promise. Use `px-3 py-2.5 sm:px-4 sm:py-3` for the cell padding so cells don't get cramped on phones.
- Submit button is always `w-full` (no `sm:w-auto` variant — the action is too important to hug its label).
- Required-field markers (`*`) are visible at every breakpoint; do not hide them on mobile.

### 16.9 Contact-page audit checklist (additions to §11)

When auditing a contact page:
- [ ] Hero has back-nav pill, two-badge row (accent + green pulse), H1, subtitle, 3-cell expectation strip — in that order.
- [ ] Form is broken into exactly 3 numbered sections (01 / 02 / 03), each with brand-100 chip + eyebrow + helper sentence.
- [ ] Section 02 has `bg-slate-50/50` subtle tint.
- [ ] Submit button is solid accent-500 (never gradient), `w-full`, `text-base md:text-lg`, with leading icon.
- [ ] Privacy reassurance line under the submit button is present.
- [ ] Trust column has exactly four cards in the prescribed order.
- [ ] "¿Qué sigue?" timeline has step 3 in accent-500 (not slate-900) — that's the "meeting moment" visual signal.
- [ ] "Sin compromiso" card is `bg-slate-900` (the only dark card on the form section).
- [ ] Pre-meeting FAQ has exactly 3 Q/A pairs.
- [ ] Direct email fallback is the last card.
- [ ] All form validation states use the §16.7 red patterns (semantic exception).
- [ ] No `bg-gradient-to-*` anywhere except the back-nav pill.
- [ ] No `stroke-width="2"` anywhere — use `1.5` for body icons, `2.5` for `w-4` chip checks, `3` for `w-3` overlay checks.

---

## Cross-reference

- **Site-wide design rules:** [design_rules.md](design_rules.md)
- **Lesson HTML rules:** [lessons_desing.md](lessons_desing.md)
- **PDF rules:** [pdf_desing.md](pdf_desing.md)
- **Email rules:** [email_design.md](email_design.md)
- **Franchise page implementation:** [apps/landing/templates/landing/franchise.html](apps/landing/templates/landing/franchise.html)
- **MVP mirror implementation:** [apps/landing/templates/landing/mvp.html](apps/landing/templates/landing/mvp.html)
- **Franchise tests:** [apps/landing/tests.py](apps/landing/tests.py)
- **PRD release notes:** search `franchise` in [PRD_YoCode.md](PRD_YoCode.md).
