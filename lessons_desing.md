# YoCode — Lesson HTML Design Rules

**Last updated:** 2026-05-02
**Companion to:** `seed_lessons.py`, `design_rules.md`, `lessons_details.md`, `PRD_YoCode.md`
**Audience:** the engineer (or Claude Code) writing or refreshing lesson HTML.
**Purpose:** the **single source of truth for what lesson markup must look like**. Use this file to audit `seed_lessons.py` whenever a lesson is added, refreshed or reviewed. Every rule below is testable: open a lesson, run through the checklist, fix what doesn't match.

This document does **not** override `design_rules.md` — it specializes it for the lesson-content track. Whenever something is unspecified here, fall back to `design_rules.md`.

---

## 1. Lesson anatomy (mandatory order)

Every lesson HTML body (the value of `'content'` in the `seed_lessons.py` dict) must contain these blocks in this order. Skipping a block is a design violation.

```
<div class="prose prose-slate max-w-none">
    1. HERO              — colored gradient panel, lesson identity + estimated time.
    2. WHAT YOU'LL LEARN — a "checklist of outcomes" card. Optional on extras shorter
                            than 25 minutes; mandatory for course lessons (1-10).
    3. STEPS             — N numbered cards. Each step has a number badge + heading +
                            paragraph + optional code block / tip / warning.
    4. TIP / WARNING     — at least one yellow/amber callout per lesson with a hidden
                            constraint, common pitfall, or pro-tip.
    5. TAKEAWAY          — colored gradient panel that closes the lesson with the
                            "what you actually learned today" message.
</div>
```

The outer `<div class="prose prose-slate max-w-none">` is required so the Tailwind Typography plugin styles the inline content correctly. **Do not nest a second `prose` wrapper inside.**

---

## 2. Hero gradient color contract

The hero gradient encodes the **track membership** at a glance. Do not pick a color outside this table:

| Track | Lesson numbers | Hero gradient | Eyebrow text |
|-------|----------------|---------------|--------------|
| Fundamentos (course) | 1–5 | `from-brand-600 via-brand-700 to-indigo-800` | `Lección N de 15 · Fundamentos` |
| Proyectos reales (course) | 6–10 | `from-accent-500 via-accent-600 to-orange-700` | `Lección N de 15 · Proyectos reales` |
| **Trabajo profesional** (operational) | **11, 21** (defined in `views.py::OPERATIONAL_LESSON_NUMBERS`) | `from-indigo-600 via-blue-700 to-cyan-700` | `Trabajo profesional · {Seguridad / Control de versiones}` |
| Herramientas reales — vida diaria | extras (cluster A) | `from-purple-600 via-purple-700 to-fuchsia-700` | `Herramientas reales · Vida diaria` |
| Herramientas reales — trabajo y oficina | extras (cluster B) | `from-purple-600 via-purple-700 to-fuchsia-700` | `Herramientas reales · Trabajo y oficina` |
| Herramientas reales — eventos | extras (cluster C) | `from-pink-600 via-rose-700 to-fuchsia-700` | `Herramientas reales · Eventos` |
| Herramientas reales — pequeños negocios | extras (cluster D) | `from-emerald-600 via-green-700 to-teal-700` | `Herramientas reales · Pequeños negocios` |
| Herramientas reales — datos y finanzas | extras (cluster E) | `from-cyan-600 via-blue-700 to-indigo-700` | `Herramientas reales · Datos y finanzas` |
| Herramientas reales — texto y comunicación | extras (cluster F) | `from-amber-600 via-orange-700 to-red-700` | `Herramientas reales · Texto y comunicación` |

**Trabajo profesional track (v3.00):** sits between the 10-lesson certificate course and the open-ended "Herramientas reales" extras. It currently contains lesson 11 (Seguridad) and lesson 21 (Git/GitHub). Members are declared centrally in `apps/content/views.py::OPERATIONAL_LESSON_NUMBERS`. The track has its own dashboard section (eyebrow "El siguiente paso", indigo accent) rendered between the course grid and the extras grid. Track-light shade for body text: `indigo-100`/`indigo-200`/`indigo-300`.

### 2.1 Hero markup (canonical)

```html
<div class="bg-gradient-to-br {{GRADIENT}} text-white rounded-2xl p-5 md:p-8 mb-8 shadow-xl relative overflow-hidden">
    <div aria-hidden="true" class="absolute inset-0 opacity-10">
        <div class="absolute top-4 right-4 w-32 h-32 border border-white/30 rounded-full"></div>
        <div class="absolute bottom-4 left-4 w-20 h-20 border border-white/20 rounded-full"></div>
    </div>
    <div class="relative">
        <div class="flex items-center gap-3 mb-4">
            <div class="icon-glass w-10 h-10 md:w-12 md:h-12 bg-white/20 rounded-xl flex items-center justify-center backdrop-blur-sm">
                <svg class="w-5 h-5 md:w-7 md:h-7 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="..."/>
                </svg>
            </div>
            <div>
                <span class="text-{{TRACK-LIGHT}}-200 text-base font-medium uppercase tracking-wider">{{EYEBROW}}</span>
                <span class="hidden md:inline text-{{TRACK-LIGHT}}-300 text-base ml-2">· {{CLUSTER}}</span>
            </div>
        </div>
        <h2 class="text-2xl md:text-3xl lg:text-4xl font-bold mb-3 leading-tight">{{Lesson Title}}</h2>
        <p class="text-{{TRACK-LIGHT}}-100 text-base md:text-lg leading-relaxed max-w-2xl">{{One-line teaser}}</p>
        <div class="mt-4 inline-flex items-center gap-2 bg-white/15 backdrop-blur-sm rounded-lg px-3 py-1.5">
            <svg class="w-4 h-4 text-{{TRACK-LIGHT}}-200" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"/>
            </svg>
            <span class="text-{{TRACK-LIGHT}}-100 text-base font-medium">Tiempo estimado: {{N}} minutos</span>
        </div>
    </div>
</div>
```

`{{TRACK-LIGHT}}` is the corresponding light-shade token (`brand-200`, `accent-200`, `purple-200`, `pink-200`, etc.) for the eyebrow + body text. Always pair the gradient and the light-shade so the hero feels unified.

### 2.2 Hero icon

Picked from `design_rules.md` §29.1 by lesson semantic. Common choices:

| Lesson topic | Heroicons v2 path concept |
|--------------|---------------------------|
| Anything about programming or "first script" | `code-bracket-square` or `command-line` |
| Excel / spreadsheets | `table-cells` |
| PDF / reports | `document-text` or `document-chart-bar` |
| Charts / dashboards | `chart-bar-square` |
| Web scraping / data collection | `globe-alt` |
| WhatsApp / messaging | `chat-bubble-left-right` |
| Email | `envelope` |
| Calendar / planning | `calendar-days` |
| Shopping / lists | `shopping-cart` |
| Family / hearts | `heart` |
| Document editor | `pencil-square` |
| Cards / invitations | `gift` or `sparkles` |
| Money / finances | `currency-dollar` |
| AI / sparkles | `sparkles` |

Always white-on-gradient inside `icon-glass`.

---

## 3. "What you'll learn" outcome list (block 2)

```html
<div class="bg-white rounded-2xl shadow-lg border border-slate-200 p-5 md:p-7 mb-8">
    <div class="flex items-center gap-3 mb-5">
        <span class="inline-flex items-center gap-2 bg-brand-100 text-brand-700 text-base font-bold px-4 py-1.5 rounded-full border border-brand-200">
            <svg class="w-4 h-4 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"/>
            </svg>
            Lo que vas a tener al final
        </span>
    </div>
    <ul class="space-y-3 text-slate-700">
        <li class="flex items-start gap-3">
            <span class="icon-glass w-6 h-6 rounded-full bg-gradient-to-br from-green-500 to-green-600 flex items-center justify-center flex-shrink-0 mt-0.5">
                <svg class="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M5 13l4 4L19 7"/>
                </svg>
            </span>
            <span>{{Concrete outcome — what the user will walk away with}}</span>
        </li>
        <!-- Repeat 2–4 times. Each item is one tangible artifact or skill. -->
    </ul>
</div>
```

Rules:
- 2 to 4 items max. More than 4 dilutes the "what you'll have" promise.
- Each item is **one concrete artifact or skill** ("un PDF profesional listo para mandar"), never a vague learning ("entender Python"). The lesson promises tangibles.
- The check-circle icon uses `stroke-width="2.5"` because it's a `w-4 h-4` chip checkmark — the §29.2 exception applies.

---

## 4. Step cards (block 3)

Steps are the spine of the lesson. Use one card per step. Number them `1`, `2`, `3`… in the badge.

```html
<div class="bg-white rounded-2xl shadow-lg border border-slate-200 p-5 md:p-7 mb-6">
    <div class="flex items-start gap-4 mb-4">
        <div class="icon-glass w-12 h-12 rounded-xl bg-gradient-to-br from-brand-500 to-brand-600 flex items-center justify-center flex-shrink-0 shadow-lg shadow-brand-500/30">
            <span class="text-white font-bold text-lg">{{N}}</span>
        </div>
        <div>
            <h3 class="text-xl md:text-2xl font-bold text-slate-900 mb-1">{{Step heading — verb phrase}}</h3>
            <p class="text-slate-600 text-base md:text-lg">{{One-sentence why}}</p>
        </div>
    </div>
    {{Step body: paragraph(s), code block, or callout — see §5}}
</div>
```

Rules:
- Step heading is a **verb phrase** ("Pega este prompt y ajústalo a tu familia"), never a noun phrase. The user is doing things.
- The step badge uses the **track gradient** (brand for fundamentos, accent for proyectos reales, purple/pink/etc. for extras). Match the hero color so the lesson feels cohesive.
- Number badge size: `w-12 h-12 rounded-xl`. Always `icon-glass` + `shadow-lg shadow-{{color}}-500/30`.
- The body text should be `text-slate-600 text-base md:text-lg`. Steps that need more detail get a sub-block (code, list, callout) inside the card.
- Step content (everything after the heading paragraph) goes inside the same card, indented `ml-0 md:ml-16` so it visually nests under the heading on desktop.

---

## 5. Code blocks, callouts, and the "prompt" pattern

### 5.1 Prompt blocks (the most common pattern in extras)

Lessons in the "Herramientas reales" track teach users to write reusable prompts. Use this exact markup:

```html
<div class="bg-slate-900 rounded-xl overflow-hidden ml-0 md:ml-16">
    <div class="px-4 py-2 bg-slate-800 text-slate-300 text-base font-mono">PROMPT</div>
    <pre class="p-4 overflow-x-auto"><code class="text-green-400 font-mono text-base leading-relaxed">{{Prompt body — multi-line, plain text}}</code></pre>
</div>
```

Rules:
- Header bar is `bg-slate-800` with the label `PROMPT` (or `CÓDIGO`, `EJEMPLO`, etc.).
- Code text is `text-green-400` for prompts, `text-slate-100` for actual code, `text-amber-300` for terminal commands.
- Always wrap in `<pre>` + `<code>` so newlines are preserved.

### 5.2 Code blocks (Python, JS, etc.)

```html
<div class="bg-slate-900 rounded-xl overflow-hidden ml-0 md:ml-16">
    <div class="px-4 py-2 bg-slate-800 text-slate-300 text-base font-mono">PYTHON</div>
    <pre class="p-4 overflow-x-auto"><code class="text-slate-100 font-mono text-base leading-relaxed">{{Code}}</code></pre>
</div>
```

Use `text-slate-100` for the body. For inline syntax highlighting hints (e.g., comments), wrap `<span class="text-slate-500"># comment</span>`.

### 5.3 Tip callout (yellow/amber)

For "did you know", pro-tips, or shortcuts:

```html
<div class="bg-amber-50 border border-amber-200 rounded-xl p-4 ml-0 md:ml-16">
    <p class="text-amber-900 text-base md:text-lg leading-relaxed">
        <strong>Tip:</strong> {{The tip}}
    </p>
</div>
```

### 5.4 Warning callout (red)

For things the user could break (deleting files, rate limits, account suspension):

```html
<div class="bg-red-50 border border-red-200 rounded-xl p-4 ml-0 md:ml-16">
    <p class="text-red-900 text-base md:text-lg leading-relaxed">
        <strong>Cuidado:</strong> {{The risk}}
    </p>
</div>
```

### 5.5 Success callout (green)

For "what you should see now" / "you're done with this section":

```html
<div class="bg-green-50 border border-green-200 rounded-xl p-4 ml-0 md:ml-16">
    <p class="text-green-900 text-base md:text-lg leading-relaxed">
        <strong>{{Truco extra}} or {{Listo}}:</strong> {{The reinforcement}}
    </p>
</div>
```

### 5.6 Info callout (blue, used sparingly)

For reference info that isn't a tip or warning (e.g., "the AI's free tier handles ~20 prompts/day"):

```html
<div class="bg-blue-50 border border-blue-200 rounded-xl p-4 ml-0 md:ml-16">
    <p class="text-blue-900 text-base md:text-lg leading-relaxed">
        <strong>Nota:</strong> {{The info}}
    </p>
</div>
```

---

## 6. Takeaway block (block 5)

The closer of every lesson. Mirrors the hero color but bolder. **Mandatory.**

```html
<div class="bg-gradient-to-br {{GRADIENT}} text-white rounded-2xl p-5 md:p-8 shadow-xl">
    <h3 class="text-xl md:text-2xl font-bold mb-3">Lo que aprendiste hoy</h3>
    <p class="text-{{TRACK-LIGHT}}-100 text-base md:text-lg leading-relaxed">
        {{The "real" lesson — what changed in the user's life beyond the artifact}}
    </p>
    <!-- Optional second paragraph linking to the next lesson -->
</div>
```

Rules:
- The takeaway names the **transferable skill**, not the artifact. After "Lista del super inteligente" the takeaway isn't "you got a list" — it's "you learned to give the AI three things: contexto, datos, formato de salida".
- 1–2 paragraphs max. If you wrote 3, the lesson is too long.
- Optional pointer to the next lesson if it builds on this one.

---

## 7. Universal lesson-HTML rules (audit checklist)

Run through this list when reviewing a lesson. Every item is a **violation** if it fails.

### 7.1 Stroke-width compliance (per `design_rules.md` §29.2)
- [ ] All outline icons use `stroke-width="1.5"` for sizes ≥ 16px.
- [ ] Tiny check icons (`w-3.5 h-3.5` chip checks) may use `stroke-width="2.5"`.
- [ ] Tiny check icons (`w-3 h-3` inside `w-5 h-5` green circle) may use `stroke-width="3"`.
- [ ] **Zero `stroke-width="2"` anywhere.** This was the v2.74-v2.81 audit; do not regress.

### 7.2 Heroicons v2 path source
- [ ] Every outline icon path comes from the §29.1 table in `design_rules.md`.
- [ ] No Lucide icons. No Feather icons. No mixed icon libraries inside one lesson.
- [ ] `viewBox="0 0 24 24"` always.

### 7.3 Saturated gradient containers
- [ ] Every `bg-gradient-to-br from-{{color}}-500 to-{{color}}-600` icon container has `class="icon-glass …"` per §13.5.
- [ ] Light-tinted containers (`bg-amber-100`, `bg-green-100`, etc.) **do not** get `icon-glass`.

### 7.4 Accessibility
- [ ] Every `<svg>` whose meaning is conveyed by adjacent text has `aria-hidden="true"`.
- [ ] Decorative gradient blur orbs are wrapped in `<div aria-hidden="true">`.

### 7.5 Tone (Spanish, Mexico, informal)
- [ ] Uses `tú`, never `usted`.
- [ ] No technical jargon without a one-sentence definition the first time it appears. Forbidden vocabulary unless explicitly defined in-lesson: `API`, `JSON`, `regex`, `RAG`, `embeddings`, `agents`, `MCP`, `webhook`, `endpoint`, `payload`.
- [ ] No em-dashes (`—`, U+2014). Use `:`, `,`, or `·` per `design_rules.md` §33. Enforced by `apps/landing/tests.py::test_franchise_page_has_no_em_dashes` for the franchise page; lessons are not auto-tested but should follow the same rule for site consistency.

### 7.6 Length
- [ ] Hero says "Tiempo estimado: N minutos" with `N ∈ [25, 50]`.
- [ ] Total step count is 3 to 6. Fewer than 3 = the lesson is a tip, not a lesson. More than 6 = split it.
- [ ] No single step card exceeds ~150 lines of HTML. If one step needs more, it deserves its own lesson.

### 7.7 No external dependencies
- [ ] No external images (no `<img src="https://…">`). Photos in lessons should be CSS or none.
- [ ] No `<link>` to external stylesheets. Tailwind via CDN already loaded by `base.html`.
- [ ] No `<script>` tags to external CDNs. Lessons are static content.
- [ ] Tools mentioned in the lesson are limited to: ChatGPT / Claude / Gemini, VS Code, Excel / Google Sheets, Word / Google Docs, WhatsApp, Netlify Drop, Squoosh, Python (with `openpyxl`, `reportlab`, `requests`, Streamlit only).

### 7.8 Mobile responsiveness
- [ ] Hero, step cards, code blocks, callouts all use `p-5 md:p-7` (or equivalent) — no fixed huge padding that breaks on phones.
- [ ] Code blocks have `overflow-x-auto` so long lines scroll instead of breaking the layout.
- [ ] Step icon + heading row uses `flex items-start gap-4` — never `gap-2` (too tight on phone).
- [ ] Indented sub-blocks use `ml-0 md:ml-16` so they're full-width on mobile and indented under the step number on desktop.

### 7.9 Database integrity
- [ ] `'lesson_type'` is one of `('foundation', 'practical')`. Any other value will fail ModelForm validation in the admin (per v2.90 fix).
- [ ] `'duration'` is an integer ∈ [25, 50] minutes (matches §7.6).
- [ ] `'number'` is unique. Numbers 1–10 are reserved for the certificate-bearing course. Numbers 11+ are extras.
- [ ] `'status'` is `'draft'` for new unreviewed lessons, `'published'` once approved.
- [ ] `'ai_context'` is non-empty (used by the YoCode AI assistant for tutoring). Should summarize the topic in 2–3 sentences.

---

## 8. Color palette by lesson cluster (extras only)

Extras live in the §29.1 color vocabulary but per-cluster, so the dashboard's "Herramientas reales" section reads as a coherent set:

| Cluster | Primary color | Hero gradient | Pill / accent color |
|---------|---------------|---------------|---------------------|
| A — Vida diaria | `purple` | `from-purple-600 via-purple-700 to-fuchsia-700` | `purple-100 / purple-700` |
| B — Trabajo y oficina | `purple` (same) | `from-purple-600 via-purple-700 to-fuchsia-700` | `purple-100 / purple-700` |
| C — Eventos | `pink` | `from-pink-600 via-rose-700 to-fuchsia-700` | `pink-100 / pink-700` |
| D — Pequeños negocios | `emerald` | `from-emerald-600 via-green-700 to-teal-700` | `emerald-100 / emerald-700` |
| E — Datos y finanzas | `cyan` / `blue` | `from-cyan-600 via-blue-700 to-indigo-700` | `cyan-100 / cyan-700` |
| F — Texto y comunicación | `amber` / `orange` | `from-amber-600 via-orange-700 to-red-700` | `amber-100 / amber-700` |

The dashboard's `extra_lessons` section uses purple-by-default (per `dashboard.html`) since most extras live in clusters A or B. Lessons in clusters C–F still use the full purple wrapper on the dashboard but get their cluster gradient inside the lesson hero. This is intentional — the dashboard tells you "this is an extra," the lesson hero tells you "this extra belongs to this theme."

---

## 9. Audit workflow

When reviewing a lesson (yours or someone else's):

1. **Open the lesson in the browser** at `/curso/leccion/<slug>/` (admin can preview drafts per v2.89).
2. **Open `seed_lessons.py`** at the lesson's dict.
3. **Run through §7's checklist** top to bottom. Note every violation.
4. **Verify §1 anatomy** is in the right order and complete.
5. **Verify §2 hero gradient** matches the lesson's track.
6. **Verify §6 takeaway** names a transferable skill, not just the artifact.
7. **Mobile check:** open DevTools, toggle responsive mode, set width to 375px. The hero must not overflow; code blocks must scroll horizontally; step icons must not push the heading off-screen.
8. **Record findings** in a follow-up commit with version bump (e.g., "v2.X — Lesson N refresh per `lessons_desing.md`").

---

## 10. Adding a new lesson (workflow)

1. Pick a topic from `lessons_details.md` §3 backlog.
2. Copy a similar existing lesson dict in `seed_lessons.py` as a starting point (e.g., copy lesson 16 if you're writing another vida-diaria lesson).
3. Replace the content body following §1's anatomy.
4. Set `'status': 'draft'` so it's invisible to paid users until approved.
5. Run `python manage.py seed_lessons`.
6. Open `/administracion/lecciones/` → click "Ver" on the new lesson → review with this document open.
7. Iterate until §7's checklist is clean.
8. In the admin edit form, flip Estado to "Publicado" → save.
9. Verify the lesson appears on the public dashboard's "Herramientas reales" section.
10. Bump `PRD_YoCode.md` version with a changelog line.

---

## 11. Known deviations to fix (audit backlog)

These existing lessons have at least one violation against this document. Listed in priority order. Refresh one per release.

| Lesson | Issue | Recommended action |
|--------|-------|--------------------|
| 1 — Introducción a los Asistentes de IA | Model names are stale (mentions GPT-4, not GPT-5) | Refresh model names quarterly. |
| 2 — Configurar Entorno de Programación | Mac/Win install paths are mixed in the same blocks | Split into clearly-labeled parallel tracks. |
| 3 — Tu Primer Script con IA | Example is a CSV parser; landing page promises "magic" | Replace with file-renaming / Downloads cleanup. |
| 4 — Entendiendo el Código | Theory-heavy first half | Cut theory ~30%, add "encuentra el bug" exercises. |
| 5 — Depuración con IA | Lacks a concise "prompt patterns" sub-section | Add a sub-section with 4–6 templated debugging prompts. |
| 6 — Automatización de Excel | Dataset is a fictional sales report | Replace with payroll/AR/AP example for office relevance. |
| 7 — Reportes Automáticos | reportlab API exposed too rawly to non-tech users | Introduce a pre-built `report_template.py` helper file. |
| 8 — Dashboards Interactivos | Streamlit cold-start surprises Windows users | Add a 5-min "qué es Streamlit y por qué" intro. |
| 9 — Web Scraping Ético | Ethics framing is a single paragraph | Promote to a full red-warning callout panel up-front. |
| 10 — Proyecto Final | Open-ended; many students freeze | Offer 3 capstone tracks (operations / client reports / lead-gen). |

These do **not** violate the visual rules in §1–§8 (no stroke-width=2, no missing icon-glass) — those were swept clean across v2.77–v2.81. The deviations are content-level, not markup-level.
