# The Prepper's Office — Payment & Delivery Workflow
**Version 1.0 • 2026-11-24**
**Status:** READY — awaiting test buyer and credentials

---

## Payment & delivery flow

### Option 1: Gumroad (zero API credentials)
1. Buyer finds the workbook on Gumroad (free to list, no upfront cost)
2. Buyer pays $15–$27
3. Gumroad sends the order confirmation email
4. Gumroad delivers the PDF download link
5. Buyer opens the workbook

### Option 2: Stripe (needs credentials)
1. Buyer clicks the Stripe checkout link (test mode)
2. Buyer enters test payment info
3. Payment confirms in Stripe test mode
4. Webhook confirms payment
5. Email is sent to the buyer with the workbook link
6. Buyer opens and downloads the workbook

### Option 3: Google Sites + Stripe + Gmail
1. Buyer finds the workbook on Google Sites
2. Buyer clicks the Stripe checkout link
3. Payment confirms (test mode)
4. Webhook confirms payment
5. Gmail delivers the workbook to the buyer
6. Buyer opens and downloads the workbook

---

## What's needed for Option 2/3

### Stripe
- Test mode API keys (public + secret)
- Payment link configured in test mode
- Webhook endpoint for payment confirmation
- Email delivery system

### Google
- Google account access (Gmail/Apps)
- Google Sites access
- Gmail API access (or manual email sending)
- Storage space (Google Drive/Drive API or manual upload)

### No money needed upfront
All options are free to set up. No monthly fees. No upfront costs.

---

## Testing plan

### Step 1 — Test buyer pays in test mode
1. Buyer clicks the Stripe checkout link
2. Buyer enters test payment info (any 4-digit number, any expiry)
3. Payment confirms

### Step 2 — Email delivery
1. Webhook confirms payment
2. Email is sent to the test Gmail address
3. Email contains the workbook

### Step 3 — Workbook opens
1. Buyer opens the email
2. Buyer clicks the workbook link
3. Buyer downloads and opens the PDF
4. Buyer sees the workbook content

### Step 4 — Verification
1. Check Gmail inbox for the delivery email
2. Verify the workbook attachment is present
3. Verify the buyer can open and read the workbook
4. Report back what worked and what didn't

---

## What's blocking

1. **Google sign-in** — the browser is at the sign-in page; Neil needs to complete it
2. **Stripe API keys** — needed for test checkout and delivery
3. **Gmail API access** — needed for automatic email delivery

---

## Files

- `Test_Offers/prepper_office_workbook_v1.md` — full workbook draft
- `Test_Offers/prepper_office_workbook_page_copy.md` — page copy for Google Sites
- `Test_Offers/production_workflow.md` — production workflow
- `Test_Offers/email_newsletter_affiliate_product_combo.md` — sample newsletter issue
