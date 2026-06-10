# YoCode.mx — Email Design Specification

**Audience:** every email template that lives in [apps/notifications/templates/notifications/emails/](apps/notifications/templates/notifications/emails/) and every other email surface in the codebase.
**Source of truth:** [apps/notifications/templates/notifications/emails/base_email.html](apps/notifications/templates/notifications/emails/base_email.html) (the base template that wraps every transactional email) and [free_trial_expired.html](apps/notifications/templates/notifications/emails/free_trial_expired.html) (the canonical hero-offer card pattern documented in v3.52).
**Goal:** every email YoCode sends — welcome, payment reminders, trial expiration, password reset, admin alerts, MVP/franchise proposals — feels like it came from the same brand. Predictable structure, consistent typography, no surprise colors, no em dashes.

This document is **prescriptive**. When you add a new email template, follow these rules. When auditing an existing one, run through §9.

---

## 1. Base Template

Every transactional email **MUST** `{% extends "notifications/emails/base_email.html" %}`. The base template provides:
- Inline-style brand header band (slate-900 + brand-blue underline) with the inline-CID logo.
- Outer wrapper table with 600px max-width responsive shell.
- Slate-900 footer with copyright + `yocode.mx` link + `mailto:admin@yocode.mx`.
- Per-email `@media (max-width: 600px)` overrides for tighter mobile padding (v3.40).
- Inline CID logo attachment auto-added by `email_service._send_email()` (v3.37).

Never build a free-standing email HTML document. If a template needs a different chrome, extend the base anyway and override the body block.

---

## 2. Page Geometry

| Property | Value | Why |
|----------|-------|-----|
| Wrapper width | `600px max-width, 100% width` | Industry standard; renders well on every email client. |
| Inner card padding | `40px 40px 32px 40px` (desktop) → `28px 24px 24px 24px` (mobile) | Mobile media query auto-applies per v3.40. |
| Background | Slate-50 (`#f8fafc`) outside, white card inside | Matches site palette. |
| Body font | `-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif` | OS-native sans stack; falls back gracefully. |
| Logo | Inline `cid:logo` (CID attachment, not external URL) | Bypasses Gmail/Outlook image proxy; always renders. |

---

## 3. Color Palette (Email-Safe Hex)

Inline styles only — no `<style>` blocks (most webmail clients strip them). Use these exact hex values.

| Token | Hex | Use |
|-------|-----|-----|
| Brand-900 | `#1e3a8a` | Header band gradient stop, hero card gradient |
| Brand-700 | `#1d4ed8` | Strong link color |
| Brand-600 | `#2563eb` | Default link color, eyebrow on light bg, hero gradient end |
| Brand-100 | `#dbeafe` | Light-on-dark body text in hero cards |
| Brand-50 | `#eff6ff` | Highlight card backgrounds |
| Accent-600 | `#ea580c` | CTA fill end stop |
| Accent-500 | `#f97316` | CTA fill start stop, eyebrow chip on hero cards |
| Accent-50 | `#fff7ed` | Body micro-copy on accent CTAs |
| Slate-900 | `#0f172a` | Page H1, footer band, hero card text on dark |
| Slate-700 | `#334155` | Default body text |
| Slate-600 | `#475569` | Secondary body text |
| Slate-500 | `#64748b` | Footer micro-copy |
| Slate-400 | `#94a3b8` | Footer copyright |
| Green-400 | `#4ade80` | Live dot on hero eyebrow pill, checkmark icons |
| Red-600 | `#dc2626` | Warning/critical states (rarely needed) |

**Forbidden:** any color outside this table. If you need a new tone, add it here first.

---

## 4. Required Anatomy

Every transactional email body (inside `{% block content %}`) MUST follow this order. Skip a block only when it truly doesn't apply.

1. **H1 greeting + headline** (slate-900, 24px, weight 700, margin `0 0 16px 0`).
2. **Lead paragraph** (slate-700, 16px, line-height 1.6) framing the email's purpose.
3. **Optional context block** (slate-50 card with brand-600 left border) for "what you keep / what you lose" state info.
4. **Value list** (5–8 checkmark bullets) when promoting an offer; OR step-by-step (numbered list) when guiding an action.
5. **Hero card OR action block** (see §5 + §6). Every email has exactly one primary visual element here.
6. **Trailing tagline** (slate-500, 14px, centered) with `mailto:admin@yocode.mx` for questions.

The H1 and lead paragraph together form the "headline + dek" pattern. The hero card or action block is the conversion or action surface. Everything else supports them.

---

## 5. The Hero Offer Card (v3.52 canonical pattern)

Documented in [free_trial_expired.html](apps/notifications/templates/notifications/emails/free_trial_expired.html). The hero card combines an eyebrow pill, hierarchical price display, trust badges, and an embedded CTA into a single tappable offer block. Used in any email that pitches a paid conversion.

### Required structure (table-based, all inline styles)

```html
<table role="presentation" width="100%" cellpadding="0" cellspacing="0"
       style="background: linear-gradient(135deg, #1e3a8a 0%, #2563eb 100%);
              border-radius: 16px; margin: 24px 0;
              box-shadow: 0 12px 32px rgba(37, 99, 235, 0.18);">
    <!-- Row 1: eyebrow pill + price hierarchy -->
    <tr><td style="padding: 28px 24px 8px 24px; text-align: center;">
        <span style="display: inline-block;
                     background-color: rgba(255, 255, 255, 0.14);
                     border: 1px solid rgba(255, 255, 255, 0.28);
                     color: #dbeafe; font-size: 12px; font-weight: 700;
                     letter-spacing: 0.5px; text-transform: uppercase;
                     padding: 6px 14px; border-radius: 9999px;
                     margin-bottom: 14px;">
            <span style="display: inline-block; width: 6px; height: 6px;
                         background-color: #4ade80; border-radius: 50%;
                         vertical-align: middle; margin-right: 6px;"></span>
            {{ eyebrow_with_live_dot }}
        </span>
        <!-- Strike-through reference price (optional, when comparing) -->
        <p style="color: #bfdbfe; font-size: 15px; margin: 0 0 4px 0;">
            <span style="text-decoration: line-through; opacity: 0.85;">{{ before_price }}</span>
        </p>
        <!-- Hero-sized headline number -->
        <p style="color: #ffffff; font-size: 44px; font-weight: 800;
                  margin: 0 0 4px 0; line-height: 1.1;">
            {{ headline_value }}
            <span style="font-size: 18px; font-weight: 600; color: #dbeafe;
                         vertical-align: super;">{{ unit }}</span>
        </p>
        <p style="color: #dbeafe; font-size: 14px; margin: 0 0 18px 0;">
            {{ reassurance_line }}
        </p>
    </td></tr>
    <!-- Row 2: trust badges (3 cells) -->
    <tr><td style="padding: 0 18px 18px 18px;">
        <table role="presentation" width="100%" cellpadding="0" cellspacing="0">
            <tr>
                <td align="center" style="padding: 8px 6px; color: #dbeafe;
                                         font-size: 13px; font-weight: 600;">
                    {{ checkmark_chip }} {{ badge_1 }}
                </td>
                <td align="center" style="padding: 8px 6px; color: #dbeafe;
                                         font-size: 13px; font-weight: 600;">
                    {{ checkmark_chip }} {{ badge_2 }}
                </td>
                <td align="center" style="padding: 8px 6px; color: #dbeafe;
                                         font-size: 13px; font-weight: 600;">
                    {{ checkmark_chip }} {{ badge_3 }}
                </td>
            </tr>
        </table>
    </td></tr>
    <!-- Row 3: divider -->
    <tr><td style="padding: 0 24px;">
        <div style="border-top: 1px solid rgba(255, 255, 255, 0.16);
                    height: 0; line-height: 0;">&nbsp;</div>
    </td></tr>
    <!-- Row 4: embedded CTA -->
    <tr><td align="center" style="padding: 20px 24px 26px 24px;">
        <a href="{{ cta_url }}"
           style="display: inline-block;
                  background: linear-gradient(135deg, #f97316 0%, #ea580c 100%);
                  color: #ffffff; text-decoration: none;
                  padding: 16px 36px; border-radius: 12px;
                  font-weight: 700; font-size: 17px;
                  box-shadow: 0 6px 16px rgba(249, 115, 22, 0.4);
                  letter-spacing: 0.3px;">
            {{ leading_checkmark_chip }} {{ button_label }}
        </a>
        <p style="color: #bfdbfe; font-size: 13px; margin: 14px 0 0 0;
                  line-height: 1.5;">
            {{ post_click_reassurance_microcopy }}
        </p>
    </td></tr>
</table>
```

### The `{{ checkmark_chip }}` snippet (used in both trust badges and the CTA)

```html
<span style="display: inline-block; width: 18px; height: 18px; line-height: 18px;
             background-color: rgba(74, 222, 128, 0.18); border-radius: 50%;
             color: #4ade80; font-size: 13px; font-weight: 700;
             vertical-align: middle; margin-right: 6px;">&#10003;</span>
```

For the CTA, swap the background to `rgba(255, 255, 255, 0.22)` and color to white.

### When to use

Use the hero offer card on every email that asks the reader to convert to a paid action:
- Welcome (✓ uses brand-aligned variant)
- Payment reminder (✓)
- Invite drip (week 1, 2, final) (✓)
- Trial expired (✓ canonical pattern)
- Free pass expiring (✓)

### When NOT to use

Skip the hero card in:
- Admin alerts (admin_new_registration, admin_new_payment, admin_broadcast)
- Confirmation emails (e.g., "Tu invitación llegó" — informational, not converting)
- Password reset (the action is the link itself, not a price)
- Notification-only ("Nueva lección disponible" — uses a lighter action block, see §6)

---

## 6. The Lightweight Action Block (when hero is overkill)

For emails that need an action but no offer hierarchy (password reset, new lesson alert, lesson reminder):

```html
<table role="presentation" width="100%" cellpadding="0" cellspacing="0">
    <tr>
        <td align="center" style="padding: 16px 0 24px 0;">
            <a href="{{ cta_url }}"
               style="display: inline-block;
                      background: linear-gradient(135deg, #f97316 0%, #ea580c 100%);
                      color: #ffffff; text-decoration: none;
                      padding: 14px 32px; border-radius: 12px;
                      font-weight: 700; font-size: 16px;
                      box-shadow: 0 4px 12px rgba(249, 115, 22, 0.3);">
                {{ button_label }}
            </a>
        </td>
    </tr>
</table>
```

For security-sensitive emails (password reset), use **brand-600 solid** instead of accent-orange so the button doesn't compete with the "from a stranger" pattern that accent-orange CTAs imply:

```html
background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%);
box-shadow: 0 4px 12px rgba(37, 99, 235, 0.3);
```

No trailing arrow (`→`). Per v3.52 directive: button labels are verbs ("Restablecer mi contraseña"), the icon goes on the left if needed.

---

## 7. Typography

| Element | Font | Size | Color | Weight | Line height |
|---------|------|------|-------|--------|-------------|
| H1 | Sans stack | 24px | `#0f172a` (slate-900) | 700 | 1.4 |
| H2 | Sans stack | 18px | `#1e3a8a` (brand-900) | 600 | 1.4 |
| Body lead | Sans stack | 16px | `#334155` (slate-700) | 400 | 1.6 |
| Body | Sans stack | 15-16px | `#475569` (slate-600) | 400 | 1.6 |
| Bullet | Sans stack | 15px | `#475569` (slate-600) | 400 | 1.5 |
| Eyebrow label | Sans stack | 12-14px | `#1d4ed8` (brand-700) or `#dbeafe` (brand-100, on dark) | 700 | 1.0 |
| Eyebrow ALL-CAPS | Sans stack | 12px | `#dbeafe` (brand-100) on dark | 700, letter-spacing 0.5px, uppercase | — |
| CTA label | Sans stack | 16-17px | `#ffffff` | 700 | — |
| Footer tagline | Sans stack | 14px | `#64748b` (slate-500) | 400 | 1.5 |
| Footer copyright | Sans stack | 14px | `#94a3b8` (slate-400) | 400 | 1.5 |

All sizes in **pixels**. Em / rem units are interpreted unpredictably by webmail clients; always use px.

---

## 8. Strict "No-Go" Rules

- **No em dashes (`—`, U+2014)** anywhere in the rendered email body, subject lines, or hidden preheader. Replace with `:`, `,`, period, or `·`. Enforced by [test_no_em_dashes_in_any_curated_lesson_content](apps/content/tests.py) for lesson content; same convention applies to emails.
- **No external image URLs** in the body. The logo is inline-CID. Any other image (testimonial photos, screenshots) goes as a CID attachment too, never `<img src="https://...">` — Gmail's image proxy will cache 404s.
- **No `<style>` blocks** in the body. Webmail clients strip them. All styles inline as `style="..."`.
- **No JavaScript.** All email clients block it; many will mark the email as spam.
- **No CSS gradients on text.** Background gradients on cards are fine; text gradients (`-webkit-background-clip`) don't render in Outlook.
- **No trailing arrow `→` on CTA buttons** per v3.52 brand directive. Button labels are verbs.
- **No "Click here"** — every link text describes the destination ("Activar mi acceso completo", "Restablecer mi contraseña").
- **No tracking pixels** added by the template. Email open tracking is a separate concern handled by the SMTP layer, never the template.
- **All `<table>` elements need `role="presentation"`** so screen readers don't announce them as data tables.

---

## 9. Audit Checklist

Run through this when reviewing an email (yours or an existing one):

- [ ] Extends `notifications/emails/base_email.html`.
- [ ] H1 greeting at the top, slate-900, 24px, weight 700.
- [ ] Lead paragraph explains the "why" of the email in one sentence.
- [ ] Exactly one primary visual element (hero card OR lightweight action block).
- [ ] Hero card uses brand-blue gradient + accent-orange CTA with green checkmarks (§5 structure).
- [ ] Lightweight action block uses accent-orange OR brand-blue (security-sensitive) — never both.
- [ ] No em dashes (`—`) anywhere in the body or the subject.
- [ ] No trailing arrows (`→`) on CTAs.
- [ ] CTA button labels are verb phrases ("Activar mi acceso", "Comenzar mi curso").
- [ ] All inline styles, no `<style>` blocks.
- [ ] All `<table>` have `role="presentation"`.
- [ ] No external image URLs (logo is CID; everything else is text or CID).
- [ ] Footer with `mailto:admin@yocode.mx` for support questions.
- [ ] Subject line ≤ 50 chars when possible (Gmail truncates ~70 on mobile).
- [ ] Brand convention check: uses "tú" not "usted", no jargon without inline definition.

---

## 10. Subject Line Conventions

Subject lines are critical — they decide the open rate. Conventions:

- **Personalize when meaningful**: `f'{user.first_name or user.username}, ...'` (welcome, invite drip).
- **No emoji** in subjects (cross-client rendering is inconsistent, especially Outlook on Windows).
- **Lowercase second sentence** when the subject has two parts: `"Bienvenid@ a YoCode.mx · Construye lo que sea con IA"` (capitalize first part, lowercase the descriptor after the `·`).
- **No em dashes**. Use `·` (middle dot) or `:` as separators.
- **Verb-first when asking for action**: "Completa tu inscripción..." > "Tu inscripción está pendiente".
- **Length cap**: ~50 chars desktop preview, ~30 chars mobile preview. Front-load the value.

Existing subjects (canonical examples):
- Welcome: `Bienvenid@ a YoCode.mx · Construye lo que sea con IA`
- Payment reminder: `No te quedes atrás · Completa tu inscripción en YoCode.mx`
- Trial expired: `Tu acceso de prueba a YoCode.mx ha terminado`
- Password reset: `Restablecer contraseña · YoCode.mx`

---

## 11. Cross-Reference

- **Email service** (canonical): [apps/notifications/email_service.py](apps/notifications/email_service.py)
- **Base template** (extends every email): [apps/notifications/templates/notifications/emails/base_email.html](apps/notifications/templates/notifications/emails/base_email.html)
- **Hero offer card pattern**: [free_trial_expired.html](apps/notifications/templates/notifications/emails/free_trial_expired.html)
- **Lightweight action block pattern**: [welcome.html](apps/notifications/templates/notifications/emails/welcome.html), [new_lessons_announcement.html](apps/notifications/templates/notifications/emails/new_lessons_announcement.html)
- **Brand identity** (web side): [design_rules.md](design_rules.md)
- **PDF design spec** (sister doc): [pdf_desing.md](pdf_desing.md)
- **PRD release notes** that introduced each pattern: search `email_service` and `notifications/emails` in [PRD_YoCode.md](PRD_YoCode.md).
