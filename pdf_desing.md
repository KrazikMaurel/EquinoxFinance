# YoCode.mx — PDF Design Specification

**Audience:** every PDF generator in this codebase.
**Source of truth:** [apps/content/lesson_pdf.py](apps/content/lesson_pdf.py) (the lesson-guide generator that established this design across releases v3.41 through v3.47).
**Goal:** every PDF YoCode sends — lesson guides, franchise proposals, certificates, future invoices — feels like it came from the same brand. No surprise typography, no surprise colors, no em dashes anywhere.

This document is **prescriptive**. When you add a new PDF type, follow these rules. If you need to deviate, document the reason in your PR and link back to this file.

---

## 1. Library

**Use ReportLab Platypus** (`SimpleDocTemplate` + `Story` flowables) with custom canvas callbacks for the per-page chrome. ReportLab is already a dependency. Do not add WeasyPrint, FPDF, or PDFKit.

For visual elements that Tailwind/HTML would normally do with CSS (numbered chips, icon glyphs, divider dots), use `reportlab.graphics.shapes` (`Drawing`, `Circle`, `Rect`, `String`, `PolyLine`). These vector shapes scale crisply at every zoom level and don't depend on a font shipping with the right Unicode glyph. **Never rely on emoji or pictograph Unicode characters** (✓ ★ ⚠ etc.) — Helvetica's WinAnsi encoding does not include them and they render as broken boxes.

---

## 2. Page Geometry

| Property | Value | Why |
|----------|-------|-----|
| Page size | `letter` (8.5×11 in) | Matches the proposal + lesson library; standard for US/MX print and PDF viewers. |
| Margins | `leftMargin=0.75 in`, `rightMargin=0.75 in`, `topMargin=0.95 in`, `bottomMargin=0.65 in` | Top margin accounts for the 0.55 in header band + breathing room. Bottom leaves room for the footer text. |
| Content width | `letter[0] − 2 × 0.75in = 7.0 in` | Use `6.9 * inch` for outer table widths to leave a tiny inset. |
| Page orientation | Portrait | Always portrait. Certificates use landscape only because they are a singular document. |

---

## 3. Color Palette

Mirror the Tailwind tokens used across the site so the PDF reads as the same brand. Define them once at module top, never inline hex codes inside flowables.

```python
from reportlab.lib import colors

BRAND_600 = colors.HexColor('#2563eb')   # primary blue (CTAs, section chips)
BRAND_700 = colors.HexColor('#1d4ed8')
BRAND_900 = colors.HexColor('#1e3a8a')   # dark header band tint
BRAND_50  = colors.HexColor('#eff6ff')   # callout-card backgrounds
BRAND_100 = colors.HexColor('#dbeafe')
BRAND_200 = colors.HexColor('#bfdbfe')   # card borders, secondary text on dark
ACCENT_500 = colors.HexColor('#f97316')  # accent dot, "TU PRÓXIMO PASO" band
ACCENT_600 = colors.HexColor('#ea580c')  # CTA fill
ACCENT_50  = colors.HexColor('#fff7ed')  # tip-callout backgrounds
ACCENT_700 = colors.HexColor('#c2410c')  # callout-label text
PURPLE_500 = colors.HexColor('#a855f7')  # PLANTILLA-callout chip
SLATE_900 = colors.HexColor('#0f172a')   # header band, three-steps band background
SLATE_800 = colors.HexColor('#1e293b')
SLATE_700 = colors.HexColor('#334155')   # body text
SLATE_600 = colors.HexColor('#475569')   # subtitle text
SLATE_500 = colors.HexColor('#64748b')   # muted footer text
SLATE_400 = colors.HexColor('#94a3b8')   # very-muted page-number text
SLATE_300 = colors.HexColor('#cbd5e1')
SLATE_200 = colors.HexColor('#e2e8f0')   # quick-reference card border
SLATE_100 = colors.HexColor('#f1f5f9')
SLATE_50  = colors.HexColor('#f8fafc')   # quick-reference card background
GREEN_600 = colors.HexColor('#16a34a')   # checkmark-circle fill, TIP-callout
WHITE = colors.white
```

**Forbidden** colors: anything not in this palette. If you need a new tone, add it here first and document the use case.

---

## 4. Per-Page Chrome (Header + Footer)

Every PDF must use a single `_draw_header_footer(canvas, doc)` callback registered as both `onFirstPage` and `onLaterPages`. The visual contract:

### Header (top 0.55 in)
- **Band:** solid `SLATE_900` rectangle spanning the full page width, height `0.55 in`.
- **3-point underline:** solid `BRAND_600` rectangle, immediately below the band.
- **Logo (left):** `static/images/yocodemx.png`, drawn at `target_w = 110pt`, vertically centered inside the band. If the asset can't be opened, fall back to text `YoCode.mx` in `Helvetica-Bold 16` white. **Never crash on a missing asset.**
- **Tagline (right):** `Helvetica 9`, color `BRAND_100`, right-aligned, e.g.:
  - Lesson PDFs: `Guía de la lección · Material descargable`
  - Proposal PDFs: `Propuesta personalizada · Para empresas y socios`

### Footer (bottom, drawn at `y = 0.4 in`)
- **Text:** `Helvetica 8`, color `SLATE_400`, centered.
- **Content:** `{site marker}  ·  {tagline}  ·  Página {doc.page}`. The page number is required.
- Examples:
  - `yocode.mx  ·  Construye lo que sea con IA  ·  Página {N}`
  - `yocode.mx  ·  Para empresas y socios  ·  Página {N}`

**No em dashes (`—`) in the chrome.** Use `·` (middle dot) as a separator everywhere.

---

## 5. Typography

Use Helvetica family throughout (it's ReportLab's default and matches the site's Tailwind sans stack closely). Build a `_build_styles()` dict and reuse the same names across PDF types.

| Style name | Font | Size / Leading | Color | Use |
|-----------|------|---------------|-------|-----|
| `Eyebrow` | `Helvetica-Bold` | 9 / 12 | `ACCENT_600` | Section/page eyebrows ("LECCIÓN 02 · FUNDAMENTOS"). All-caps. |
| `H1` | `Helvetica-Bold` | 26 / 32 | `SLATE_900` | Document title, one per PDF. |
| `Subtitle` | `Helvetica` | 12 / 18 | `SLATE_600` | One-line summary directly under H1. |
| `H2` | `Helvetica-Bold` | 15 / 20 | `SLATE_900` | Section headers. Use with a numbered chip on the left (see §6). |
| `Body` | `Helvetica` | 10.5 / 15 | `SLATE_700` | Default paragraph text. |
| `Bullet` | `Helvetica` | 10.5 / 15 | `SLATE_700` | Inside lists; leftIndent 18. Prefix with `•&nbsp;&nbsp;` or use a drawn bullet. |
| `CalloutLabel` | `Helvetica-Bold` | 8.5 / 11 | `ACCENT_700` | All-caps label inside a callout card ("IDEA CLAVE"). |
| `CalloutBody` | `Helvetica` | 10.5 / 15 | `SLATE_800` | Body inside a callout card. |

---

## 6. Visual Elements (Required Building Blocks)

Every PDF that this codebase generates must build its body out of these reusable elements. They are all defined in [apps/content/lesson_pdf.py](apps/content/lesson_pdf.py) and may be imported directly from there.

### 6.1 Numbered Section Chip
A solid colored circle with a centered numeral, used as the visual anchor for every H2.

```python
from apps.content.lesson_pdf import _icon_numbered_circle
chip = _icon_numbered_circle(n=1, size=26, fill=BRAND_600, text_color=WHITE, font_size=13)
```

Wrap it with the section title in a 2-column Table, columns 34pt + 6.6in. See `_section_header(n, title)`.

### 6.2 Step Circle Chip
Smaller version of the section chip, used as the row indicator on numbered step lists.

```python
chip = _icon_numbered_circle(n=1, size=22, fill=BRAND_100, text_color=BRAND_700, font_size=10)
```

Lay out numbered lists as `Table([(chip, paragraph), …])` with `colWidths=[30, 6.5*inch]`.

### 6.3 Glyph Chip (Callout Icon)
A solid colored rounded square with a single-character glyph. Used as the icon next to a callout label.

```python
from apps.content.lesson_pdf import _icon_rounded_square_glyph
chip = _icon_rounded_square_glyph(glyph='i', size=22, fill=BRAND_600, text_color=WHITE, font_size=13)
```

Glyph → color mapping (lives in `_CALLOUT_ICON_MAP`, see §6.4):

| Callout label starts with… | Glyph | Color | Meaning |
|---------------------------|-------|-------|---------|
| `IDEA …` | `i` | `BRAND_600` (blue) | Concept, takeaway, idea. |
| `PLANTILLA …` | `T` | `PURPLE_500` (purple) | Copy-pasteable template. |
| `MUY IMPORTANTE …` / `IMPORTANTE …` | `!` | red-600 `#dc2626` | Critical, do-not-skip step. |
| `SI ALGO FALLA …` | `?` | amber-600 `#d97706` | Troubleshooting / help. |
| `TIP …` / `RECUERDA …` | `+` | `GREEN_600` | Helpful tip or recap. |
| (anything else) | `i` | `BRAND_600` | Default fallback. |

### 6.4 Auto-routed Callout Card
A colored card (`ACCENT_50` background, 4pt `ACCENT_500` left border) with a glyph chip + label + body. The chip and color are derived from the label automatically.

```python
from apps.content.lesson_pdf import _callout
callout = _callout(styles, 'IDEA CLAVE', 'Body text here.')
```

### 6.5 Checkmark Circle
Solid green circle with a drawn checkmark (PolyLine), no Unicode glyph dependency.

```python
from apps.content.lesson_pdf import _icon_checkmark_circle
check = _icon_checkmark_circle(size=14, fill=GREEN_600)
```

Use in objectives lists and the "Resumen visual" recap card.

### 6.6 Section Divider (`_HRule`)
A thin `BRAND_200` horizontal line with a centered `BRAND_600` dot. Place between major sections of the body so the eye has a clear visual anchor at every break.

```python
from apps.content.lesson_pdf import _HRule
story.append(_HRule(width=6.9 * inch))
```

### 6.7 Three-Steps Recap Band (Dark)
Slate-900 dark band with three centered numbered columns, recapping the platform's "Describe tu idea → La IA construye → Tú la usas" promise. Required as the second-to-last element of every PDF before the final CTA band.

```python
from apps.content.lesson_pdf import _three_steps_band
band = _three_steps_band(styles, [
    ('Describe tu idea', 'En español, con tus palabras.'),
    ('La IA construye', 'Te entrega código listo.'),
    ('Tú la usas', 'Lista para abrir y compartir.'),
])
```

### 6.8 Final CTA Band (Accent Orange)
Solid `ACCENT_500` band with white text. Always the very last flowable in the story. Drives the reader back into the platform.

```python
from apps.content.lesson_pdf import _cta_band
band = _cta_band(styles, 'Your next-step text here.')
```

### 6.9 Quick Reference Card ("Resumen visual")
`SLATE_50` background, `SLATE_200` 1pt border, 4pt `ACCENT_500` left border. Used as a takeaway recap at the end of the section flow, before the three-steps band.

```python
from apps.content.lesson_pdf import _quick_reference_card
card = _quick_reference_card([
    'Bullet 1 with the most important takeaway.',
    'Bullet 2 with the next.',
    # ...
])
```

---

## 7. Document Structure (Required Order)

Every PDF generated in this codebase should flow in this order. Sections marked **optional** can be skipped only when they truly don't apply.

1. **Header band** (drawn on every page via callback).
2. **Eyebrow** (one paragraph, all caps, accent-orange).
3. **H1 title** (slate-900, 26pt).
4. **Subtitle** (slate-600, 12pt) — optional but recommended.
5. **Meta pill row** (3 chips: e.g. duration, level, brand mark). Use `_meta_pill_row()` from the lesson PDF or build an equivalent 3-column Table.
6. **Objectives card** (`_objectives_card`) — for lesson guides. For proposals, replace with the executive-summary card (BRAND_50 background + left border).
7. **N sections**, each with:
   - `_section_header(n, title)` numbered chip
   - Body paragraphs (`Body` style)
   - Optional sub-elements per section: cards row, `_numbered_steps()`, bullet list, `_callout(...)`
   - Each section after the first opens with `_HRule()`
8. **Quick reference card** (`_quick_reference_card`) — required if the dict provides one, otherwise skip.
9. **Three-steps recap band** (`_three_steps_band`).
10. **Final CTA band** (`_cta_band`).
11. **Footer** (drawn on every page via callback).

---

## 8. Strict "No-Go" Rules

- **No em dashes (`—`, U+2014)** anywhere in the rendered content, code comments, or docstrings. The `_LESSON_GUIDE_CONTENT` regression-guard test (`test_no_em_dashes_in_any_curated_lesson_content`) enforces this for lesson PDFs; replicate for any new PDF generator.
- **No emoji / pictograph Unicode characters in text strings.** Helvetica's WinAnsi encoding does not include them. Use drawn shapes (§6) for visual icons.
- **No CSS-style gradients in tables or callouts.** ReportLab can't render them anyway. The platform's convention is solid colors with optional accent borders/dots.
- **No inline hex colors in flowables.** Always reference the constants in §3.
- **No font registration drift.** Stick to `Helvetica` and `Helvetica-Bold`. Tests verify that key headings render at the expected sizes.
- **No silent crash on missing assets.** Image fetches (logo, embedded photos) must fall back to text or skip gracefully.

---

## 9. Testing Contract

Every new PDF generator must ship with at least these tests:

1. **`test_pdf_generator_returns_valid_bytes`** — calls the public render function, asserts the bytes start with `%PDF-` and the file is > 1 KB.
2. **`test_pdf_contains_expected_keywords`** — uses `pypdf.PdfReader` to decompress the content streams and asserts that the document title + a substantive content keyword appear in the extracted text. (Raw-bytes substring search WILL NOT FIND text because ReportLab Flate-encodes the streams.)
3. **`test_pdf_contains_no_em_dashes`** — assert no `—` character appears in the decompressed text or in the curated content dict that fed the generator.
4. **`test_pdf_has_header_and_footer`** — assert the decompressed text on every page contains the brand wordmark or footer tagline.

For the proposal PDF specifically: tests should also verify the meta block contains the recipient name, the plan name, and the price.

---

## 10. Filename Convention

When the PDF is saved (download view, email attachment), the filename pattern is:

```
YoCodemx_{Type}_{Identifier}.pdf
```

Examples:
- `YoCodemx_Leccion_01_Guia.pdf` (`{Type}=Leccion_NN`, `{Identifier}=Guia`)
- `YoCodemx_Certificado_{uuid}.pdf`
- `YoCodemx_Propuesta_{slug}.pdf`

Always zero-pad numeric identifiers (`01`, not `1`) for clean alphabetical sort in the user's Downloads folder.

---

## 11. Caching

Downloadable PDFs that contain user-specific or paid content must include the `Cache-Control: private, max-age=0, no-store` header on the response, so shared proxies / CDNs don't cache the bytes for another user. See `LessonGuideDownloadView` for the canonical pattern.

---

## Cross-Reference

- **Lesson guide generator** (canonical): [apps/content/lesson_pdf.py](apps/content/lesson_pdf.py)
- **Franchise proposal generator** (aligned to this spec in v3.51): [apps/landing/proposal_pdf.py](apps/landing/proposal_pdf.py)
- **Certificate generator** (specialized landscape format; section 6 shape library still applies for any new tweaks): [apps/content/certificate_generator.py](apps/content/certificate_generator.py)
- **Design rules for the website** (Tailwind / HTML side): [design_rules.md](design_rules.md)
- **PRD release notes** that introduced each visual element: search `lesson_pdf` in [PRD_YoCode.md](PRD_YoCode.md).
