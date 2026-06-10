# YoCode — Go-To-Market & Launch Strategy

**Last updated:** 2026-05-30
**Companion to:** `PRD_YoCodeV3.md`, `features_debt.md`, `Brand.md` / `Brand_Esp.md`
**Audience:** founder + whoever runs growth.
**Scope:** the real, executable plan to launch YoCode marketing at full scale across TikTok, Instagram, LinkedIn, and supporting channels — to acquire paying clients across the B2C course and the B2B (franchise + MVP) lines.

---

## 0. The question: "Are we ready to launch at full scale?"

**Short answer: yes — with one condition.** Launch now, but launch *deliberately*, not all-at-once-everywhere.

**Why we're ready (the honest case):**
- The product is **production-ready**: v3.78, 427 tests passing, Stripe checkout live, AI tutor working, certificates, B2B proposal generation. The thing you'd send traffic to actually works.
- There is a **clear, proven offer**: $1,999 MXN, one-time, lifetime access, 7-day money-back guarantee. That's an easy yes for a buyer and an easy promise for an ad.
- There is **social proof in the system already** (testimonials carousel, `ContactMessage` testimonial moderation), and **three monetizable lines** (course, franchise, MVP) so the same content funds multiple revenue paths.
- The audience is **mobile-first** (75%+ mobile traffic) — exactly where TikTok/IG/Reels reach is strongest.

**The one condition (why "deliberately"):**
Before spending on paid distribution, make sure three things are instrumented so you don't burn budget blind:
1. **Conversion tracking** end-to-end (ad click → landing → checkout-start → purchase). Today the admin shows counts, not funnel conversion (`features_debt.md §4.2`). At minimum: a pixel/analytics event on checkout-start and purchase.
2. **A dedicated landing path per campaign** (UTM-tagged) so you know which channel/creative actually pays.
3. **The free-trial → paid path is the conversion event you optimize**, not raw signups. (The 7-day free trial already exists — use it as the activation bridge, not the goal.)

**Verdict:** start with **organic + creator-led content this week** (near-zero risk, builds the asset library and proof), and **switch on paid spend in week 3–4** once tracking is live and you've seen which organic hooks convert. Don't pour money into ads before you know which 15-second hook makes someone buy.

---

## 1. Positioning — the one sentence everything ladders up to

> **"Aprende a construir lo que sea con IA — sin saber programar. En español, paso a paso, y lo usas el mismo día."**

Every piece of content proves one of these three claims:
1. **"Sin saber programar"** — you don't need to be technical. (Kills the #1 objection.)
2. **"Lo usas el mismo día"** — tangible, same-day outcome. (The magic moment.)
3. **"En español, para tu trabajo real"** — payroll, facturas, reportes, WhatsApp, Excel — not toy demos. (Relevance.)

Anti-positioning (what we are NOT): not a bootcamp, not "become a developer," not theory. We sell *outcomes*, not *curriculum*.

---

## 2. Channels — role of each, and why

| Channel | Primary role | Audience | Format | Why |
|---------|--------------|----------|--------|-----|
| **TikTok** | Top-of-funnel reach + virality | 22–40, curious, mobile, MX/LATAM | 15–45s vertical "mira lo que hice con IA" demos | Highest organic reach for cold audiences; algorithm rewards a good hook even with 0 followers. |
| **Instagram (Reels + carousels)** | Reach + credibility + saves | 25–45, professionals, small-biz owners | Reels (repurpose TikTok) + value carousels | Carousels get saved/shared in professional circles; Reels extend TikTok reach; IG = the "is this legit?" check. |
| **LinkedIn** | B2B engine (franchise + MVP) + authority | Decision-makers: universities, empresas, capacitadores, founders | Founder POV posts, case studies, proposal teardowns | This is where franchise and MVP leads live. Different content, different voice (see §5). |
| **YouTube (long + Shorts)** | SEO + deep proof + evergreen | High-intent searchers ("cómo automatizar Excel con IA") | 8–15 min full builds + Shorts | Evergreen discovery; a full build is the highest-trust asset; Shorts feed the funnel. |
| **WhatsApp / email** | Conversion + retention | Leads + trial users | Broadcast, nurture sequences | Owned channels; cheapest conversion. Email infra already exists (`notifications`). |
| **Paid (Meta + TikTok Ads)** | Scale what works | Lookalikes of buyers | Boost top organic creatives | Only after organic proves the hook (§0 condition). |

**Sequencing principle:** TikTok and IG Reels build the *content asset library*. LinkedIn runs in parallel for B2B. YouTube and paid amplify the winners. Don't spread thin — pick TikTok + IG + LinkedIn as the launch trio and add the rest once those have rhythm.

---

## 3. Content pillars (the repeatable formats)

Each pillar is a template you can produce on repeat. Aim for ~70% value / 20% proof / 10% offer.

1. **"Lo construí en X minutos" (build-in-public).** Screen-record a real outcome: a factura generator, a WhatsApp auto-reply, an Excel cleaner. Hook = the finished result first, then "te enseño cómo." → TikTok/Reels/Shorts.
2. **"Antes vs. después" (transformation).** The boring manual task vs. the automated version. Pure pain → relief. → TikTok/Reels.
3. **"El prompt que uso para…" (prompt drops).** One reusable prompt that does something useful, on screen, copyable. Highly saveable. → IG carousel + TikTok.
4. **Student/learner wins (proof).** A real person's project or certificate (with permission, from the testimonial pool). → All channels.
5. **Myth-busting / objection-killers.** "No, no necesitas saber programar." "No, no es caro: lo recuperas en una tarde de trabajo." → TikTok/LinkedIn.
6. **Founder POV (B2B + authority).** Why YoCode exists, how the franchise/MVP model works, behind-the-scenes of building the platform with AI. → LinkedIn primarily.

**Production reality:** these are *designed to be batch-produced and AI-assisted.* The dedicated marketing-studio feature (`gemini_marketing_studio_plan.md`) exists precisely to turn these pillars into a repeatable, low-effort content machine.

---

## 4. The 90-day launch plan

### Phase 0 — Pre-flight (Week 0, before any spend)
- [ ] Install conversion analytics + checkout-start/purchase events; verify they fire.
- [ ] Create UTM convention + one landing variant per channel.
- [ ] Set up handles: TikTok, IG (business), LinkedIn (personal founder + company page), YouTube.
- [ ] Pull 10–15 approved testimonials from the system for proof content.
- [ ] Batch-produce the **first 15 pieces** (5 TikToks, 5 IG carousels, 5 LinkedIn posts) before launch day, so week 1 isn't a scramble.

### Phase 1 — Organic ignition (Weeks 1–3)
- **Cadence:** TikTok 1×/day, IG Reels 4–5×/week + 2 carousels/week, LinkedIn 3×/week, YouTube 1 long/week + 2 Shorts.
- **Goal:** find 2–3 hooks that over-index (saves, shares, watch-time, profile visits). Don't optimize for follower count; optimize for *clicks to the trial*.
- **Offer in content:** drive to the **free 7-day trial**, not directly to the $1,999 paywall. Let the product sell the upgrade.
- **B2B in parallel:** founder posts a weekly "how we build with AI" thread on LinkedIn; DM-prospect 5 target orgs/week (universidades, capacitadores) toward the franchise/MVP inquiry forms.

### Phase 2 — Amplify winners (Weeks 4–8)
- Take the top 3 organic creatives → run **paid** (Meta + TikTok Ads), small daily budget ($10–30/day each), optimize for purchase/trial-start.
- Launch the **referral loop** ("trae un amigo") once a base of paid users exists (`features_debt.md §3.5`).
- Start an **email nurture** for trial users who didn't convert (infra exists in `notifications`).
- Begin **creator partnerships**: 3–5 micro-influencers (10k–100k, MX, productivity/emprendimiento niche) for paid or affiliate "lo construí con YoCode" posts.

### Phase 3 — Systematize (Weeks 9–12)
- Double down on the channel with the best CAC; cut or reduce the worst.
- Stand up the **content studio feature** so production scales without proportional effort.
- Package a **B2B case study** (first franchise or MVP client) → becomes the anchor LinkedIn/sales asset.
- Set a steady-state content calendar and a monthly creative-refresh ritual (creatives fatigue fast).

---

## 5. Voice by channel

- **TikTok / IG:** informal Mexican Spanish, `tú`, fast, energetic, "mira esto." No jargon (matches the platform's own tone rules — no `API`/`endpoint`-speak without explanation). First 2 seconds must show the payoff.
- **LinkedIn:** founder-as-human, credible, story-driven. Talk outcomes and business value; this is where franchise/MVP buyers evaluate trust. Still Spanish-first; can be bilingual for cross-border B2B.
- **Email / WhatsApp:** warm, direct, one clear CTA per message. Mirror the existing transactional-email brand voice.

(Keep all copy consistent with `Brand_Esp.md` and the no-em-dash site rule — `·` and `:` as separators.)

---

## 6. Budget framing (illustrative, adjust to reality)

| Item | Phase 1 | Phase 2 | Phase 3 |
|------|---------|---------|---------|
| Paid ads (Meta + TikTok) | $0 | $600–1,800/mo | scale to CAC target |
| Creator partnerships | $0 | $300–1,000/mo | reinvest winners |
| Tools (editing, scheduling, analytics) | ~$50–100/mo | same | same |
| Content production | founder time | founder + studio feature | studio feature |

**Guardrail:** target a **CAC well under the $1,999 MXN ticket** for B2C (ideally ≤ 30–40% of price after the trial filter). For B2B, a single franchise or MVP close (thousands of USD) justifies far higher CAC — track these funnels separately.

---

## 7. KPIs — what to watch (and what to ignore)

**Watch (in priority order):**
1. **Trial starts** per channel (UTM'd).
2. **Trial → paid conversion rate.**
3. **CAC** per channel, per creative.
4. **B2B qualified inquiries** (franchise + MVP form submissions).
5. **Content efficiency:** views → profile visits → clicks (the hook-quality signal).

**Ignore (vanity):** raw follower count, raw view count without click-through, likes. Followers are a byproduct, not the goal.

---

## 8. Risks & mitigations

| Risk | Mitigation |
|------|-----------|
| Spend before tracking is live | §0 condition — no paid until checkout/purchase events fire. |
| Content treadmill burns out the founder | Ship the studio feature (`gemini_marketing_studio_plan.md`); batch-produce; repurpose 1 idea across 4 channels. |
| Ads drive signups but not purchases | Optimize for purchase/trial-start, not clicks; let the free trial qualify intent. |
| B2B and B2C messaging blur and confuse | Separate channels (LinkedIn = B2B), separate landing paths, separate funnels in analytics. |
| One platform's algorithm change tanks reach | Diversify from day one (TikTok + IG + LinkedIn + owned email/WhatsApp); own the email list. |
| Creator content feels inauthentic | Pick niche micro-influencers who actually build things; let them show *their* real outcome with YoCode. |

---

## 9. The 7 things to do this week

1. Stand up checkout-start + purchase analytics events (the §0 gate).
2. Create the four handles + UTM convention + per-channel landing variant.
3. Batch-produce the first 15 content pieces from the §3 pillars.
4. Publish daily on TikTok, 3×/week on LinkedIn starting now.
5. Pull and clear 10 testimonials for proof content.
6. Draft the trial → paid email nurture in `notifications`.
7. Kick off the marketing-studio build plan review so content production scales (see `gemini_marketing_studio_plan.md`).

---

## 10. Recommendation summary

We are **ready to launch** — the product earns the traffic. Launch **organic-first this week** to build the asset library and find winning hooks at zero risk, run **LinkedIn for B2B in parallel**, and **switch on paid in week 3–4** once conversion tracking proves which hooks actually sell. Pair it with the in-platform content studio so production scales without scaling effort. The goal of the first 90 days is not "go viral" — it's to find **one repeatable, positive-margin acquisition loop** and then pour fuel on it.
