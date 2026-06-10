# Stripe Configuration Guide for YoCode Production (Mexico / MXN)

**Last Updated:** March 1, 2026
**Status:** COMPLETED - All code changes applied in v2.53
**Price:** $1,999 MXN (pago único)
**Currency:** MXN (Mexican Peso)

---

## 1. Current State of the Payment System

### What works
- Stripe SDK integration (checkout sessions, webhooks, customer creation)
- Payment records saved to database (`Payment` model)
- User access granted automatically after payment (`profile.grant_access()`)
- Webhook handler processes `checkout.session.completed` events
- PaymentLog tracks all Stripe events for debugging
- Checkout, success, and cancelled pages are functional
- **All prices set to $1,999 MXN across the entire platform**
- **Centralized pricing configuration in `settings.py`**

### Centralized Pricing (settings.py)

All pricing values are now managed from `yocode/settings.py`:

```python
# Centralized pricing (MXN - Mexican Pesos)
COURSE_PRICE_CENTS = int(os.getenv('COURSE_PRICE_CENTS', '199900'))  # $1,999.00 MXN in centavos
COURSE_PRICE_DISPLAY = os.getenv('COURSE_PRICE_DISPLAY', '$1,999')
COURSE_PRICE_AMOUNT = float(os.getenv('COURSE_PRICE_AMOUNT', '1999.00'))
COURSE_CURRENCY = os.getenv('COURSE_CURRENCY', 'MXN')
COURSE_CURRENCY_LOWER = COURSE_CURRENCY.lower()
```

To change the price in the future, update these values in `settings.py` (or override via `.env` variables). The views and templates will pick up the changes automatically through `settings.*` references.

### Files Updated (v2.53)

| File | What Changed |
|------|-------------|
| `yocode/settings.py` | Added `COURSE_PRICE_CENTS`, `COURSE_PRICE_DISPLAY`, `COURSE_PRICE_AMOUNT`, `COURSE_CURRENCY`, `COURSE_CURRENCY_LOWER` |
| `apps/payments/views.py` | CheckoutView context, Stripe session currency/amount, PaymentSuccessView defaults — all now reference `settings.*` |
| `apps/payments/models.py` | Payment model `currency` field default changed from `'USD'` to `'MXN'` |
| `apps/payments/templates/payments/success.html` | Hardcoded `$99 USD` → `$1,999 MXN` |
| `apps/accounts/templates/accounts/profile.html` | Buy button text `$99 USD` → `$1,999 MXN` |
| `apps/landing/templates/landing/index.html` | 4 price references updated to `$1,999 MXN` |
| `apps/landing/tests.py` | Test assertion updated from `$99` to `$1,999` |
| `apps/core/management/commands/general_test.py` | Test payment records use `1999.00` / `'MXN'` |
| `apps/payments/migrations/0002_change_currency_default_to_mxn.py` | Migration for model default change |

---

## 2. Stripe Dashboard Setup Guide (Production)

### 2.1 Create the Product and Price on Stripe Dashboard

**Step-by-step to create the $1,999 MXN price:**

1. Log in to https://dashboard.stripe.com
2. Make sure you are in **Live mode** (toggle at top-right should show "Live" not "Test")
3. Go to **Products** → Click **"+ Add product"**
4. Fill in:
   - **Name:** `YoCode - Curso de Automatización con IA`
   - **Description:** `Acceso de por vida al curso completo de YoCode. 10 lecciones + 1 bonus, asistente IA incluido, certificado de finalización.`
   - **Image:** Upload the YoCode logo (optional but recommended)
5. Under **Pricing:**
   - **Pricing model:** One time
   - **Amount:** `1999.00`
   - **Currency:** `MXN - Mexican Peso`
6. Click **"Save product"**

> **Note:** YoCode uses inline `price_data` in the checkout session (not a saved Stripe Price ID), so the product you create on the dashboard is mainly for your records and receipt display. The actual price is controlled by the code in `views.py` via `settings.COURSE_PRICE_CENTS`.

### 2.2 Verify Account Country and Currency

1. Go to https://dashboard.stripe.com/settings/account
2. Confirm **Country** is set to **Mexico**
3. Confirm **Default currency** is set to **MXN (Mexican Peso)**

### 2.3 Get Production API Keys

1. Go to https://dashboard.stripe.com/apikeys
2. **Toggle the "Test mode" switch OFF** (top-right of dashboard) to see live keys
3. Copy the **Publishable key** (`pk_live_...`)
4. Click "Reveal" on the **Secret key** (`sk_live_...`)
5. Save both to your production `.env` file:

```ini
STRIPE_PUBLIC_KEY=<your-stripe-live-publishable-key>
STRIPE_SECRET_KEY=<your-stripe-live-secret-key>
```

### 2.4 Set Up Production Webhook

1. Go to https://dashboard.stripe.com/webhooks
2. Click **"Add endpoint"**
3. **Endpoint URL:** `https://yourdomain.com/pagos/webhook/`
   - Replace `yourdomain.com` with your actual PythonAnywhere domain
4. **Events to listen to:** Select these two:
   - `checkout.session.completed`
   - `payment_intent.succeeded`
5. After creating, copy the **Signing secret** (`whsec_...`)
6. Save it as `STRIPE_WEBHOOK_SECRET` in your production `.env`:

```ini
STRIPE_WEBHOOK_SECRET=<your-stripe-webhook-signing-secret>
```

### 2.5 Verify Accepted Payment Methods

1. Go to https://dashboard.stripe.com/settings/payment_methods
2. Ensure these are enabled for Mexico:
   - **Cards** (Visa, Mastercard, American Express)
   - **OXXO** (optional — cash payments at convenience stores, popular in Mexico)
3. OXXO note: If you enable OXXO, you'd need to add `'oxxo'` to `payment_method_types` in the code and handle delayed payments (OXXO vouchers take 1-3 days to be paid)

### 2.6 Configure Receipt Settings

1. Go to https://dashboard.stripe.com/settings/emails
2. Enable **"Successful payments"** to auto-send receipts
3. Customize receipt email:
   - **From name:** `YoCode`
   - **Reply-to:** `admin@yocode.mx`
4. Receipts will show `$1,999.00 MXN` automatically

---

## 3. Production `.env` File

Complete Stripe section for your production `.env` on PythonAnywhere:

```ini
# STRIPE PAYMENT PROCESSING - PRODUCTION (LIVE KEYS)
STRIPE_PUBLIC_KEY=<your-stripe-live-publishable-key>
STRIPE_SECRET_KEY=<your-stripe-live-secret-key>
STRIPE_WEBHOOK_SECRET=<your-stripe-webhook-signing-secret>

# PRICING (optional overrides - defaults are set in settings.py)
# COURSE_PRICE_CENTS=199900
# COURSE_PRICE_DISPLAY=$1,999
# COURSE_PRICE_AMOUNT=1999.00
# COURSE_CURRENCY=MXN
```

**IMPORTANT:**
- Never commit live keys to git
- The `.env` file is already in `.gitignore` — verify this
- Test keys (`pk_test_`, `sk_test_`) work only with Stripe test cards
- Live keys (`pk_live_`, `sk_live_`) charge real money

---

## 4. Testing Before Going Live

### 4.1 Test with Stripe Test Mode (MXN)

Before switching to live keys, test the MXN flow:

1. Keep your test keys in `.env`
2. Run the Django test suite: `python manage.py test`
3. Run the server locally: `python manage.py runserver`
4. Go through the checkout flow at `/pagos/checkout/`
5. Use Stripe test cards:
   - **Success:** `4242 4242 4242 4242` — any future expiry, any CVC
   - **Decline:** `4000 0000 0000 0002`
   - **3D Secure:** `4000 0025 0000 3155`
6. Verify in Stripe Dashboard > Payments that the charge shows as **$1,999.00 MXN**
7. Verify the `Payment` record in Django admin shows MXN

### 4.2 Test the Webhook Locally

Use the Stripe CLI to forward webhooks to your local server:

```bash
# Install Stripe CLI: https://stripe.com/docs/stripe-cli
stripe listen --forward-to localhost:8000/pagos/webhook/

# In another terminal, trigger a test event
stripe trigger checkout.session.completed
```

### 4.3 Production Smoke Test

After deploying live keys:
1. Make a real $1,999 MXN purchase with your own card
2. Verify access is granted
3. Verify payment appears in Stripe Dashboard
4. Refund yourself from Stripe Dashboard > Payments > select payment > Refund

---

## 5. Known Flaws & Recommendations

### Flaw 1: ~~No Centralized Price Configuration~~ FIXED in v2.53
~~**Severity: Medium** — Price was scattered across 5 files.~~
**Status: RESOLVED** — All pricing now centralized in `settings.py`. Change one place, affects everywhere.

### Flaw 2: PaymentSuccessView Uses Settings Amount
**Severity: Low** — The success view stores `settings.COURSE_PRICE_AMOUNT` instead of reading from the Stripe session. The webhook handler does it correctly using `session['amount_total'] / 100`. In practice, `get_or_create` prevents duplicates since it matches on `stripe_checkout_session_id`.

### Flaw 3: No OXXO Support
**Severity: Info** — OXXO is the most popular cash payment method in Mexico. Many customers without credit cards use it. Adding OXXO support would increase conversion but requires handling delayed (async) payments since OXXO vouchers take 1-3 days to be paid at the store.

### Flaw 4: No Refund Handling in Code
**Severity: Low** — Refunds can be processed manually from the Stripe Dashboard, but there's no webhook handler for `charge.refunded` to automatically revoke access. For now, manual revocation via Django admin works fine at low volume.

---

## 6. Deployment Checklist

- [x] Pick MXN price: **$1,999 MXN**
- [x] Update `yocode/settings.py` with centralized pricing config
- [x] Update `apps/payments/views.py` to reference settings (3 changes)
- [x] Update `apps/payments/models.py` default currency to MXN
- [x] Update `apps/payments/templates/payments/success.html` (1 change)
- [x] Update `apps/accounts/templates/accounts/profile.html` (1 change)
- [x] Update `apps/landing/templates/landing/index.html` (4 changes)
- [x] Update test suite (landing tests, general_test.py)
- [x] Create database migration for model default change
- [x] Run `python manage.py migrate` on production
- [x] Verify checkout.html renders correctly with new price format
- [x] Update PRD_YoCode_v2.md with v2.53 changelog
- [ ] Test full checkout flow with Stripe test cards in MXN
- [ ] Test webhook delivery with Stripe CLI
- [ ] Create product on Stripe Dashboard (Section 2.1)
- [ ] Switch to live Stripe keys on PythonAnywhere
- [ ] Create production webhook endpoint in Stripe Dashboard
- [ ] Make a real test purchase and refund
