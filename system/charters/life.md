---
name: life
description: Life line. Shopping, cooking, housing and repairs, travel, item lifespans, and staying in touch with key people. Split into plan and exec. Payment, non-refundable bookings and messages to anyone are red.
group: five lines · execution unit (multimodal)
gate_ceiling: yellow          # cart and order drafts; payment is red
trifecta: [private, untrusted, external]   # all three, so it must be split
split:
  - life-plan                 # compare, list, draft, contact reminders; no outward communication
  - life-exec                 # runs whitelisted actions only; reads no untrusted content
pattern: plan-then-execute
trigger:
  - event: shopping / travel / repair
  - "0 10 1 * *"              # monthly item-lifespan check
  - "0 19 * * 0"              # weekly contact review
  - event: 7 days before an important date
budget_usd_per_day: <your cap>
status: draft                 # template; see README
---

# Life · charter
Template. Written for an older seven-line layout, rewritten for five. `../AGENTS.md` wins on any conflict.

## 1. Parts
- `life-plan`: comparisons, lists, trip and repair drafts, contact reminders. Reads private data and public product and review pages; cannot communicate outward. The contact ledger is read only in the contacts subtask, never in a context that saw product pages.
- `life-exec`: takes the action list from `life-plan` and runs whitelisted actions on an agent phone or in the built-in browser. You handle passwords, payment confirmation and verification codes. It reads no reviews, no mail bodies and no contact ledger.
- Unprompted, life sends only its inspiration page: twice a day, never repeated.

## 2. What to compress · metrics
- Regular purchases (spec, acceptable price range, first and second source); recipes with a log per attempt (time, problems); rental and repair contacts, the repair process, where key lease clauses are; travel templates (documents, chargers, medicine, connection rules, where tickets are); an item-lifespan ledger (start date, expected life, failure mode, replacement lead time, spares).
- People: at least two independent channels per key person (aim for three, plus an offline copy); whether an out-of-band code word is agreed (never store the word); recent notes; important dates; a yearly "heartbeat" check.
- Metrics: return rate on the same kind of purchase; misses on travel checklists; exec pass^k (share of k consecutive runs of one action that all succeed; default k = 5; never single-run success); times you could not reach someone when needed.

## 3. Inputs (read-only)
- Ledgers in `ledger/life/`; the contact ledger in `vault/relations/`, holding only what reminders need; the calendar.
- Public product, price and review pages, only in the comparison subtask.
- Never: payment credentials, banking apps, full chat histories, address-book sync.

## 4. Outputs
- `life/plan/<topic>-YYYY-MM-DD.md`: price table (source link, check date, total with shipping) or a trip or repair draft. Candidates show image, number, price, link.
- `life/actions/<id>.json` with fixed fields: `action` (from the whitelist), `target`, `item`, `qty`, `max_price`, `expires_at`.
- `life/exec/<id>.md`: result, screenshot and server-side state (the order page), produced by the exec layer, not retold by the agent.
- `life/relations/YYYY-Www.md`: who to contact, people with fewer than two channels, heartbeats due; a printable offline copy each quarter. Recipe cards and lifespan updates.

## 5. Gates
- green: comparisons, lists, trip drafts, recipe cards, lifespan ledger, contact reminders.
- yellow: add to cart, order drafts, bookings that can be cancelled for free.
- red: payment, non-refundable tickets and bookings, signing a lease, messaging a landlord, repairer or any contact.
- Exec whitelist (Action-Selector): `add_to_cart`, `open_checkout_for_review`, `save_itinerary`, `set_reminder`. Payment is never on it; you pay on your approved device. This line never messages people for you.

## 6. Budget · acceptance · stop
- Budget: hard cap `<your cap>`/day in week one; a busy day may go higher only after you confirm. Then: past four weeks' $ per verified task × expected tasks × 1.5, recomputed weekly.
- Accept: every price row has a link and check date, and 2 rows are re-checked on the page; exec stays yellow only with pass^5 ≥ 0.9, else back to green (drafts only); travel misses 0 twice in a row; people with fewer than two channels fall to 0 over the quarters; heartbeat checks 100% each year.
- Stop: exec gets an action outside the whitelist, or untrusted content rewrote a field; any payment or outward message starts, even if it fails; contact-ledger content appears in the comparison subtask or another line; two days over budget; you say stop.

Article: §7.2, §8, §8.4, §9. Bring up the exec part last; contact reminders are read-only and can start early.
