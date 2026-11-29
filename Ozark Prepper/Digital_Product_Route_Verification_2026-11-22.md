# Ozark Prepper — Digital Product Route Verification (2026-11-22)

**Purpose:** Verify the digital-product route (Gumroad / Payhip) from official pages only, define how to test it end to end, and state exactly what is missing before "paid" can be claimed.

**Mode:** Research + route verification only. **No money spent.** Real charges, publishing, and live deposits stay on hold until Neil says GO.

---

## 1. Verdict

The route is **feasible and free to start on both platforms**. Neither platform charges a monthly fee or requires upfront spend. The missing piece is not a platform problem — it is that **no real buyer has ever paid on the Gumroad/Payhip route yet**. The existing paid-customer-path test (2026-11-12) was run in **test mode through Stripe embedded checkout** (buy.stripe.com links on the live site); no funds moved, no real buyer, no withdrawal. Until a real purchase lands on a real checkout and funds are withdrawn to an account the operator owns, "paid" cannot be claimed.

---

## 2. Gumroad — official pages: gumroad.com/help/article/13-getting-paid and gumroad.com/pricing

| Item | What the official pages say |
|---|---|
| **Minimum payout** | **$100 USD** standard balance required for a payout. Some countries have higher local-currency minimums (see the country table on the help article: e.g. TWD 800 Taiwan, THB 600 Thailand, KRW 40,000 South Korea). |
| **Payout day** | Depends on the payout method: **Thursday** = US bank accounts and US debit cards; **Friday** = PayPal and creators paid through their own connected Stripe account; **Tuesday** = bank accounts in most other countries (e.g. Philippines, India, Japan, Mexico, Nigeria, South Africa, Turkey); **Wednesday** = euro accounts and accounts in Australia, Bulgaria, Canada, Czechia, Denmark, Gibraltar, Hungary, Liechtenstein, Norway, Poland, Singapore, South Korea, Sweden, Switzerland, UAE, UK. |
| **Sales fee (direct)** | **10% + $0.50 per sale** for sales through your profile or direct links. |
| **Sales fee (Discover)** | **30% flat** for sales where new customers find you through the Discover marketplace. |
| **Payout fees** | Bank payouts: no fee listed. PayPal payouts: **2% fee**. Instant payouts (US only): **3% fee**, $1–$10,000, available only to US creators with at least one completed payout and 60+ days processing with Gumroad. |
| **Payout timing** | Weekly/monthly/quarterly schedules: a sale has a **minimum 7-day holding period** in your balance before it is eligible, and a payout **covers sales made through the previous Friday (UTC)**; bank transfers then take **2–7 business days**. Daily payouts (US bank accounts only, **4+ prior payouts**, 60-day Stripe rule): covers the previous day, no 7-day hold. Instant payouts: **no 7-day hold**, own trigger, $1 minimum, no waiting for the next cycle. |

**Operational note for Ozark Prepper:** a single $6.99 test sale never reaches the $100 minimum, so a cash-out on Gumroad cannot be demonstrated with a low-priced test item. A real Gumroad cash-out needs roughly $100+ of real sales (or an eligible instant payout route, which itself requires a completed payout first). US sellers also have the option of a **Thursday** payout day for bank accounts or **Friday** for PayPal/own-Stripe rail.

---

## 3. Payhip — official pages: payhip.com/pricing, help.payhip.com/article/102-billing-and-upgrading, help.payhip.com/article/65-connecting-your-stripe-account

| Item | What the official pages say |
|---|---|
| **Fee structure** | **Free Forever: $0/month + 5% transaction fee** — all features, unlimited products, unlimited revenue. **Plus: $29/month = 2% fee.** **Pro: $99/month = 0% fee.** Paid plans differ only in the transaction fee; every plan has the same features. |
| **Payout timing** | Payhip deposits sales to the connected payment processor **immediately after a transaction is completed**. The transfer to the operator's bank then follows the processor's own schedule: **Stripe pays out to a connected bank on a daily basis by default** (changeable to weekly/monthly/manual); PayPal withdrawals follow PayPal's schedule. Payhip never moves funds directly to the bank itself. |
| **Processor fees (separate)** | PayPal and Stripe still charge their own standard fees (Stripe: 2.9% + $0.30 per transaction; PayPal standard rates). Payhip does not absorb these. |
| **Upfront spend** | None on the free plan. The only cost is the optional paid plan chosen at upgrade. |

**Operational note:** Payhip is the cheaper route for this team — with zero volume the 5% free plan is already cheap, and the 2% Plus plan ($29/mo) pays for itself quickly; at higher volume the 0% Pro plan removes the platform fee entirely.

---

## 4. Free sign-up with no upfront spend

- **Gumroad:** free to join, no monthly fee, no upfront cost. Only the percentage of real sales.
- **Payhip:** Free Forever plan is $0/month — no credit card required to start; no feature is paid. Paid Plus/Pro plans are optional and only require a card at upgrade time.
- **Both are legitimate, non-gated free paths** for a prepper brand selling PDFs/EPUBs.

---

## 5. How to test the route end to end (customer request → instant delivery → cash in hand)

The team already has a **passing test-mode customer path** on the live site (Evidence: `Ozark Prepper/Test_Mode_Operations_2026-11-13.md`, `ozark_prepper/delivery/customer_path_paid_test.log`, `ebook_receipt_paid_test.json`). The same measurement events must be re-run with a **real** checkout on the target platform:

1. **Customer request** — free lead magnet (checklist PDF) free → free checklist + paid offer shown on the sales page.
2. **Checkout on the target platform** — customer pays via the **Gumroad or Payhip checkout** (not a Stripe embedded link). Paid transaction, not simulated.
3. **Platform records** — order ID, product, amount, buyer email, timestamp from the platform (real order record, not a test flag).
4. **Funds credit** — platform balance or processor account credits the sale amount.
5. **Payout request** — request a payout to the method the operator controls (bank account linked to the Ozark Prepper Stripe account / an operator-owned PayPal account).
6. **Funds withdrawn** — funds leave the platform and land in **the account the operator owns** (account holder matches the operator/entity on record; visible on the bank statement).
7. **Reconciliation** — net revenue = sale − platform fee − processor fee − payout fee (math done by Destiny, not Neil).

**Platform-specific routing:**

- **Gumroad:** total in balance = 10% + $0.50 per sale. Weekly/monthly/quarterly = 7-day hold + Friday (UTC) sales cycle + 2–7 business day bank transfer. US bank = **Thursday** payout day; PayPal/own-Stripe = **Friday**.
- **Payhip:** sale credited to Stripe/PayPal immediately; Stripe default = **daily** bank transfer from the processor (no platform minimum payout published on the official pages).

**Timeline the team actually needs to plan for:** on Gumroad, a $6.99 sale cannot trigger a payout (below $100 minimum). The test therefore has to be planned as either (a) several small real sales accumulating toward $100, then a bank payout, or (b) the US instant-payout route (eligible only after one completed $100+ payout, 3% fee, 60-day rule).

---

## 6. Exactly what is missing to prove "paid"

1. **A real buyer paying.** A non-operator, non-team customer completes a real purchase at a real checkout on a real platform (Gumroad or Payhip). The 2026-11-12 paid test used a **simulated $6.99 transaction** — no real purchase.
2. **Real funds sitting in the platform.** A real sale credited to the Gumroad balance or Payhip-linked processor with an order record (order ID, amount, buyer) — not a test-mode artifact.
3. **A payout requested.** A payout request made to a method the operator controls, and a payout confirmation from the platform.
4. **Funds withdrawn to an account the operator owns.** The money leaves the platform and lands in a bank/PayPal account under the operator's own name/entity, confirmed on the operator's own statement. At present the paid test never reached this step — no withdrawal was ever requested or recorded.
5. **No test-mode leftovers.** Live checkout (no test toggle), no simulated transactions in the evidence trail, and the delivered product matches the order (already proven: sha256 ordered = sha256 delivered, in the 2026-11-12 test — that part passed).

**In one line:** proof of paid = **real buyer pays on a real checkout → platform records the order → funds paid out to a bank/account the operator owns → statement shows the money landed.** None of steps 2–4 have been achieved on Gumroad/Payhip yet; the 2026-11-12 test covered steps 1–2 in test mode only.

---

## 7. What is needed before any of this becomes "done"

- **Neil's yes** for any real charge and for the paid checkout going live (money rule applies).
- The existing **test-mode customer path** (test transaction, simulated payment, test-mode delivery) stays on hold; it is a dry run, not a proof.
- A real experiment on the chosen platform (Gumroad or Payhip), with real buyer + real order record + real payout + operator-owned account.
- No platform fees are avoidable on entry: Gumroad takes 10% + $0.50 per sale; Payhip takes 5% (Free Forever) or 0% (Pro $99/mo).

---

## 8. Evidence paths

- Gumroad: https://gumroad.com/help/article/13-getting-paid (payout threshold, payout days, fees, timing); https://gumroad.com/pricing (10% + $0.50 direct, 30% Discover, no monthly fee)
- Payhip: https://payhip.com/pricing (Free Forever 5% / Plus 2% / Pro 0%); https://help.payhip.com/article/102-billing-and-upgrading (pricing + payout timing); https://help.payhip.com/article/65-connecting-your-stripe-account (Stripe 2.9% + $0.30, daily default payout)
- Test-mode customer path already passed: `Ozark Prepper/Test_Mode_Operations_2026-11-13.md`, `ozark_prepper/delivery/customer_path_paid_test.log`, `ozark_prepper/delivery/ebook_receipt_paid_test.json` (test mode, Stripe embedded checkout)
- Existing Payhip storefront listings: `Ozark Prepper/Payhip_Digital_Storefront_Listings.md` (6 listings on the live site, Stripe checkout links in place)
- Status note: `Ozark Prepper_Status.md` (payment collection = Stripe key in vault, read-only, $0.00)
