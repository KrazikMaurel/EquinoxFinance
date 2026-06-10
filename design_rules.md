# YoCode Design System & Brand Guidelines

**Version:** 2.1 — Updated April 28, 2026
**Scope:** Public site (`/`, `/franquicia/`, `/preguntas-frecuentes/`, `/privacidad/`, `/terminos/`), authenticated app (dashboard, lessons, AI chat, admin) and all base-template chrome.

This document is the **single source of truth** for the YoCode visual design system. It is exhaustive by design — every page, component, button, form, modal, badge, table and color must follow these specifications so the entire site can be audited against this file.

> **How to use this document for an audit:** Open the page being audited side-by-side with this file. For every visible element, locate its specification in the table or template below and verify the class names, colors, sizes, spacing, hover states and responsive breakpoints match exactly. Any deviation is a design bug.

> **What changed in 2.1 (2026-04-28):** the system now formalises the landing-page icon polish from v2.75 of the PRD — `.icon-glass` inset highlight on saturated gradient containers (§13.5), the icon-container hover micro-interaction on `.stat-card` / `.feature-card` (§12.13), and the reusable `<symbol>` + `<use>` star pattern that consolidated 60 inline 5-pointed-star paths into one definition (new §36). Three new icons added to the §29.1 Heroicons v2 reference: `rocket-launch` (launch / ship semantic), `cube` (tangible deliverable), and the **solid** `sparkles` variant (filled, for inline AI-emphasis pills). The §11.2 star rating now points to §36 for the canonical pattern.

> **What changed in 2.0:** the system formalised the franchise-page (`/franquicia/`) patterns introduced in April 2026 — section-header pills with icons, stat chips, watermark numbers, comparison cards, three-tier pricing cards, featured dark cards with corner ribbons, process-step cards, accent-pill navigation buttons, and Heroicons v2 stroke standards. New sections §29–§32 cover patterns that didn't exist in 1.0.

---

## 1. Color Palette

### 1.1 Primary Colors (Brand - Blue)
Used for primary branding elements, links, focus rings and secondary accents.

| Token | Hex | RGB | Tailwind Class | Usage |
|-------|-----|-----|----------------|-------|
| brand-50 | `#eff6ff` | rgb(239, 246, 255) | `bg-brand-50` | Tints, very light hovers on light bg |
| brand-100 | `#dbeafe` | rgb(219, 234, 254) | `bg-brand-100`, `text-brand-100` | Light backgrounds, badges, lesson number circles |
| brand-200 | `#bfdbfe` | rgb(191, 219, 254) | `bg-brand-200`, `border-brand-200` | Subtle borders, hover backgrounds |
| brand-300 | `#93c5fd` | rgb(147, 197, 253) | `text-brand-300` | Light text on dark backgrounds, secondary lesson badges |
| brand-400 | `#60a5fa` | rgb(96, 165, 250) | `text-brand-400` | Icons on dark backgrounds, subtle highlights |
| brand-500 | `#3b82f6` | rgb(59, 130, 246) | `bg-brand-500` | Primary blue, gradients, decorative blurs (`bg-brand-500/10`) |
| brand-600 | `#2563eb` | rgb(37, 99, 235) | `bg-brand-600` | Primary buttons on light, links, focus rings |
| brand-700 | `#1d4ed8` | rgb(29, 78, 216) | `bg-brand-700`, `text-brand-700` | Primary button hover states, badge text on light |
| brand-800 | `#1e40af` | rgb(30, 64, 175) | `bg-brand-800` | Dark accents, hero gradient stops |
| brand-900 | `#1e3a8a` | rgb(30, 58, 138) | `bg-brand-900`, `via-brand-900` | Dark section background gradient stops |

### 1.2 Accent Colors (Orange)
Used for CTAs, highlights, badges and attention-grabbing elements.

| Token | Hex | RGB | Tailwind Class | Usage |
|-------|-----|-----|----------------|-------|
| accent-50 | `#fff7ed` | rgb(255, 247, 237) | `bg-accent-50` | Tints inside light highlight cards |
| accent-100 | `#ffedd5` | rgb(255, 237, 213) | `bg-accent-100`, `text-accent-700` pair | Light badge backgrounds on light sections |
| accent-200 | `#fed7aa` | rgb(254, 215, 170) | `border-accent-200` | Highlighted lesson borders, subtle dividers |
| accent-300 | `#fdba74` | rgb(253, 186, 116) | `text-accent-300` | Light accent text |
| accent-400 | `#fb923c` | rgb(251, 146, 60) | `text-accent-400`, `from-accent-400` | Gradient text, badge text on dark, icons |
| accent-500 | `#f97316` | rgb(249, 115, 22) | `bg-accent-500`, `from-accent-500` | Primary CTA buttons, decorative blurs (`bg-accent-500/10`) |
| accent-600 | `#ea580c` | rgb(234, 88, 12) | `bg-accent-600`, `to-accent-600` | CTA hover states, gradient end stops |
| accent-700 | `#c2410c` | rgb(194, 65, 12) | `bg-accent-700`, `text-accent-700` | Deep accents, badge text on light |

### 1.3 Neutral Colors (Slate)
Used for text, surfaces, borders and structural UI.

| Token | Hex | Tailwind Class | Usage |
|-------|-----|----------------|-------|
| slate-50 | `#f8fafc` | `bg-slate-50` | Light section backgrounds, lesson row backgrounds |
| slate-100 | `#f1f5f9` | `bg-slate-100`, `border-slate-100` | Card divider lines, image-reference container backgrounds |
| slate-200 | `#e2e8f0` | `border-slate-200` | All standard borders on light, table borders, input borders |
| slate-300 | `#cbd5e1` | `text-slate-300`, `border-slate-300` | Secondary text on dark, input borders |
| slate-400 | `#94a3b8` | `text-slate-400` | Muted text, image-reference helper text |
| slate-500 | `#64748b` | `text-slate-500` | Secondary text on light, card subtitles |
| slate-600 | `#475569` | `text-slate-600` | Body text on light, card descriptions |
| slate-700 | `#334155` | `text-slate-700` | Emphasized text on light, table headers |
| slate-800 | `#1e293b` | `bg-slate-800` | Code block backgrounds, dark UI surfaces |
| slate-900 | `#0f172a` | `bg-slate-900`, `text-slate-900`, `from-slate-900` | Primary text on light, dark backgrounds |

### 1.4 Utility Colors (Status & Feature)

| Color | Tailwind Class | Usage |
|-------|----------------|-------|
| Green-100 | `bg-green-100`, `text-green-700` | Light "success" / "Popular" badges on light sections |
| Green-400 | `text-green-400`, `bg-green-400` | Success icons, checkmarks, pulse indicators |
| Green-500 | `bg-green-500/20` | Success badge backgrounds on dark |
| Red-100 | `bg-red-100`, `border-red-200`, `text-red-800` | Error message bubbles, alert backgrounds |
| Red-500 | `bg-red-500`, `text-red-500` | Destructive button states, error icons |
| Red-600 | `text-red-600` | Error text below forms |
| Yellow-100 | `bg-yellow-100`, `text-yellow-700` | Warning badges |
| Yellow-400 | `text-yellow-400` | Star ratings, warning icons on dark |
| Purple-400 | `text-purple-400` | Feature highlight icons (AI, special features) |
| Purple-500 | `bg-purple-500/20`, `bg-purple-500` | Feature icon backgrounds, gradient stops |
| Pink-500 / Pink-600 | `from-pink-500 to-pink-600` | Creative project gradients (HTML/web lessons) |
| Violet-500 / Violet-600 | `from-violet-500 to-violet-600` | Creative project gradients (invitations, design) |
| Fuchsia-600 | `to-fuchsia-600` | Creative gradient end stops |
| Emerald-500 / Emerald-600 | `from-emerald-500 to-emerald-600` | Creative project gradients (portfolio) |
| Cyan-500 | `from-cyan-500` | Windows-themed image headers |

### 1.5 Color Pairings Reference (Background ↔ Text)
Always use these pairings to guarantee WCAG AA contrast:

| Background | Primary Text | Secondary Text | Muted Text |
|------------|--------------|----------------|------------|
| `bg-white` | `text-slate-900` | `text-slate-600` | `text-slate-500` |
| `bg-slate-50` | `text-slate-900` | `text-slate-600` | `text-slate-500` |
| `bg-slate-100` | `text-slate-900` | `text-slate-700` | `text-slate-500` |
| `bg-slate-900` | `text-white` | `text-slate-300` | `text-slate-400` |
| `bg-brand-600` | `text-white` | `text-brand-100` | `text-brand-200` |
| `bg-accent-500` | `text-white` | `text-accent-50` | `text-accent-100` |

---

## 2. Section Backgrounds

### 2.1 Dark Sections (Hero, Proof of Concept, Final CTA, FAQ)
```html
class="bg-gradient-to-br from-slate-900 via-brand-900 to-slate-900"
```

### 2.2 Light Sections (Pricing, Features, Curriculum content)
```html
class="bg-slate-50"
<!-- or -->
class="bg-white"
<!-- or transition between sections -->
class="bg-gradient-to-b from-slate-50 to-white"
```

### 2.3 Split Sections (Dark header + Light content, e.g., Curriculum)
```html
<section id="curriculum" class="relative overflow-hidden">
    <!-- Dark Header -->
    <div class="bg-slate-900 pt-16 md:pt-20 pb-16 relative">...</div>
    <!-- Light Content -->
    <div class="bg-gradient-to-b from-slate-50 to-white pt-12 pb-20">...</div>
</section>
```

---

## 3. Background Decorations

All dark sections must include these decorative blur elements (placed inside the section, after the background gradient):

```html
<div class="absolute top-0 left-0 w-full h-full">
    <div class="absolute top-20 left-10 w-72 h-72 bg-brand-500/10 rounded-full blur-3xl"></div>
    <div class="absolute bottom-20 right-10 w-96 h-96 bg-accent-500/10 rounded-full blur-3xl"></div>
    <div class="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 w-[600px] h-[600px] bg-brand-600/5 rounded-full blur-3xl"></div>
</div>
```

**Variants by section size:**
- Compact dark headers (e.g., curriculum top): only top-left + top-right small blurs (`w-64 h-64` and `w-48 h-48`)
- Full hero/CTA sections: all three blurs as above

**Key specifications:**
- Top-left blur: `w-72 h-72 bg-brand-500/10`
- Bottom-right blur: `w-96 h-96 bg-accent-500/10`
- Center blur: `w-[500px]-[600px] bg-brand-600/5`
- All blurs use `rounded-full blur-3xl`
- Parent must be `relative overflow-hidden`
- Content must be wrapped in `relative z-10`

---

## 4. Typography

### 4.1 Headings
- **H1 (Hero):** `text-3xl sm:text-4xl md:text-5xl lg:text-6xl font-bold leading-tight`
- **H2 (Section):** `text-3xl md:text-4xl lg:text-5xl font-bold`
- **H3 (Card / Sub-section):** `text-xl md:text-2xl font-bold` (cards) or `text-xl sm:text-2xl md:text-3xl lg:text-4xl font-bold` (large sub-section)
- **H4 (Feature / Item title):** `font-semibold text-base sm:text-lg text-slate-900` (light) or `text-white font-semibold text-base sm:text-lg` (dark)
- **H5 (Inline / minor heading):** `font-semibold text-base text-slate-700` or `text-slate-300`

### 4.2 Body Text
- **Large (Hero / Section descriptions):** `text-lg sm:text-xl md:text-2xl`
- **Medium (Card descriptions / Feature descriptions):** `text-base md:text-lg`
- **Regular:** `text-base` (16px) — default body
- **Badges and Labels:** `text-base` minimum

### 4.3 Responsive Text Rules (MANDATORY)
- Always use responsive breakpoints (`sm:`, `md:`, `lg:`) for headings and important paragraphs.
- Mobile-first: start with `text-base`, scale up.
- **MINIMUM READABLE SIZE: `text-base` (16px). No text on the site may be smaller.**
- Do **NOT** use `text-xs` (12px) or `text-sm` (14px) anywhere user-facing.
- Paragraphs should use at least `text-base md:text-lg` for comfortable reading.
- Line height for paragraphs: `leading-relaxed` (1.625) on long text, default on UI text.

### 4.4 Text Colors

| Surface | Primary | Secondary | Muted | Link |
|---------|---------|-----------|-------|------|
| Dark | `text-white` | `text-slate-300` | `text-slate-400` | `text-accent-400` (hover: `text-accent-300`) |
| Light | `text-slate-900` | `text-slate-600` | `text-slate-500` | `text-brand-600` (hover: `text-brand-700`) |

### 4.5 Gradient Text (Accent Highlights)
For highlighted words inside H1/H2 headings:
```html
<span class="bg-gradient-to-r from-accent-400 to-accent-500 bg-clip-text text-transparent">
    Highlighted Text
</span>
```

For brand-coloured highlights:
```html
<span class="bg-gradient-to-r from-brand-400 to-brand-600 bg-clip-text text-transparent">
    Highlighted Text
</span>
```

### 4.6 Font Weights
- `font-normal` (400): body text — rarely overridden
- `font-medium` (500): emphasised body text, badge text
- `font-semibold` (600): H4, sub-headings, button text
- `font-bold` (700): all H1/H2/H3, primary CTA buttons, badge text on dark

---

## 5. Badges & Labels

### 5.1 Section Badge (Dark Background) — placed above an H2
```html
<span class="inline-block bg-accent-500/20 text-accent-400 text-base font-bold px-4 py-1.5 rounded-full mb-4 border border-accent-500/30">
    BADGE TEXT
</span>
```

### 5.2 Hero Badge (with live indicator dot)
```html
<span class="inline-flex items-center gap-2 bg-accent-500/20 text-accent-400 text-base font-bold px-5 py-2.5 rounded-full mb-8 border border-accent-500/30">
    <span class="w-2.5 h-2.5 bg-green-400 rounded-full animate-pulse"></span>
    Badge Text
</span>
```

### 5.3 Status Badges (Light Background)

| Status | Class | Use |
|--------|-------|-----|
| Popular | `bg-green-100 text-green-700 px-2 py-1 rounded-full text-base font-medium` | Highlighting popular lessons |
| Nuevo | `bg-pink-100 text-pink-700` / `bg-violet-100 text-violet-700` / `bg-emerald-100 text-emerald-700` (color matches lesson family) | Newly added content |
| Final | `bg-accent-100 text-accent-700 px-2 py-1 rounded-full text-base font-medium` | Capstone / final lesson |
| Lecciones range | `bg-brand-500/30 text-brand-300 px-2 py-0.5 rounded-full text-base font-medium` | Lesson range pill on dark |
| Bonus | `bg-purple-100 text-purple-700 px-2 py-1 rounded-full text-base font-medium` | Bonus content |

### 5.4 Numeric Badge (Lesson Number Circle)

| Lesson Family | Class |
|---------------|-------|
| Foundation (1-5) | `w-10 h-10 bg-brand-100 rounded-lg flex items-center justify-center text-brand-600 font-bold text-base flex-shrink-0` |
| Practical (6-10) | `w-10 h-10 bg-accent-100 rounded-lg flex items-center justify-center text-accent-600 font-bold text-base flex-shrink-0` |
| Capstone (10) | `w-10 h-10 bg-gradient-to-br from-accent-500 to-accent-600 rounded-lg flex items-center justify-center text-white font-bold text-base flex-shrink-0 shadow-md shadow-accent-500/30` |
| Creative HTML (12) | `w-10 h-10 bg-gradient-to-br from-pink-500 to-fuchsia-600 rounded-lg flex items-center justify-center text-white font-bold text-base flex-shrink-0 shadow-md shadow-pink-500/30` |
| Creative Invitations (13) | `w-10 h-10 bg-gradient-to-br from-violet-500 to-purple-600 rounded-lg ... shadow-violet-500/30` |
| Creative Portfolio (14) | `w-10 h-10 bg-gradient-to-br from-emerald-500 to-green-600 rounded-lg ... shadow-emerald-500/30` |

### 5.5 Card Group Badge (Big Number Tile in Card Header)

| Group | Class |
|-------|-------|
| Foundation | `w-12 h-12 bg-gradient-to-br from-brand-500 to-brand-600 rounded-xl flex items-center justify-center text-white font-bold shadow-lg shadow-brand-500/30` (text "1-5") |
| Practical | `w-12 h-12 bg-gradient-to-br from-accent-500 to-accent-600 rounded-xl ... shadow-accent-500/30` (text "6-10") |
| Creative | `w-12 h-12 bg-gradient-to-br from-pink-500 via-fuchsia-500 to-violet-600 rounded-xl ... shadow-pink-500/30` (text "12+") |

---

## 6. Buttons

### 6.1 Primary CTA — Accent Gradient (Dark or Light Background)
```html
<a href="#" class="group bg-gradient-to-r from-accent-500 to-accent-600 hover:from-accent-600 hover:to-accent-700 text-white px-8 py-4 rounded-xl font-bold text-lg transition-all shadow-xl shadow-accent-500/30 hover:shadow-accent-500/40 hover:scale-105 flex items-center justify-center gap-3">
    <span>Button Text</span>
    <span class="bg-white/20 px-3 py-1 rounded-lg text-base">$1,999 MXN</span>
    <svg class="w-5 h-5 group-hover:translate-x-1 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7l5 5m0 0l-5 5m5-5H6"/>
    </svg>
</a>
```

### 6.2 Secondary Button — Glass-morphism (Dark Background only)
```html
<a href="#" class="group bg-white/5 hover:bg-white/10 backdrop-blur-sm text-white px-8 py-4 rounded-xl font-semibold text-lg transition-all border border-white/10 hover:border-accent-500/50 flex items-center justify-center gap-2">
    <svg class="w-6 h-6">…</svg>
    <span>Button Text</span>
</a>
```

### 6.3 Solid Brand Button (Light Background, e.g., Pricing card)
```html
<a href="#" class="block w-full bg-brand-600 hover:bg-brand-700 text-white py-4 rounded-xl font-bold text-lg transition-all shadow-lg shadow-brand-600/30 hover:shadow-xl hover:shadow-brand-600/40 text-center">
    Button Text
</a>
```

### 6.4 Outline Button (Light Background)
```html
<a href="#" class="inline-flex items-center justify-center gap-2 bg-white hover:bg-slate-50 text-brand-600 border-2 border-brand-600 hover:border-brand-700 px-6 py-3 rounded-xl font-semibold text-base md:text-lg transition-all">
    <span>Button Text</span>
</a>
```

### 6.5 Tertiary / Text Button (Both Backgrounds)
```html
<!-- on dark -->
<a href="#" class="inline-flex items-center gap-2 text-slate-300 hover:text-white text-base font-medium transition-colors">…</a>
<!-- on light -->
<a href="#" class="inline-flex items-center gap-2 text-slate-600 hover:text-slate-900 text-base font-medium transition-colors">…</a>
```

### 6.6 Destructive Button
```html
<button class="bg-red-600 hover:bg-red-700 text-white px-6 py-3 rounded-xl font-semibold text-base transition-all shadow-lg shadow-red-600/30">
    Eliminar
</button>
```

### 6.7 Icon-only Button (Round)
```html
<button class="w-10 h-10 flex items-center justify-center rounded-full bg-white/5 hover:bg-white/10 border border-white/10 text-slate-300 hover:text-white transition-all">
    <svg class="w-5 h-5">…</svg>
</button>
```

### 6.8 Disabled State (applies to all buttons)
- Add `disabled:bg-slate-300 disabled:cursor-not-allowed disabled:hover:scale-100 disabled:shadow-none`
- Disabled text colour: `disabled:text-slate-500`

### 6.9 Button Size Reference

| Size | Padding | Font | Use |
|------|---------|------|-----|
| sm | `px-4 py-2` | `text-base font-medium` | Inline, compact actions |
| md | `px-6 py-3` | `text-base md:text-lg font-semibold` | Most secondary/outline buttons |
| lg | `px-8 py-4` | `text-lg font-bold` | Primary CTA, hero buttons |
| xl (block) | `w-full py-4` | `text-lg font-bold` | Pricing card, mobile CTA |

### 6.10 Quick-Reply Pill Button (Chat suggestions)
```html
<button class="px-4 py-2 bg-slate-100 hover:bg-slate-200 rounded-full text-base text-slate-700 transition-colors">
    Quick reply text
</button>
```

---

## 7. Cards

### 7.1 Glass-morphism Card (Dark Sections)
```html
<div class="bg-white/5 backdrop-blur-sm rounded-2xl p-6 border border-white/10 hover:border-accent-500/50 transition-all hover:bg-white/10 group">
    <!-- Card content -->
</div>
```

### 7.2 Feature Card (Light Sections, with hover lift)
```html
<div class="bg-white rounded-2xl p-6 shadow-md border border-slate-200 feature-card">
    <!-- Card content -->
</div>
```
> Pair with the `.feature-card` CSS class (see §12) for the lift effect.

### 7.3 Curriculum Card (Light, container for lesson list)
```html
<div class="bg-white rounded-2xl shadow-xl border border-slate-200 p-6 md:p-8">
    <div class="flex items-center gap-3 mb-6 pb-4 border-b border-slate-100">
        <!-- Group badge tile (§5.5) -->
        <div>
            <h3 class="text-xl md:text-2xl font-bold text-slate-900">Card Title</h3>
            <p class="text-base md:text-lg text-slate-500">Subtitle text</p>
        </div>
    </div>
    <div class="space-y-3">
        <!-- Lesson rows (§7.4) -->
    </div>
</div>
```

### 7.4 Lesson Row (inside Curriculum Card)
**Standard row:**
```html
<div class="flex items-start gap-4 p-4 rounded-xl bg-slate-50 border border-transparent">
    <!-- Numeric badge (§5.4) -->
    <div class="flex-1">
        <h4 class="font-semibold text-base md:text-lg text-slate-900">Lesson title</h4>
        <p class="text-base md:text-lg text-slate-600 mt-1">Lesson description.</p>
    </div>
    <!-- Optional status badge (§5.3) -->
</div>
```

**Highlighted row (capstone or new):**
```html
<div class="flex items-start gap-4 p-4 rounded-xl bg-gradient-to-r from-{color}-50 to-{color}-50 border-2 border-{color}-200">
    …
</div>
```

### 7.5 Pricing Card (Light Section)
```html
<div class="bg-white rounded-3xl shadow-2xl border-2 border-brand-200 p-8 md:p-10 relative">
    <!-- Optional ribbon badge -->
    <span class="absolute -top-4 left-1/2 -translate-x-1/2 bg-accent-500 text-white text-base font-bold px-4 py-1.5 rounded-full shadow-md shadow-accent-500/30">
        MÁS POPULAR
    </span>
    <h3 class="text-2xl md:text-3xl font-bold text-slate-900">Plan Name</h3>
    <p class="text-base md:text-lg text-slate-600 mt-2">Plan description</p>
    <div class="mt-6 flex items-baseline gap-2">
        <span class="text-4xl md:text-5xl font-bold text-slate-900">$1,999</span>
        <span class="text-base md:text-lg text-slate-500">MXN / pago único</span>
    </div>
    <ul class="mt-6 space-y-3">…</ul>
    <a href="#" class="block w-full mt-8 …">CTA Button</a>
</div>
```

### 7.6 Testimonial Card
```html
<div class="bg-white rounded-2xl p-6 shadow-md border border-slate-200 showcase-card">
    <div class="flex items-center gap-3 mb-4">
        <div class="w-12 h-12 rounded-full bg-gradient-to-br from-brand-500 to-brand-600 flex items-center justify-center text-white font-bold text-lg">
            CO
        </div>
        <div>
            <p class="font-semibold text-base text-slate-900">Carlos Olivares</p>
            <p class="text-base text-slate-500">Director de Operaciones</p>
        </div>
    </div>
    <div class="flex gap-1 mb-3">
        <!-- 5 stars -->
        <svg class="w-5 h-5 text-yellow-400" fill="currentColor" viewBox="0 0 24 24"><path d="M12 .587l3.668 7.568L24 9.75l-6 5.848 1.417 8.252L12 19.771l-7.417 4.079L6 15.598 0 9.75l8.332-1.595z"/></svg>
        …
    </div>
    <p class="text-base md:text-lg text-slate-600 leading-relaxed">"Quote text…"</p>
</div>
```

### 7.7 Highlighted Box (Dark Sections, content emphasis)
```html
<div class="bg-gradient-to-r from-accent-500/10 to-brand-500/10 rounded-3xl p-8 md:p-12 border border-white/10 backdrop-blur-sm">
    <!-- Content -->
</div>
```

### 7.8 Stat Card (number + label)
```html
<div class="bg-white/5 backdrop-blur-sm rounded-2xl p-6 border border-white/10 stat-card text-center">
    <p class="counter-number text-4xl md:text-5xl font-bold text-white">14</p>
    <p class="text-base md:text-lg text-slate-300 mt-2">Lecciones</p>
</div>
```

---

## 8. Icons

### 8.1 Icon Container (Dark Background)
```html
<div class="w-12 h-12 bg-brand-500/20 rounded-xl flex items-center justify-center group-hover:bg-brand-500/30 transition-colors">
    <svg class="w-6 h-6 text-brand-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <!-- Icon path -->
    </svg>
</div>
```

### 8.2 Icon Container (Light Background)
```html
<div class="w-12 h-12 bg-brand-100 rounded-xl flex items-center justify-center">
    <svg class="w-6 h-6 text-brand-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <!-- Icon path -->
    </svg>
</div>
```

### 8.3 Icon Colors by Type

| Type | Background | Stroke / Fill |
|------|------------|---------------|
| Brand feature | `bg-brand-500/20` (dark) / `bg-brand-100` (light) | `text-brand-400` / `text-brand-600` |
| Accent feature | `bg-accent-500/20` / `bg-accent-100` | `text-accent-400` / `text-accent-600` |
| Success / Check | `bg-green-500/20` / `bg-green-100` | `text-green-400` / `text-green-600` |
| Warning | `bg-yellow-500/20` / `bg-yellow-100` | `text-yellow-400` / `text-yellow-600` |
| Error | `bg-red-500/20` / `bg-red-100` | `text-red-400` / `text-red-600` |
| Special / AI | `bg-purple-500/20` / `bg-purple-100` | `text-purple-400` / `text-purple-600` |
| Creative (HTML / web) | `bg-gradient-to-br from-pink-500 to-fuchsia-600` | `text-white` |

### 8.4 Standard Icon Sizes

| Context | Class |
|---------|-------|
| Inline with text | `w-4 h-4` (with `flex-shrink-0`) |
| Card icon | `w-5 h-5` or `w-6 h-6` |
| Hero / large icon container | `w-8 h-8` inside `w-16 h-16` container |
| Button icon | `w-5 h-5` |
| Avatar / number badge | sized via container `w-10 h-10` or `w-12 h-12` |

### 8.5 Checkmark Icon (Standard Pattern)
```html
<div class="w-5 h-5 bg-green-500/20 rounded-full flex items-center justify-center flex-shrink-0">
    <svg class="w-3 h-3 text-green-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="3" d="M5 13l4 4L19 7"/>
    </svg>
</div>
```

### 8.6 SVG Standards (Heroicons v2)
- **Default standard: Heroicons v2.** All outline icons site-wide use the v2 path data + the v2 stroke-width.
- Always use `viewBox="0 0 24 24"` for icon SVGs.
- **Stroke icons: `fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"`** — `stroke-width="1.5"` is the v2 default.
- The only exception is **tiny check icons** (≤ 14px, e.g., inside `w-3.5 h-3.5` chips or `w-5 h-5` green-100 circles) where `stroke-width="2.5"` or `"3"` is allowed for legibility. These are a known design call-out, not a deviation.
- Filled icons: `fill="currentColor"` (used for star ratings, social glyphs, decorative shapes).
- Always include `flex-shrink-0` on icons inside flex containers so they never squish.
- See §29 for the complete Heroicons v2 reference table mapping every recurring icon used on the site to its `d` attribute.

---

## 9. Forms & Inputs

### 9.1 Text Input (Light Background)
```html
<label for="email" class="block text-base font-semibold text-slate-700 mb-2">Correo electrónico</label>
<input type="email" id="email" name="email"
       class="w-full px-4 py-3 border border-slate-300 rounded-xl text-base text-slate-900 placeholder-slate-400 focus:ring-2 focus:ring-brand-500 focus:border-brand-500 transition-all"
       placeholder="tu@correo.com" required>
<p class="mt-2 text-base text-slate-500">Helper text goes here.</p>
```

### 9.2 Textarea
```html
<textarea rows="4"
          class="w-full px-4 py-3 border border-slate-300 rounded-xl text-base text-slate-900 placeholder-slate-400 focus:ring-2 focus:ring-brand-500 focus:border-brand-500 resize-none transition-all"
          placeholder="Escribe tu mensaje…"></textarea>
```

### 9.3 Select Dropdown
```html
<select class="w-full px-4 py-3 border border-slate-300 rounded-xl text-base text-slate-900 focus:ring-2 focus:ring-brand-500 focus:border-brand-500 transition-all bg-white">
    <option>Opción 1</option>
</select>
```

### 9.4 Checkbox
```html
<label class="flex items-start gap-3 cursor-pointer">
    <input type="checkbox" class="mt-1 w-5 h-5 rounded border-slate-300 text-brand-600 focus:ring-2 focus:ring-brand-500 focus:ring-offset-0">
    <span class="text-base text-slate-700">Acepto los términos y condiciones</span>
</label>
```

### 9.5 Radio Group
```html
<label class="flex items-center gap-3 cursor-pointer p-3 rounded-xl border border-slate-200 hover:border-brand-300 hover:bg-slate-50 transition-all">
    <input type="radio" name="plan" class="w-5 h-5 text-brand-600 border-slate-300 focus:ring-2 focus:ring-brand-500">
    <span class="text-base font-medium text-slate-900">Plan name</span>
</label>
```

### 9.6 Form Validation States

| State | Class additions |
|-------|-----------------|
| Default | `border-slate-300 focus:border-brand-500 focus:ring-brand-500` |
| Error | `border-red-500 focus:border-red-500 focus:ring-red-500` + `<p class="mt-2 text-base text-red-600">Error message</p>` |
| Success | `border-green-500 focus:border-green-500 focus:ring-green-500` |
| Disabled | `bg-slate-100 text-slate-500 cursor-not-allowed` |

### 9.7 Form Container
```html
<form class="space-y-5 max-w-md mx-auto">
    <!-- Fields -->
    <button type="submit" class="block w-full bg-brand-600 hover:bg-brand-700 …">Enviar</button>
</form>
```

---

## 10. Spacing & Layout

### 10.1 Container
```html
<div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
```
- **Narrow content (forms, articles):** `max-w-2xl`
- **Medium (testimonials, prose):** `max-w-3xl` or `max-w-4xl`
- **Wide (landing, dashboards):** `max-w-7xl` (default)

### 10.2 Section Padding
- Standard section: `py-20`
- Hero / final CTA: `py-20 md:py-28` or `py-24`
- Compact section: `py-12 md:py-16`
- Split section header: `pt-16 md:pt-20 pb-16`
- Split section body: `pt-12 pb-20`

### 10.3 Grid Layouts

| Columns | Class |
|---------|-------|
| 4 columns (responsive) | `grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6` |
| 3 columns (responsive) | `grid grid-cols-1 md:grid-cols-3 gap-6 md:gap-8` |
| 2 columns (responsive) | `grid grid-cols-1 md:grid-cols-2 gap-6 md:gap-8` |
| Image grid (side-by-side / stacked) | `grid grid-cols-1 md:grid-cols-2 gap-4 md:gap-6` |

### 10.4 Flex Layouts
```html
<!-- Stack on mobile, row on tablet+ -->
<div class="flex flex-col sm:flex-row gap-4 justify-center items-center">

<!-- Spaced row -->
<div class="flex items-center justify-between gap-4">
```

### 10.5 Vertical Spacing inside Cards
- Between sections inside card: `mb-6 md:mb-8`
- Between list items: `space-y-3` (standard) or `space-y-4` (looser)
- Between paragraph and heading: `mt-2` after title, `mt-1` for tight subtitles

### 10.6 Border Radius Tokens

| Token | Class | Use |
|-------|-------|-----|
| Small | `rounded-md` | Inline tags |
| Standard | `rounded-lg` | Number badges, code blocks |
| Medium | `rounded-xl` | Buttons, inputs, lesson rows, icon containers |
| Large | `rounded-2xl` | Cards, modal content |
| Extra-large | `rounded-3xl` | Pricing cards, highlighted boxes |
| Pill | `rounded-full` | Badges, pulse dots, avatar circles |

---

## 11. Trust Badges & Social Proof

### 11.1 Trust Badge Row (Dark Background)
```html
<div class="flex flex-wrap items-center justify-center gap-4 md:gap-6 text-base">
    <span class="flex items-center gap-2 bg-white/5 backdrop-blur-sm px-4 py-2 rounded-full border border-white/10">
        <div class="w-5 h-5 bg-green-500/20 rounded-full flex items-center justify-center">
            <svg class="w-3 h-3 text-green-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="3" d="M5 13l4 4L19 7"/>
            </svg>
        </div>
        <span class="text-slate-300">Pago seguro con Stripe</span>
    </span>
</div>
```

### 11.2 Star Rating
**Always use the reusable `<symbol>` pattern from §36** for any 5-star row. Inlining the path 5+ times in a single page is a documentation violation as of v2.1 (the landing-page testimonials section formerly inlined the same path 60 times — ~17 KB of avoidable bytes).

Canonical markup (filled stars, `text-amber-400` on light surfaces / `text-yellow-400` legacy alias also accepted):

```html
<div class="flex items-center gap-1 mb-4">
    <svg class="w-5 h-5 text-amber-400" aria-hidden="true"><use href="#icon-star-filled"/></svg>
    <svg class="w-5 h-5 text-amber-400" aria-hidden="true"><use href="#icon-star-filled"/></svg>
    <svg class="w-5 h-5 text-amber-400" aria-hidden="true"><use href="#icon-star-filled"/></svg>
    <svg class="w-5 h-5 text-amber-400" aria-hidden="true"><use href="#icon-star-filled"/></svg>
    <svg class="w-5 h-5 text-amber-400" aria-hidden="true"><use href="#icon-star-filled"/></svg>
</div>
```

For mixed (e.g., 4 of 5) ratings, swap the empty stars to a `<use href="#icon-star-empty"/>` (define a second symbol with `fill="none" stroke="currentColor"`). Empty fill color: `text-slate-300`.

The `<symbol id="icon-star-filled">` definition itself goes once at the top of `{% block content %}` — see §36.1.

---

## 12. Animations & Transitions

### 12.1 Standard Transition
```html
class="transition-all duration-300"
```
Most interactive elements use `transition-all` (default 150ms). For more deliberate movement, override with `duration-300`.

### 12.2 Hover Scale
```html
class="hover:scale-105 transition-all"
```

### 12.3 Icon Arrow Movement
```html
class="group-hover:translate-x-1 transition-transform"
```

### 12.4 Pulse Indicator (Live Status Dot)
```html
<span class="w-2.5 h-2.5 bg-green-400 rounded-full animate-pulse"></span>
```

### 12.5 Card Hover Lift (CSS)
Define once in the page `<style>`:
```css
.feature-card {
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}
.feature-card:hover {
    transform: translateY(-8px);
    box-shadow: 0 25px 50px rgba(0, 0, 0, 0.12);
}
```

### 12.6 Lesson Row Hover Slide
```css
.lesson-card {
    transition: all 0.3s ease;
}
.lesson-card:hover {
    transform: translateX(5px);
    border-color: #3b82f6;
}
```

### 12.7 Showcase Card Subtle Lift
```css
.showcase-card {
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}
.showcase-card:hover {
    transform: translateY(-4px);
}
```

### 12.8 Animated Hero Gradient
```css
.hero-gradient {
    background: linear-gradient(-45deg, #1e40af, #3b82f6, #6366f1, #4f46e5, #2563eb);
    background-size: 400% 400%;
    animation: gradientShift 12s ease infinite;
}
@keyframes gradientShift {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}
```

### 12.9 Pulse Glow (CTA emphasis)
```css
.pulse-glow {
    animation: pulseGlow 2s ease-in-out infinite;
}
@keyframes pulseGlow {
    0%, 100% { box-shadow: 0 0 0 0 rgba(249, 115, 22, 0.5); }
    50%      { box-shadow: 0 0 0 20px rgba(249, 115, 22, 0); }
}
```

### 12.10 Float (icons, illustrations)
```css
.float-animation { animation: float 6s ease-in-out infinite; }
@keyframes float {
    0%, 100% { transform: translateY(0px); }
    50%      { transform: translateY(-10px); }
}
```

### 12.11 Gradient Text Animation
```css
.gradient-text-animate {
    background: linear-gradient(90deg, #f97316, #fbbf24, #f97316);
    background-size: 200% auto;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    animation: gradientText 3s ease infinite;
}
@keyframes gradientText {
    0% { background-position: 0% center; }
    50% { background-position: 100% center; }
    100% { background-position: 0% center; }
}
```

### 12.12 Reduced Motion
For accessibility, every animation should be paused when the user prefers reduced motion:
```css
@media (prefers-reduced-motion: reduce) {
    .hero-gradient, .float-animation, .pulse-glow,
    .gradient-text-animate, .scroll-track { animation: none !important; }
    *, *::before, *::after { transition-duration: 0.01ms !important; }
}
```

### 12.13 Icon Container Hover Delight (`.stat-card` / `.feature-card`)
A subtle springy rotate-and-scale on the icon container only — never the whole card — so the layout stays stable while the icon "tilts toward you."

```css
/* Icon delight on stat-card / feature-card hover.
   Lives on the icon container, not the whole card, so layout is stable. */
.stat-card .icon-glass,
.feature-card .icon-glass {
    transition: transform 0.4s cubic-bezier(0.34, 1.56, 0.64, 1);
}
.stat-card:hover .icon-glass,
.feature-card:hover .icon-glass {
    transform: rotate(-4deg) scale(1.08);
}

@media (prefers-reduced-motion: reduce) {
    .stat-card:hover .icon-glass,
    .feature-card:hover .icon-glass {
        transform: none;
    }
}
```

**Rules:**
- The cubic-bezier `(0.34, 1.56, 0.64, 1)` overshoots slightly — that's intentional (gives the "spring" feel). Don't change it.
- Rotate `-4deg` only (left-tilt). Right-tilt feels falling.
- Scale `1.08` is the upper limit — anything above `1.1` looks cartoonish.
- The hover must live on the **icon container** (the `<div class="icon-glass …">` wrapper), not on the `<svg>` or the parent `.stat-card`.
- Cards that are themselves clickable (see §6.x) keep their card-level hover (lift, shadow change). The icon-level hover is a *secondary* delight and stacks fine.
- Cards that are purely informational (the three "Cómo funciona" step cards) get **no hover effect** — they're meant to read as a frozen diagram.

---

## 13. Shadows

### 13.1 Button Shadows
- Primary CTA (accent): `shadow-xl shadow-accent-500/30 hover:shadow-accent-500/40`
- Brand button: `shadow-lg shadow-brand-600/30 hover:shadow-xl hover:shadow-brand-600/40`
- Destructive: `shadow-lg shadow-red-600/30`

### 13.2 Card Shadows

| Background | Resting | Hover |
|------------|---------|-------|
| Light surface | `shadow-md` or `shadow-lg` | `shadow-xl` (with `feature-card` lift) |
| Curriculum / pricing card | `shadow-xl` or `shadow-2xl` | unchanged |
| Dark surface | `border border-white/10` (no shadow) | `border-accent-500/50` |

### 13.3 Numeric Badge Shadows
Match the badge gradient color: `shadow-md shadow-{color}-500/30` (e.g., `shadow-pink-500/30`).

### 13.4 Inset Shadows (Images)
```html
class="shadow-inner group-hover:shadow-lg transition-all"
```

### 13.5 Icon Glass Inset Highlight (`.icon-glass`)
Defined in the page `<style>` of any template that uses saturated gradient icon containers:

```css
/* Glass-edge highlight on saturated gradient icon containers */
.icon-glass {
    box-shadow:
        inset 0 1px 0 rgba(255, 255, 255, 0.25),
        inset 0 -1px 0 rgba(0, 0, 0, 0.08);
}
```

Adds a 1px white inset highlight at the top edge and a 1px black inset shadow at the bottom edge — gives saturated gradient containers a subtle glass-button feel without disturbing the gradient itself.

**Where to apply (`icon-glass` ON):**
- The three "Cómo funciona" step icon wrappers (`from-brand-500 to-brand-600`, `from-accent-500 to-accent-600`, `from-green-500 to-green-600`).
- All four `.stat-card` icon tiles (`bg-brand-600`, `bg-accent-600`, `bg-green-600`, `bg-purple-600`).
- The pricing-card and "Lo que vas a construir" gradient icon squares.
- Any future feature card that uses a saturated `bg-{color}-600` or `bg-gradient-to-br from-{color}-500 to-{color}-600` square holding a white icon.

**Where NOT to apply (`icon-glass` OFF):**
- Light tinted circles (`bg-green-100`, `bg-brand-100`, `bg-accent-100`) — the highlight is invisible against pastel fills.
- Glass-morphism icon wrappers (`bg-white/10` on dark sections) — they already have their own translucent edge.
- Any container without a fully saturated fill.

**Compatibility:** safe to combine with `icon-halo` (the blue/orange/green halo glow on the "Cómo funciona" steps) and with the §12.13 hover micro-interaction.

---

## 14. Section Structure Templates

### 14.1 Dark Section Template
```html
<section class="py-20 bg-gradient-to-br from-slate-900 via-brand-900 to-slate-900 text-white relative overflow-hidden">
    <div class="absolute top-0 left-0 w-full h-full">
        <div class="absolute top-20 left-10 w-72 h-72 bg-brand-500/10 rounded-full blur-3xl"></div>
        <div class="absolute bottom-20 right-10 w-96 h-96 bg-accent-500/10 rounded-full blur-3xl"></div>
        <div class="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 w-[600px] h-[600px] bg-brand-600/5 rounded-full blur-3xl"></div>
    </div>

    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 relative z-10">
        <div class="text-center mb-12">
            <span class="inline-block bg-accent-500/20 text-accent-400 text-base font-bold px-4 py-1.5 rounded-full mb-4 border border-accent-500/30">
                SECTION LABEL
            </span>
            <h2 class="text-3xl md:text-5xl font-bold text-white mb-6">
                Section Title with
                <span class="bg-gradient-to-r from-accent-400 to-accent-500 bg-clip-text text-transparent">Accent</span>
            </h2>
            <p class="text-slate-300 max-w-3xl mx-auto text-lg md:text-xl">
                Section description text.
            </p>
        </div>
        <!-- Section content -->
    </div>
</section>
```

### 14.2 Light Section Template
```html
<section class="py-20 bg-slate-50">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="text-center mb-12 md:mb-16">
            <span class="inline-block bg-brand-100 text-brand-700 text-base font-bold px-4 py-1.5 rounded-full mb-4">
                SECTION LABEL
            </span>
            <h2 class="text-3xl md:text-5xl font-bold text-slate-900 mb-6">
                Section Title with
                <span class="bg-gradient-to-r from-accent-400 to-accent-500 bg-clip-text text-transparent">Accent</span>
            </h2>
            <p class="text-slate-600 max-w-3xl mx-auto text-lg md:text-xl">
                Section description text.
            </p>
        </div>
        <!-- Section content -->
    </div>
</section>
```

### 14.3 Split Section (Dark Header + Light Body)
```html
<section id="section-id" class="relative overflow-hidden">
    <div class="bg-slate-900 pt-16 md:pt-20 pb-16 relative">
        <div class="absolute top-0 left-0 w-full h-full">
            <div class="absolute top-10 left-10 w-64 h-64 bg-brand-500/10 rounded-full blur-3xl"></div>
            <div class="absolute top-20 right-20 w-48 h-48 bg-accent-500/10 rounded-full blur-3xl"></div>
        </div>
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 relative z-10 text-center">
            <!-- Badge + H2 + paragraph -->
        </div>
    </div>
    <div class="bg-gradient-to-b from-slate-50 to-white pt-12 pb-20">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <!-- Cards / grid -->
        </div>
    </div>
</section>
```

---

## 15. Visual Reference (Image Displays)

Use this pattern to display instructional images with consistent styling across all lessons.

### 15.1 Single Image Visual Reference (Clickable)
```html
<div class="bg-slate-100 border border-slate-200 rounded-xl p-4 md:p-6 mb-5">
    <h4 class="font-semibold text-slate-900 text-base md:text-lg mb-4 flex items-center gap-2">
        <svg class="w-4 h-4 md:w-5 md:h-5 text-slate-600 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"/>
        </svg>
        Title describing the image
    </h4>
    <div class="bg-white rounded-xl border border-slate-200 overflow-hidden shadow-sm">
        <div class="p-3 md:p-4">
            <a href="/static/images/image_name.png" target="_blank" rel="noopener noreferrer" class="block cursor-pointer group">
                <img src="/static/images/image_name.png" alt="Descriptive alt text" class="w-full h-auto rounded-lg border border-slate-200 shadow-inner group-hover:opacity-90 group-hover:shadow-lg transition-all">
            </a>
            <p class="text-slate-600 text-base mt-3 text-center">Caption text explaining the image</p>
            <p class="text-slate-400 text-base mt-2 text-center flex items-center justify-center gap-1.5">
                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14"/>
                </svg>
                Toca para ampliar
            </p>
        </div>
    </div>
    <p class="text-slate-500 text-base mt-4 text-center italic">Optional additional context or note</p>
</div>
```

### 15.2 Side-by-Side Images (Desktop) / Stacked (Mobile)
```html
<div class="bg-slate-100 border border-slate-200 rounded-xl p-4 md:p-6 mb-5">
    <h4 class="font-semibold text-slate-900 text-base md:text-lg mb-4 flex items-center gap-2">…</h4>
    <div class="grid grid-cols-1 md:grid-cols-2 gap-4 md:gap-6">
        <!-- Card 1: Windows / Blue gradient header -->
        <div class="bg-white rounded-xl border border-slate-200 overflow-hidden shadow-sm">
            <div class="bg-gradient-to-r from-blue-500 to-cyan-500 px-4 py-2 flex items-center gap-2">
                <svg class="w-4 h-4 text-white flex-shrink-0">…</svg>
                <span class="text-white font-semibold text-base">Windows</span>
            </div>
            <div class="p-3 md:p-4">…</div>
        </div>
        <!-- Card 2: Mac / Slate gradient header -->
        <div class="bg-white rounded-xl border border-slate-200 overflow-hidden shadow-sm">
            <div class="bg-gradient-to-r from-slate-600 to-slate-700 px-4 py-2 flex items-center gap-2">…</div>
            <div class="p-3 md:p-4">…</div>
        </div>
    </div>
    <p class="text-slate-400 text-base mt-3 text-center flex items-center justify-center gap-1.5">…</p>
</div>
```

### 15.3 Image Card Header Color Conventions
| Topic | Gradient |
|-------|----------|
| Windows | `from-blue-500 to-cyan-500` |
| macOS | `from-slate-600 to-slate-700` |
| Linux | `from-yellow-500 to-orange-500` |
| AI / generic | `from-brand-500 to-brand-600` |
| Creative / web | `from-pink-500 to-fuchsia-600` |

---

## 16. Modals, Dialogs & Drawers

### 16.1 Modal Backdrop + Container
```html
<div class="fixed inset-0 z-50 bg-slate-900/75 backdrop-blur-sm flex items-center justify-center p-4">
    <div class="bg-white rounded-2xl shadow-2xl max-w-lg w-full p-6 md:p-8 relative">
        <button class="absolute top-4 right-4 w-8 h-8 flex items-center justify-center rounded-full text-slate-500 hover:text-slate-900 hover:bg-slate-100 transition-all">
            <svg class="w-5 h-5">…</svg>
        </button>
        <h3 class="text-xl md:text-2xl font-bold text-slate-900 mb-3">Modal title</h3>
        <p class="text-base md:text-lg text-slate-600 mb-6">Modal body…</p>
        <div class="flex flex-col sm:flex-row gap-3 justify-end">
            <!-- Buttons -->
        </div>
    </div>
</div>
```

### 16.2 Side Drawer (e.g., chat sidebar)
```html
<aside class="hidden md:flex md:w-64 flex-col bg-slate-900 text-white">…</aside>
```
Standard width: `md:w-64` (256px). Border between drawer and content: `border-slate-700` on dark, `border-slate-200` on light.

---

## 17. Navigation

### 17.1 Top Navigation Bar (Desktop)
```html
<nav class="bg-white/80 backdrop-blur-md border-b border-slate-200 sticky top-0 z-40">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex items-center justify-between h-16">
            <a href="/" class="flex items-center gap-2 text-lg font-bold text-slate-900">
                <img src="/static/img/logo.png" alt="YoCode" class="w-8 h-8">
                YoCode
            </a>
            <div class="hidden md:flex items-center gap-6">
                <a href="#" class="text-base font-medium text-slate-700 hover:text-brand-600 transition-colors">Link</a>
            </div>
            <a href="#" class="bg-brand-600 hover:bg-brand-700 text-white px-5 py-2 rounded-xl font-semibold text-base">CTA</a>
        </div>
    </div>
</nav>
```

### 17.2 Mobile Hamburger
```html
<button class="md:hidden w-10 h-10 flex items-center justify-center rounded-lg text-slate-700 hover:bg-slate-100 transition-all">
    <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16"/>
    </svg>
</button>
```

### 17.3 Footer
```html
<footer class="bg-slate-900 text-slate-300 py-12 md:py-16">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="grid grid-cols-1 md:grid-cols-4 gap-8 mb-8">
            <!-- Brand column + 3 link columns -->
        </div>
        <div class="border-t border-slate-700 pt-6 flex flex-col md:flex-row items-center justify-between gap-4 text-base text-slate-400">
            <p>© 2026 YoCode. Todos los derechos reservados.</p>
            <div class="flex gap-4">
                <a href="#" class="hover:text-white transition-colors">Privacidad</a>
                <a href="#" class="hover:text-white transition-colors">Términos</a>
            </div>
        </div>
    </div>
</footer>
```

---

## 18. Tables (Admin & Data)

### 18.1 Standard Data Table
```html
<div class="overflow-x-auto rounded-2xl border border-slate-200 shadow-sm">
    <table class="min-w-full divide-y divide-slate-200">
        <thead class="bg-slate-50">
            <tr>
                <th class="px-6 py-3 text-left text-base font-semibold text-slate-700 uppercase tracking-wider">Column</th>
            </tr>
        </thead>
        <tbody class="bg-white divide-y divide-slate-100">
            <tr class="hover:bg-slate-50 transition-colors">
                <td class="px-6 py-4 text-base text-slate-900">Cell value</td>
            </tr>
        </tbody>
    </table>
</div>
```

### 18.2 Action Cell (icons inside table row)
```html
<td class="px-6 py-4 text-right">
    <a href="#" class="inline-flex items-center gap-1 text-brand-600 hover:text-brand-700 font-medium text-base">
        <svg class="w-4 h-4">…</svg>
        Editar
    </a>
</td>
```

---

## 19. Lists

### 19.1 Bullet Feature List (with checkmark)
```html
<ul class="space-y-3">
    <li class="flex items-start gap-3">
        <div class="w-5 h-5 bg-green-500/20 rounded-full flex items-center justify-center flex-shrink-0 mt-0.5">
            <svg class="w-3 h-3 text-green-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="3" d="M5 13l4 4L19 7"/>
            </svg>
        </div>
        <span class="text-base md:text-lg text-slate-700">Feature description</span>
    </li>
</ul>
```

### 19.2 Numbered Step List
```html
<ol class="space-y-4">
    <li class="flex items-start gap-4">
        <div class="w-8 h-8 bg-brand-100 text-brand-600 font-bold rounded-full flex items-center justify-center flex-shrink-0">1</div>
        <div>
            <h4 class="font-semibold text-base md:text-lg text-slate-900">Step title</h4>
            <p class="text-base text-slate-600 mt-1">Step description.</p>
        </div>
    </li>
</ol>
```

---

## 20. Code Blocks & Inline Code

### 20.1 Code Block (Dark)
```html
<pre class="bg-slate-900 text-slate-100 p-4 rounded-xl overflow-x-auto border border-slate-700">
    <code class="text-base font-mono">print("Hola YoCode")</code>
</pre>
```

### 20.2 Inline Code
```html
<code class="bg-slate-100 text-brand-700 px-1.5 py-0.5 rounded font-mono text-base">variable_name</code>
```

### 20.3 Terminal Block (with prompt)
```html
<pre class="bg-slate-900 text-green-400 p-4 rounded-xl overflow-x-auto font-mono text-base">
$ python manage.py runserver
</pre>
```

---

## 21. Alerts & Notifications

### 21.1 Inline Alert (Success / Info / Warning / Error)
```html
<div class="flex items-start gap-3 bg-{color}-50 border border-{color}-200 text-{color}-800 rounded-xl p-4">
    <svg class="w-5 h-5 flex-shrink-0 mt-0.5">…</svg>
    <p class="text-base">Alert message text.</p>
</div>
```
Color tokens: `green` (success), `brand` (info), `yellow` (warning), `red` (error).

### 21.2 Toast / Snackbar (top-right)
```html
<div class="fixed top-4 right-4 z-50 bg-slate-900 text-white px-5 py-3 rounded-xl shadow-2xl flex items-center gap-3">
    <div class="w-2.5 h-2.5 bg-green-400 rounded-full"></div>
    <span class="text-base font-medium">Message text</span>
</div>
```

### 21.3 Banner (top of page, dismissible)
```html
<div class="bg-accent-500 text-white text-center py-3 px-4 text-base font-medium">
    Banner message —
    <a href="#" class="underline hover:no-underline">link text</a>
</div>
```

---

## 22. Progress, Skeleton & Loading States

### 22.1 Linear Progress Bar
```html
<div class="w-full bg-slate-200 rounded-full h-2 overflow-hidden">
    <div class="bg-gradient-to-r from-brand-500 to-brand-600 h-full transition-all" style="width: 60%"></div>
</div>
```

### 22.2 Spinner
```html
<svg class="animate-spin w-6 h-6 text-brand-600" fill="none" viewBox="0 0 24 24">
    <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
    <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v4a4 4 0 00-4 4H4z"></path>
</svg>
```

### 22.3 Three-Dot "Thinking" Indicator (used in chat)
```html
<div class="flex space-x-1">
    <div class="w-2 h-2 bg-slate-400 rounded-full animate-bounce" style="animation-delay: 0ms;"></div>
    <div class="w-2 h-2 bg-slate-400 rounded-full animate-bounce" style="animation-delay: 150ms;"></div>
    <div class="w-2 h-2 bg-slate-400 rounded-full animate-bounce" style="animation-delay: 300ms;"></div>
</div>
```

### 22.4 Skeleton Placeholder
```html
<div class="animate-pulse space-y-3">
    <div class="h-4 bg-slate-200 rounded w-3/4"></div>
    <div class="h-4 bg-slate-200 rounded w-1/2"></div>
</div>
```

---

## 23. Empty States
```html
<div class="text-center py-12 px-4">
    <div class="w-16 h-16 mx-auto mb-4 bg-slate-100 rounded-full flex items-center justify-center">
        <svg class="w-8 h-8 text-slate-400">…</svg>
    </div>
    <h3 class="text-xl font-bold text-slate-900 mb-2">No hay nada aquí todavía</h3>
    <p class="text-base md:text-lg text-slate-600 max-w-md mx-auto mb-6">Empty state description.</p>
    <a href="#" class="inline-flex items-center gap-2 bg-brand-600 hover:bg-brand-700 text-white px-6 py-3 rounded-xl font-semibold text-base">
        Primary action
    </a>
</div>
```

---

## 24. Accordion / Details (FAQ)

```html
<details class="bg-white/5 backdrop-blur-sm rounded-xl border border-white/10 hover:border-accent-500/50 transition-all group self-start">
    <summary class="flex items-center justify-between gap-3 p-4 cursor-pointer list-none">
        <h3 class="text-base md:text-lg font-semibold text-white">Question</h3>
        <svg class="w-4 h-4 text-accent-400 flex-shrink-0 transition-transform group-open:rotate-180" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"/>
        </svg>
    </summary>
    <div class="px-4 pb-4">
        <p class="text-slate-300 text-base leading-relaxed">Answer text.</p>
    </div>
</details>
```

Light variant: swap `bg-white/5 border-white/10` → `bg-white border-slate-200`, `text-white` → `text-slate-900`, `text-slate-300` → `text-slate-600`.

---

## 25. Responsive & Mobile-First Rules

### 25.1 Breakpoints (Tailwind defaults — never change)
| Prefix | Min width | Use |
|--------|-----------|-----|
| (none) | 0 | Mobile (default) |
| `sm:` | 640px | Large phones / small tablets |
| `md:` | 768px | Tablets / small laptops |
| `lg:` | 1024px | Laptops / desktops |
| `xl:` | 1280px | Large desktops |
| `2xl:` | 1536px | Extra-wide |

### 25.2 Required Responsive Patterns
- All grids start `grid-cols-1` and expand at `md:` or `lg:`.
- Padding scales: `p-4 md:p-6 lg:p-8`.
- Section padding: `py-12 md:py-16 lg:py-20`.
- Text scales: see §4.
- Buttons stretch full-width on mobile when stacked: `w-full sm:w-auto`.
- Hide/show by breakpoint: `hidden md:block` or `md:hidden` for mobile-only.
- Touch targets must be at least 44×44px (use `py-3 px-4` minimum on tap-able elements).

### 25.3 Mobile Audit Checklist
- [ ] No horizontal scroll on any viewport ≥ 320px.
- [ ] All text ≥ 16px (`text-base`).
- [ ] All buttons / links have ≥ 44px tap height.
- [ ] All grids collapse to single column at default.
- [ ] All hover states have a touch-friendly fallback (no information conveyed by hover only).
- [ ] Images use `w-full h-auto` and never overflow.
- [ ] Modals fit inside viewport with `p-4` margin.

---

## 26. Accessibility Standards

- All interactive elements must include `focus:ring-2 focus:ring-brand-500 focus:ring-offset-2` (or `focus:ring-offset-slate-900` on dark).
- Color contrast must meet **WCAG AA** (≥ 4.5:1 for body text, ≥ 3:1 for large text).
- Every `<img>` must have an `alt` attribute (descriptive, not just filename).
- Every external link uses `rel="noopener noreferrer"` and `target="_blank"` only when justified.
- Semantic landmarks: `<header>`, `<nav>`, `<main>`, `<section>`, `<footer>` — never replace with generic `<div>`.
- Headings must be sequential — never skip from H2 to H4.
- Form inputs must have associated `<label>` elements.
- Animated content respects `prefers-reduced-motion` (see §12.12).

---

## 27. Brand Voice in Copy

- Always write in **Spanish (Mexico)**.
- Address the user with **tú** (informal you) — never **usted**.
- Use plain, conversational language — no technical jargon without explanation.
- Section labels are written in **UPPERCASE** with bold styling (see §5.1).
- Headings can use **gradient text** for the highlighted word (see §4.5).
- Currency is shown as `$1,999 MXN` (with the comma separator and the MXN suffix).

---

## 28. Audit Cheat Sheet

| Element | Dark Background | Light Background |
|---------|-----------------|------------------|
| Section background | `from-slate-900 via-brand-900 to-slate-900` | `bg-slate-50` or `bg-white` |
| Primary text | `text-white` | `text-slate-900` |
| Secondary text | `text-slate-300` | `text-slate-600` |
| Muted text | `text-slate-400` | `text-slate-500` |
| Card | `bg-white/5 border-white/10` | `bg-white border-slate-200` |
| Card hover | `hover:border-accent-500/50` | `hover:border-brand-300` (or feature-card lift) |
| Section badge | `bg-accent-500/20 text-accent-400` | `bg-brand-100 text-brand-700` |
| Status badge (success) | `bg-green-500/20 text-green-400` | `bg-green-100 text-green-700` |
| Primary CTA | `from-accent-500 to-accent-600` | `bg-brand-600` |
| Outline button | `border border-white/10 text-white` | `border-2 border-brand-600 text-brand-600` |
| Input field | (rare) `bg-white text-slate-900` | `bg-white text-slate-900 border-slate-300` |
| Focus ring | `focus:ring-brand-500 focus:ring-offset-slate-900` | `focus:ring-brand-500 focus:ring-offset-2` |
| Icon container | `bg-{color}-500/20 text-{color}-400` | `bg-{color}-100 text-{color}-600` |
| Divider | `border-white/10` | `border-slate-200` (`border-slate-100` for inner dividers) |
| Shadow | none (use border) | `shadow-md` / `shadow-lg` / `shadow-xl` |

> **Audit rule of thumb:** every visible element on the site must map to exactly one row in the table above (or to a template in §5–§32). If it does not, it's either a bug or a documentation gap — fix the element to match the spec, or add the missing pattern to this file.

---

## 29. Heroicons v2 Reference

Single source of truth for every recurring outline icon used on the site. All paths are Heroicons v2 outline (`stroke-width="1.5"`, `viewBox="0 0 24 24"`, `fill="none"`, `stroke="currentColor"`, `stroke-linecap="round"`, `stroke-linejoin="round"`).

Use `<svg class="w-{size} h-{size} text-{color}" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="..."/></svg>` for every entry below.

### 29.1 Most-used icons by semantic role

| Semantic | Heroicons v2 name | `d` attribute |
|----------|-------------------|---------------|
| Computer/platform | `computer-desktop` | `M9 17.25v1.007a3 3 0 01-.879 2.122L7.5 21h9l-.621-.621A3 3 0 0115 18.257V17.25m6-12V15a2.25 2.25 0 01-2.25 2.25H5.25A2.25 2.25 0 013 15V5.25m18 0A2.25 2.25 0 0018.75 3H5.25A2.25 2.25 0 003 5.25m18 0V12a2.25 2.25 0 01-2.25 2.25H5.25A2.25 2.25 0 013 12V5.25` |
| Books / lessons | `book-open` | `M12 6.042A8.967 8.967 0 006 3.75c-1.052 0-2.062.18-3 .512v14.25A8.987 8.987 0 016 18c2.305 0 4.408.867 6 2.292m0-14.25a8.966 8.966 0 016-2.292c1.052 0 2.062.18 3 .512v14.25A8.987 8.987 0 0018 18a8.967 8.967 0 00-6 2.292m0-14.25v14.25` |
| AI / sparkles | `sparkles` | `M9.813 15.904L9 18.75l-.813-2.846a4.5 4.5 0 00-3.09-3.09L2.25 12l2.846-.813a4.5 4.5 0 003.09-3.09L9 5.25l.813 2.846a4.5 4.5 0 003.09 3.09L15.75 12l-2.846.813a4.5 4.5 0 00-3.09 3.09zM18.259 8.715L18 9.75l-.259-1.035a3.375 3.375 0 00-2.455-2.456L14.25 6l1.036-.259a3.375 3.375 0 002.455-2.456L18 2.25l.259 1.035a3.375 3.375 0 002.456 2.456L21.75 6l-1.035.259a3.375 3.375 0 00-2.456 2.456zM16.894 20.567L16.5 21.75l-.394-1.183a2.25 2.25 0 00-1.423-1.423L13.5 18.75l1.183-.394a2.25 2.25 0 001.423-1.423l.394-1.183.394 1.183a2.25 2.25 0 001.423 1.423l1.183.394-1.183.394a2.25 2.25 0 00-1.423 1.423z` |
| Credit card / payments | `credit-card` | `M2.25 8.25h19.5M2.25 9h19.5m-16.5 5.25h6m-6 2.25h3m-3.75 3h15a2.25 2.25 0 002.25-2.25V6.75A2.25 2.25 0 0019.5 4.5h-15a2.25 2.25 0 00-2.25 2.25v10.5A2.25 2.25 0 004.5 19.5z` |
| Settings / admin | `adjustments-horizontal` | `M10.5 6h9.75M10.5 6a1.5 1.5 0 11-3 0m3 0a1.5 1.5 0 10-3 0M3.75 6H7.5m3 12h9.75m-9.75 0a1.5 1.5 0 01-3 0m3 0a1.5 1.5 0 00-3 0m-3.75 0H7.5m9-6h3.75m-3.75 0a1.5 1.5 0 01-3 0m3 0a1.5 1.5 0 00-3 0m-9.75 0h9.75` |
| Verified / support | `check-badge` | `M9 12.75L11.25 15 15 9.75M21 12c0 1.268-.63 2.39-1.593 3.068a3.745 3.745 0 01-1.043 3.296 3.745 3.745 0 01-3.296 1.043A3.745 3.745 0 0112 21c-1.268 0-2.39-.63-3.068-1.593a3.746 3.746 0 01-3.296-1.043 3.745 3.745 0 01-1.043-3.296A3.745 3.745 0 013 12c0-1.268.63-2.39 1.593-3.068a3.745 3.745 0 011.043-3.296 3.746 3.746 0 013.296-1.043A3.746 3.746 0 0112 3c1.268 0 2.39.63 3.068 1.593a3.746 3.746 0 013.296 1.043 3.746 3.746 0 011.043 3.296A3.745 3.745 0 0121 12z` |
| Office / corporate | `building-office-2` | `M3.75 21h16.5M4.5 3h15M5.25 3v18m13.5-18v18M9 6.75h1.5m-1.5 3h1.5m-1.5 3h1.5m3-6H15m-1.5 3H15m-1.5 3H15M9 21v-3.375c0-.621.504-1.125 1.125-1.125h3.75c.621 0 1.125.504 1.125 1.125V21` |
| University / education | `academic-cap` | `M4.26 10.147a60.438 60.438 0 00-.491 6.347A48.62 48.62 0 0112 20.904a48.62 48.62 0 018.232-4.41 60.46 60.46 0 00-.491-6.347m-15.482 0a50.636 50.636 0 00-2.658-.813A59.906 59.906 0 0112 3.493a59.903 59.903 0 0110.399 5.84c-.896.248-1.783.52-2.658.814m-15.482 0A50.717 50.717 0 0112 13.489a50.702 50.702 0 017.74-3.342M6.75 15a.75.75 0 100-1.5.75.75 0 000 1.5zm0 0v-3.675A55.378 55.378 0 0112 8.443m-7.007 11.55A5.981 5.981 0 006.75 15.75v-1.5` |
| Industry / business | `briefcase` | `M20.25 14.15v4.073a2.25 2.25 0 01-2.25 2.25h-12a2.25 2.25 0 01-2.25-2.25v-4.073M5.25 14.25h13.5M5.25 14.25a2.25 2.25 0 01-2.25-2.25v-4.073M18.75 14.25a2.25 2.25 0 002.25-2.25v-4.073M12 6.75v.75m6.75-.75v.75M12 6.75A4.5 4.5 0 008.25 4.5h-1.5A2.25 2.25 0 004.5 6.75v1.5M12 6.75v1.5m0-1.5A4.5 4.5 0 0115.75 4.5h1.5A2.25 2.25 0 0119.5 6.75v1.5m-7.5 0V6.75m0 1.5h7.5` |
| Globe / regional | `globe-americas` | `M6.115 5.19l.319 1.913A6 6 0 008.11 10.36L9.75 12l-.387.775c-.217.433-.132.956.21 1.298l1.348 1.348c.21.21.329.497.329.795v1.089c0 .426.24.815.622 1.006l.153.076c.433.217.956.132 1.298-.21l.723-.723a8.7 8.7 0 002.288-4.042 1.087 1.087 0 00-.358-1.099l-1.33-1.108c-.251-.21-.582-.299-.905-.245l-1.17.195a1.125 1.125 0 01-.98-.314l-.295-.295a1.125 1.125 0 010-1.591l.13-.132a1.125 1.125 0 011.3-.21l.603.302a.809.809 0 001.086-1.086L14.25 7.5l1.256-.837a4.5 4.5 0 001.528-1.732l.146-.292M6.115 5.19A9 9 0 1017.18 4.64M6.115 5.19A8.965 8.965 0 0112 3c1.929 0 3.716.607 5.18 1.64` |
| Government / library | `building-library` | `M12 21v-8.25M15.75 21v-8.25M8.25 21v-8.25M3 9l9-6 9 6m-1.5 12V10.332A48.36 48.36 0 0012 9.75c-2.551 0-5.056.2-7.5.582V21M3 21h18M12 6.75h.008v.008H12V6.75z` |
| Heart / personal life | `heart` | `M21 8.25c0-2.485-2.099-4.5-4.688-4.5-1.935 0-3.597 1.126-4.312 2.733-.715-1.607-2.377-2.733-4.313-2.733C5.1 3.75 3 5.765 3 8.25c0 7.22 9 12 9 12s9-4.78 9-12z` |
| Building / storefront | `building-storefront` | `M13.5 21v-7.5a.75.75 0 01.75-.75h3a.75.75 0 01.75.75V21m-4.5 0H2.36m11.14 0H18m0 0h3.64m-1.39 0V9.349m-16.5 11.65V9.35m0 0a3.001 3.001 0 003.75-.615A2.993 2.993 0 009.75 9.75c.896 0 1.7-.393 2.25-1.016a2.993 2.993 0 002.25 1.016c.896 0 1.7-.393 2.25-1.015a3.001 3.001 0 003.75.614m-16.5 0a3.004 3.004 0 01-.621-4.72L4.318 3.44A1.5 1.5 0 015.378 3h13.243a1.5 1.5 0 011.06.44l1.19 1.189a3 3 0 01-.621 4.72m-13.5 8.65h3.75a.75.75 0 00.75-.75V13.5a.75.75 0 00-.75-.75H6.75a.75.75 0 00-.75.75v3.75c0 .415.336.75.75.75z` |
| Bolt / fast | `bolt` | `M3.75 13.5l10.5-11.25L12 10.5h8.25L9.75 21.75 12 13.5H3.75z` (v2 alt: `M13 10V3L4 14h7v7l9-11h-7z` for inline use) |
| Trending up | `arrow-trending-up` | `M2.25 18L9 11.25l4.306 4.307a11.95 11.95 0 015.814-5.519l2.74-1.22m0 0l-5.94-2.281m5.94 2.28l-2.28 5.941` |
| Arrow up (savings) | `arrow-up` | `M19 14l-7 7m0 0l-7-7m7 7V3` (used in `-XX%` discount badges as a literal "down" graphic — note: pair the path with rotation if needed for upward semantic) |
| Lightning / spark | `bolt-mini` | `M13 10V3L4 14h7v7l9-11h-7z` (compact v1-style, kept for inline accent chips) |
| Check / done | `check` | `M5 13l4 4L19 7` (kept as the standard checkmark; tiny variant uses `stroke-width="2"` or `"2.5"`) |
| Right arrow | `arrow-right` | `M13 7l5 5m0 0l-5 5m5-5H6` |
| Left arrow (back) | `arrow-left` | `M15 19l-7-7 7-7` |
| Down chevron | `chevron-down` | `M19 9l-7 7-7-7` |
| Launch / ship / use it | `rocket-launch` | `M15.59 14.37a6 6 0 01-5.84 7.38v-4.8m5.84-2.58a14.98 14.98 0 006.16-12.12A14.98 14.98 0 009.631 8.41m5.96 5.96a14.926 14.926 0 01-5.841 2.58m-.119-8.54a6 6 0 00-7.381 5.84h4.8m2.581-5.84a14.927 14.927 0 00-2.58 5.84m2.699 2.7c-.103.021-.207.041-.311.06a15.09 15.09 0 01-2.448-2.448 14.9 14.9 0 01.06-.312m-2.24 2.39a4.493 4.493 0 00-1.757 4.306 4.493 4.493 0 004.306-1.758M16.5 9a1.5 1.5 0 11-3 0 1.5 1.5 0 013 0z` |
| Tangible deliverable / output | `cube` | `M21 7.5l-9-5.25L3 7.5m18 0l-9 5.25m9-5.25v9l-9 5.25M3 7.5l9 5.25M3 7.5v9l9 5.25m0-9v9` |

**Solid (filled) icon variants.** Some inline contexts (small accent pills on dark sections) need the **filled** sibling of an outline icon. Use `fill="currentColor"` instead of `stroke`, and use the v2 solid path data:

| Semantic | Heroicons v2 solid name | `d` attribute |
|----------|-------------------------|---------------|
| AI / sparkles (filled) | `sparkles-solid` | `M9 4.5a.75.75 0 01.721.544l.813 2.846a3.75 3.75 0 002.576 2.576l2.846.813a.75.75 0 010 1.442l-2.846.813a3.75 3.75 0 00-2.576 2.576l-.813 2.846a.75.75 0 01-1.442 0l-.813-2.846a3.75 3.75 0 00-2.576-2.576l-2.846-.813a.75.75 0 010-1.442l2.846-.813A3.75 3.75 0 007.466 7.89l.813-2.846A.75.75 0 019 4.5zM18 1.5a.75.75 0 01.728.568l.258 1.036a2.63 2.63 0 001.91 1.91l1.036.258a.75.75 0 010 1.456l-1.036.258a2.63 2.63 0 00-1.91 1.91l-.258 1.036a.75.75 0 01-1.456 0l-.258-1.036a2.624 2.624 0 00-1.91-1.91l-1.036-.258a.75.75 0 010-1.456l1.036-.258a2.624 2.624 0 001.91-1.91l.258-1.036A.75.75 0 0118 1.5zM16.5 15a.75.75 0 01.712.513l.394 1.183c.15.447.5.799.948.948l1.183.395a.75.75 0 010 1.422l-1.183.395a1.5 1.5 0 00-.948.948l-.395 1.183a.75.75 0 01-1.422 0l-.395-1.183a1.5 1.5 0 00-.948-.948l-1.183-.395a.75.75 0 010-1.422l1.183-.395a1.5 1.5 0 00.948-.948l.395-1.183A.75.75 0 0116.5 15z` |

**Anti-pattern: lightning bolt for "AI."** A lightning bolt (`bolt`, `bolt-mini`) reads as "fast/electric" generically. For pills that label something as AI-driven, use `sparkles-solid` instead — it's the universal AI signifier and ties the pill text to the AI message. As of v2.1 there are zero lightning bolts left on the landing page.

### 29.2 Stroke-width selection rule
- **Default:** `stroke-width="1.5"` for all sizes ≥ 16px.
- **Tiny check icons:** `stroke-width="2.5"` allowed inside `w-3.5 h-3.5` chip checkmarks for legibility. `stroke-width="3"` allowed inside `w-3 h-3` icons inside `w-5 h-5` green-100 circles.
- **Never use `stroke-width="2"` again on outline icons site-wide** — it's the v1 default and will look heavier than the rest of the system.

### 29.3 Icon size selection rule
| Container | Icon size | Use |
|-----------|-----------|-----|
| Inline with text / chip badge | `w-3.5 h-3.5` or `w-4 h-4` | Section badges, status pills, small list rows |
| Standard button icon | `w-5 h-5` | Inside primary CTAs, tertiary links |
| Card icon container (large) | `w-6 h-6` inside `w-12 h-12` container | El concepto, Cómo adquirir steps |
| Hero card icon container | `w-7 h-7` inside `w-14 h-14` container | Para quién es, Por qué funciona |
| Hero card icon (extra-large) | `w-8 h-8` inside `w-16 h-16` container | Page hero, Privacy hero |

---

## 30. New Card Patterns (Franchise & B2B)

### 30.1 Section Header Pill (Light, with icon)
The standard header for every section on `/franquicia/`. Replaces the plain uppercase text from §5.1 when the section needs a more prominent semantic anchor. Always pairs eyebrow icon + label:

```html
<span class="inline-flex items-center gap-2 bg-brand-100 text-brand-700 text-base font-bold px-4 py-1.5 rounded-full mb-4 border border-brand-200">
    <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="..."/>
    </svg>
    SECTION LABEL
</span>
```

### 30.2 Stat Chip (small inline metric badge)
Used inside cards to lead with a quantitative claim before any prose. Color-coded by semantic.

```html
<!-- Green = success / margin / no-cost -->
<span class="inline-flex items-center gap-1.5 bg-green-50 text-green-700 text-base font-bold px-2.5 py-1 rounded-md border border-green-200 mb-3">
    <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6"/>
    </svg>
    ~92% margen
</span>

<!-- Brand-blue = institutional / count -->
<span class="inline-flex items-center gap-1.5 bg-brand-50 text-brand-700 text-base font-bold px-2.5 py-1 rounded-md border border-brand-200 mb-3">…</span>

<!-- Accent-orange = premium / featured -->
<span class="inline-flex items-center gap-1.5 bg-accent-50 text-accent-700 text-base font-bold px-2.5 py-1 rounded-md border border-accent-200 mb-3">…</span>

<!-- Purple = MRR / recurring -->
<span class="inline-flex items-center gap-1.5 bg-purple-50 text-purple-700 …">…</span>

<!-- Emerald = first-mover / regional -->
<span class="inline-flex items-center gap-1.5 bg-emerald-50 text-emerald-700 …">…</span>
```

### 30.3 Color-Coded Audience Tag
Pill badges with a left-side icon, used inside segment cards to mark audience type. Color maps to segment theme.

```html
<span class="inline-flex items-center gap-1.5 bg-{color}-50 text-{color}-700 text-base font-semibold px-3 py-1 rounded-md border border-{color}-200 mb-3">
    <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">…</svg>
    Audience label
</span>
```

| Audience | Color |
|----------|-------|
| Corporate (200+ empleados) | `brand` (50/700/200) |
| University / educación superior | `accent` (50/700/200) |
| Vertical específica (industry) | `purple` (50/700/200) |
| Latinoamérica / regional | `emerald` (50/700/200) |
| Sector público / government (dark surface) | `bg-white/10 text-white border-white/20` |

### 30.4 Watermark Number (decorative card number)
Large faded number positioned absolutely in the top-right corner of a card. Behind the content (`pointer-events-none select-none`).

```html
<div class="bg-white rounded-md border border-slate-200 p-6 md:p-7 hover:border-brand-300 hover:shadow-lg transition-all relative overflow-hidden">
    <span class="absolute top-4 right-5 text-5xl md:text-6xl font-bold text-slate-100 leading-none select-none pointer-events-none">01</span>
    <div class="relative z-10">
        <!-- Card content -->
    </div>
</div>
```

Variant for full-width feature card (`lg:col-span-3`): `text-5xl md:text-6xl lg:text-7xl`. On dark surfaces use `text-slate-700/50` instead of `text-slate-100`.

### 30.5 Discount / Savings Badge
Used inside Complementos comparison cards to flag savings vs market rates.

```html
<span class="inline-flex items-center gap-1 bg-green-100 text-green-700 text-base font-bold px-2.5 py-0.5 rounded-md border border-green-200 flex-shrink-0">
    <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M19 14l-7 7m0 0l-7-7m7 7V3"/>
    </svg>
    -70%
</span>
```

### 30.6 Featured Dark Card with Corner Ribbon
Used to anchor the most important moment in a section — Razón clave, Sin costo extra, Sector estratégico, Objetivo, etc. Always inverts the card surface to `bg-slate-900 text-white` and adds an absolutely-positioned ribbon in the top-right.

```html
<div class="bg-slate-900 text-white rounded-md border border-slate-800 p-6 md:p-8 lg:col-span-3 relative overflow-hidden">
    <!-- Corner ribbon (accent-orange = featured, brand-blue = informational) -->
    <span class="absolute top-6 right-6 inline-flex items-center gap-1.5 bg-accent-500/20 text-accent-300 text-base font-bold px-3 py-1 rounded-md border border-accent-500/30">
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M13 10V3L4 14h7v7l9-11h-7z"/>
        </svg>
        Razón clave
    </span>
    <!-- Optional watermark number top-right behind the ribbon -->
    <span class="absolute top-4 right-6 text-5xl md:text-6xl lg:text-7xl font-bold text-slate-700/50 leading-none select-none pointer-events-none">07</span>

    <div class="relative z-10">
        <!-- w-14 icon container with accent-500/20 backdrop -->
        <div class="w-14 h-14 bg-accent-500/20 rounded-xl flex items-center justify-center flex-shrink-0 border border-accent-500/30 shadow-sm mb-5">…</div>

        <h3 class="text-2xl md:text-3xl font-bold text-white mb-3 leading-snug">Headline</h3>
        <p class="text-base md:text-lg text-slate-300 leading-relaxed mb-6 max-w-3xl">…</p>

        <!-- Optional chip grid (ocho monetisation lines, 3 partner agencies, etc.) -->
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
            <div class="flex items-center gap-2 bg-white/5 border border-white/10 rounded-md px-3 py-2.5">
                <svg class="w-4 h-4 text-accent-400 flex-shrink-0">…</svg>
                <span class="text-base text-slate-200">Chip label</span>
            </div>
        </div>
    </div>
</div>
```

### 30.7 Comparison Card (Antes / Con YoCode)
Two-column "before / after" tile pair used inside segment cards to show price savings. Slate "before" tile + green "after" tile.

```html
<div class="grid grid-cols-2 gap-2 mb-3">
    <div class="bg-slate-50 border border-slate-200 rounded-md p-3 text-center">
        <p class="text-base text-slate-500 mb-1">Antes</p>
        <p class="text-base font-bold text-slate-900">$50K MXN/año</p>
        <p class="text-base text-slate-500">25 empleados</p>
    </div>
    <div class="bg-green-50 border border-green-200 rounded-md p-3 text-center">
        <p class="text-base text-green-700 mb-1">Con YoCode</p>
        <p class="text-base font-bold text-slate-900">$80-150K MXN</p>
        <p class="text-base text-green-700">ilimitados</p>
    </div>
</div>
```

### 30.8 Three-Tier Pricing Cards (Index pricing-card style applied to franchise)
Used on `/franquicia/` for Starter / Profesional / Empresarial tiers. Mirrors the index page's single pricing card frame (§7.5) but adapted to three tiers with a featured middle and an inverted dark variant on the right.

**Standard tier (left):** `bg-white rounded-3xl shadow-xl border border-slate-200 p-7 md:p-8 flex flex-col`. Center-aligned. CTA: `bg-slate-900 hover:bg-slate-800 rounded-xl py-4 font-bold text-lg md:text-xl shadow-lg hover:scale-[1.02]`.

**Featured tier (center, MÁS SOLICITADO):** `bg-white rounded-3xl shadow-2xl border-2 border-brand-500 p-7 md:p-8 flex flex-col`. Top-right corner ribbon `absolute top-0 right-0 bg-accent-500 text-white text-base font-bold px-4 py-1 rounded-bl-xl` reading "MÁS SOLICITADO". CTA uses the §6.1 Primary Accent Gradient with `pulse-glow` class.

**Inverted dark tier (right):** `bg-slate-900 text-white rounded-3xl shadow-xl border border-slate-800 p-7 md:p-8 flex flex-col`. Big price in white. Green checkmark circles use `bg-green-500/20 border-green-500/30`. CTA: `bg-white text-slate-900 hover:bg-slate-100 rounded-xl py-4 font-bold text-lg md:text-xl shadow-lg hover:scale-[1.02]`.

All three tiers contain:
- "Nivel X" eyebrow + H3 + description
- Green margin pill (`~92%`/`~95%`/`~96% margen bruto`)
- Big price `text-5xl md:text-6xl font-bold whitespace-nowrap`
- Secondary line: "+ $X USD/mes de licencia"
- Feature list with `w-6 h-6 bg-green-100 rounded-full` checkmark circles (or dark variant `bg-green-500/20 border border-green-500/30`)
- Full-width CTA at the bottom

Container: `grid grid-cols-1 lg:grid-cols-3 gap-6 md:gap-8 mt-12 max-w-6xl mx-auto`.

### 30.9 Process Step Card (Cómo adquirir)
Used in the 4-step "Cómo adquirir la franquicia" timeline. Light card with icon + day/week eyebrow + H3 + short description + tertiary CTA link.

```html
<li class="bg-slate-50 rounded-md border border-slate-200 p-6 md:p-7">
    <div class="flex items-center gap-3 mb-3">
        <div class="w-12 h-12 bg-brand-100 rounded-xl flex items-center justify-center flex-shrink-0">
            <svg class="w-6 h-6 text-brand-700" fill="none" stroke="currentColor" viewBox="0 0 24 24">…</svg>
        </div>
        <p class="text-base font-bold tracking-wider uppercase text-slate-500">Paso 01 · Día 1-3</p>
    </div>
    <h3 class="text-xl md:text-2xl font-bold text-slate-900 mb-2">Step title</h3>
    <p class="text-base md:text-lg text-slate-600 leading-relaxed mb-4">Step description.</p>
    <a href="mailto:..." class="group inline-flex items-center gap-2 text-brand-700 hover:text-brand-800 font-semibold text-base">
        CTA label
        <svg class="w-4 h-4 group-hover:translate-x-1 transition-transform" …>…</svg>
    </a>
</li>
```

Container: `<ol class="grid grid-cols-1 md:grid-cols-2 gap-6 mt-12">`.

### 30.10 Light B2B CTA Banner (cross-page banner)
Used on `/` to direct B2B visitors to `/franquicia/`. Light section, brand-blue icon container, brand-blue gradient-text accent on the headline, blue solid CTA.

```html
<section id="franquicia" class="bg-slate-50 border-y border-slate-200">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12 md:py-16">
        <div class="flex flex-col lg:flex-row items-start lg:items-center justify-between gap-6 lg:gap-8">
            <div class="flex items-start gap-4 lg:gap-5 max-w-3xl">
                <div class="hidden sm:flex w-14 h-14 lg:w-16 lg:h-16 bg-brand-100 rounded-xl items-center justify-center flex-shrink-0 shadow-sm">…</div>
                <div>
                    <span class="inline-flex items-center gap-2 bg-brand-100 text-brand-700 text-base font-bold px-4 py-1.5 rounded-full mb-3 border border-brand-200">
                        <span class="w-2 h-2 bg-green-400 rounded-full animate-pulse"></span>
                        Para empresas y socios
                    </span>
                    <h2 class="text-2xl md:text-3xl lg:text-4xl font-bold text-slate-900 leading-tight mb-4">
                        Headline with
                        <span class="bg-gradient-to-r from-brand-500 to-brand-700 bg-clip-text text-transparent">brand gradient</span>
                    </h2>
                    <p class="text-lg md:text-xl text-slate-600 leading-relaxed mb-5">…</p>
                    <!-- Optional 3-4 feature chip row -->
                    <div class="flex flex-wrap items-center gap-2">
                        <span class="inline-flex items-center gap-1.5 bg-white text-slate-700 text-base font-semibold px-3 py-1.5 rounded-full border border-slate-200 shadow-sm">
                            <svg class="w-4 h-4 text-green-600 flex-shrink-0">…</svg>
                            Tu marca
                        </span>
                    </div>
                </div>
            </div>
            <a href="…" class="group inline-flex items-center justify-center gap-2 bg-brand-600 hover:bg-brand-700 text-white font-bold text-base md:text-lg px-7 py-4 rounded-xl transition-all shadow-lg shadow-brand-600/30 hover:shadow-xl hover:shadow-brand-600/40 hover:scale-105 flex-shrink-0 w-full sm:w-auto">…</a>
        </div>
    </div>
</section>
```

---

## 31. New Button Patterns

### 31.1 Accent Pill Navigation Button (Volver al inicio)
Round-pill primary CTA used as the back-link on standalone public pages (FAQ, Franquicia). Uses the §6.1 accent gradient + `rounded-full` instead of `rounded-xl`. Includes a `group-hover:-translate-x-1` arrow micro-interaction on the leading-arrow variant.

```html
<a href="…" class="group inline-flex items-center gap-2 bg-gradient-to-r from-accent-500 to-accent-600 hover:from-accent-600 hover:to-accent-700 text-white px-5 py-2.5 rounded-full font-semibold text-base md:text-lg mb-8 transition-all shadow-lg shadow-accent-500/30 hover:shadow-accent-500/40 hover:scale-105">
    <svg class="w-5 h-5 group-hover:-translate-x-1 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M15 19l-7-7 7-7"/>
    </svg>
    Volver al inicio
</a>
```

Sizing variants:
- **Compact (in hero context):** `px-5 py-2.5 text-base md:text-lg` — subordinate to nearby H1.
- **Standalone footer link:** `px-6 py-3 text-base md:text-lg` — stands as the page's final CTA.

### 31.2 No-Gradient Variant (Institutional / B2B context)
For sales pages targeting decision-makers (the franchise sales site), the §6.1 gradient is replaced with a solid accent fill:

```html
<a href="…" class="inline-flex items-center justify-center gap-2 bg-accent-500 hover:bg-accent-600 text-white font-semibold text-base md:text-lg px-7 py-4 rounded-md transition-colors shadow-lg shadow-accent-500/20">…</a>
```

When to use solid vs gradient:
| Context | Style |
|---------|-------|
| Consumer landing (`/`) | Gradient (§6.1) |
| FAQ / Privacy / Terms back-buttons | Gradient pill (§31.1) |
| Franchise sales page hero / contact CTA | Solid accent (§31.2) |
| Pricing card on franchise page (Empresarial) | Solid accent inside dark card |

---

## 32. Public Pages Map

This is the canonical list of public-facing pages and their template files. Use this map to know which template owns a given URL when auditing or making changes.

| URL | Template | View | Audience | Key sections |
|-----|----------|------|----------|--------------|
| `/` | `apps/landing/templates/landing/index.html` | `landing.views.IndexView` | Consumer | Hero, Pricing, Cómo funciona, Curriculum, Plataforma en crecimiento, Testimonios, Proof of concept, Franchise banner |
| `/preguntas-frecuentes/` | `apps/landing/templates/landing/faq.html` | `landing.views.FAQView` | Consumer | Hero (dark gradient), 12 accordions, contact CTA, Volver al inicio |
| `/franquicia/` | `apps/landing/templates/landing/franchise.html` | `landing.views.FranchiseView` | B2B / decision-makers | Hero (solid slate-900), El concepto (6), Personalización, Para quién es (5 segments), Paquetes (3 tiers), Complementos (7 comparison cards), Por qué funciona (7 reasons), Cómo adquirir (4 steps), Contact banner |
| `/privacidad/` | `apps/landing/templates/landing/privacy.html` | `landing.views.PrivacyView` | Legal | Hero (dark gradient), 9 LFPDPPP sections, contact, Volver al inicio |
| `/terminos/` | `apps/landing/templates/landing/terms.html` | `landing.views.TermsView` | Legal | Hero (dark gradient), terms sections |

### 32.1 Page-level visual posture rules

| Page family | Visual posture | Card border-radius | Button gradient |
|-------------|----------------|--------------------|-----------------|
| Consumer landing (`/`) | Bold, high-contrast, gradient-heavy | `rounded-2xl` cards / `rounded-3xl` pricing | §6.1 gradient |
| Standalone public (FAQ, Privacy, Terms) | Same family as landing, dark gradient hero | `rounded-2xl` | §31.1 pill gradient |
| Franchise sales (`/franquicia/`) | Institutional, solid colors, NO gradients on backgrounds, gradients only on §31.1 nav buttons | `rounded-md` cards / `rounded-3xl` pricing tiers (intentional contrast) | §31.2 solid accent |
| Authenticated app (dashboard, lessons, chat) | Functional, less marketing-style | Mix per component | Brand solid (§6.3) |

> **The franchise-page no-gradient rule**: backgrounds, headers, decoration blurs, text-clip gradients are forbidden on `/franquicia/` (per founders' instruction targeting investment-banking / corporate readers). The only gradient that survives is the §31.1 pill on the back-buttons. Section backgrounds use solid `bg-slate-900` / `bg-white` / `bg-slate-50` only.

---

## 33. Spanish Copy Conventions for Visual Components

- **Use `tú` (informal)** everywhere except inside legal pages where the institutional `usted` may be required.
- **Currency formatting:** `$1,999 MXN` for consumer prices; `$5,000 USD` for franchise tiers (no thousands abbreviations like "5K USD" inside formal pricing — only inside compact stat chips like "$50K MXN/año").
- **Date format:** "26 de abril de 2026" inside legal pages; ISO `YYYY-MM-DD` only in code/comments.
- **No em dashes** (`—`, U+2014) anywhere in user-visible content. Use `:` for list-introducers, `,` for parentheticals, `·` (interpunct) for navigational separators between pills, and `.` followed by capital letter for strong sentence breaks. This rule is enforced by the regression test `apps/landing/tests.py::test_franchise_page_has_no_em_dashes`.
- **Section labels in eyebrow pills:** Title Case ("Para empresas y socios") on light surfaces, UPPERCASE for the legacy dark-section labels (§5.1). Both styles co-exist; §30.1 is the new standard going forward.

---

## 34. Regression Test Coverage (Design-rule contracts)

The following automated tests in `apps/landing/tests.py` enforce design-rule guarantees at CI time:

| Test | What it guarantees |
|------|--------------------|
| `test_all_landing_url_names_reverse` | Every named URL in §32 resolves via `reverse()`. |
| `test_index_renders_without_template_reverse_error` | The franchise-banner section on `/` (§30.10) renders without `NoReverseMatch` — covers any template that uses `{% url 'landing:franchise' %}`. |
| `test_franchise_page_loads` | `/franquicia/` returns 200 with the right template + key copy ("Para empresas y socios"). |
| `test_faq_page_loads` | `/preguntas-frecuentes/` returns 200 with the right template. |
| `test_base_template_footer_franchise_link_reverses` | The site-wide footer link to `/franquicia/` (in `templates/base.html` Recursos column) reverses on every page that extends base. |
| `test_no_unrendered_template_syntax_leaks` | No `{#`, `#}`, `{% `, `{{ ` literal tokens render to user-visible HTML on any of the 5 public pages. Catches the Jinja2 multi-line `{# ... #}` comment leak that broke the franchise hero in April 2026. |
| `test_franchise_page_has_no_em_dashes` | Zero em-dash characters render in `/franquicia/` HTML (per §33 Spanish-copy rule). |

> **Adding new design-rule contracts:** if a future audit identifies a new pattern that should never break (e.g., "every section header must have a brand-100 pill"), add the corresponding test to `apps/landing/tests.py::PublicPageURLReverseTest` so it's enforced at every CI run.

---

## 35. Quick Reference: Pattern → Section Map

When auditing or building, use this index to jump to the right pattern:

| If you need… | Go to |
|--------------|-------|
| Section header (light, with icon) | §30.1 |
| Section header (legacy uppercase eyebrow) | §5.1 |
| Stat metric badge inside a card | §30.2 |
| Audience tag pill (per-segment color) | §30.3 |
| Decorative big number on a card | §30.4 |
| Discount / -XX% savings flag | §30.5 |
| Card to anchor the most important moment in a section | §30.6 |
| Before/after price comparison | §30.7 |
| Three-tier pricing | §30.8 |
| Process timeline step | §30.9 |
| B2B cross-page CTA banner | §30.10 |
| Back-to-home pill button | §31.1 |
| Solid accent CTA (no gradient) | §31.2 |
| Heroicons v2 path for any common semantic | §29.1 |
| Glass inset highlight on gradient icon containers | §13.5 |
| Hover delight on stat-card / feature-card icons | §12.13 |
| Reusable star rating (filled or empty) | §11.2 → §36.1 |
| `<symbol>` + `<use>` reuse rule (any path used 3+ times) | §36 |
| URL → template owner | §32 |
| Test that protects this pattern | §34 |

---

## 36. Reusable SVG Symbols (`<symbol>` + `<use>`)

**The rule:** any time the same SVG path appears **3 or more times** on the same page, define it once as a `<symbol>` at the top of `{% block content %}` and reference it everywhere via `<use href="#…"/>`. Inlining the same `<path d="...">` repeatedly is a documentation violation.

**Why this matters:** the testimonial section formerly inlined the same 5-pointed-star path 60 times — a single 700-character path duplicated across 12 testimonial cards × 5 stars each. Consolidating it into one `<symbol>` saved ~17 KB of HTML per page render and removed a major source of copy-paste drift (every star was its own potential typo). v2.1 of this design system makes the consolidated pattern the canonical approach.

### 36.1 `icon-star-filled` — testimonial 5-star rows
The single source of truth for the filled star glyph used in §11.2 Star Rating. Define **once** at the top of the `{% block content %}` of any template that renders ratings:

```html
<!-- Reusable SVG symbol: filled star (used by testimonial 5-star rows).
     Defined once; referenced via <use href="#icon-star-filled"/>. -->
<svg width="0" height="0" style="position:absolute" aria-hidden="true">
    <symbol id="icon-star-filled" viewBox="0 0 20 20">
        <path fill="currentColor" d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z"/>
    </symbol>
</svg>
```

Reference (5x for a full row, 4x + 1x empty for partial — see §11.2):
```html
<svg class="w-5 h-5 text-amber-400" aria-hidden="true"><use href="#icon-star-filled"/></svg>
```

**Rules:**
- The `<svg>` wrapper that holds the `<symbol>` is hidden via `width="0" height="0" style="position:absolute"`. **Do not** use `display:none` — Safari/Firefox stop rendering descendants of `display:none` containers, including inside `<use>`.
- The `viewBox` on the `<symbol>` is `0 0 20 20` (matches the original path's coordinate system). The `viewBox` on each `<use>` wrapper is implicit because the `<svg>` inherits sizing from `class="w-5 h-5"`. Do not redeclare `viewBox` on the consumer `<svg>`.
- `fill="currentColor"` on the `<path>` inside the symbol — the consumer sets the actual color via Tailwind's `text-{color}-{shade}` class.
- Always include `aria-hidden="true"` on the consumer `<svg>` (the surrounding text carries the meaning).
- The single inline path can stay — only the **consumers** are deduplicated. Do NOT also define the symbol via JS; SSR-only.

### 36.2 When to add another symbol
Three concrete triggers for adding a new `<symbol>` definition:

1. **Frequency:** the same path is about to appear `≥ 3` times on a single page.
2. **Cross-template reuse:** the same path is already inlined on `≥ 2` separate templates and you're about to add a third.
3. **Animation reuse:** an SVG with a class like `draw-check` is about to be referenced in two different cards (you'd want one canonical animated source).

If only one of these is true, leave the path inline. The `<symbol>` overhead (definition + `<use>` markup) is only worth it past the threshold.

### 36.3 Naming
- Prefix all reusable symbol IDs with `icon-` (e.g., `icon-star-filled`, `icon-star-empty`, `icon-check-circle-big`).
- Use kebab-case, semantic-first naming. The ID names a concept, never a color or size — colors come from `text-{color}` on the consumer, sizes come from `w-{n} h-{n}`.

### 36.4 Anti-patterns
- ❌ Inlining the same path 5+ times in a row — use `<use>`.
- ❌ Loading symbols from an external sprite file (`/static/sprite.svg#icon-star`) — Django + PythonAnywhere serving doesn't add value here, the inline `<symbol>` is already cached with the page.
- ❌ Wrapping the symbol container in `display:none` — see §36.1 rules. Use `width="0" height="0" style="position:absolute"` instead.
- ❌ Redeclaring `viewBox` on the consumer `<svg>` — inherits from the symbol.
- ❌ Hard-coding `fill="#fbbf24"` on the symbol path — always use `fill="currentColor"` so consumers can recolor via Tailwind.

### 36.5 Future symbols to consider
When the audit cadence allows, the following inline icons currently appear `≥ 3` times on the landing page and would benefit from symbol consolidation:

| Candidate path | Current call sites | Consolidation savings |
|----------------|--------------------|--|
| Tiny green checkmark in trust-badge row (`M5 13l4 4L19 7`) | ~8x in hero + curriculum CTA | ~1 KB |
| Pricing-card list checkmark (`w-4 h-4 text-green-600` inside `bg-green-100` circle) | 4x in pricing card + 4x in franchise pills | ~600 bytes |
| Lock icon in "Pago seguro con Stripe" (`M12 15v2m-6 4h12...`) | 3x (pricing, B2B card, footer) | ~500 bytes |

These are deferred until a separate audit ticket — the per-icon savings are modest individually. Star consolidation (§36.1) was prioritized because it alone was ~17 KB.
