# 09 Deal desk and quote-to-cash operations

**Outcome** Release a correctly approved quote to Billing, detect duplicate or invalid first installments and explain what hits bookings, billing, cash and Finance's revenue schedule. Use the billing section of the [lifecycle case](../cases/lifecycle.md).

1. Recalculate O002 and O013 from annual unit price, seats, term, discount, services and payment terms. Map quote version, signed order, booking, invoice, cash application and revenue schedule. Name the authoritative system, grain and owner for each. Calculate first installment and due date independently.
2. Build a release checklist for O014. Test discount boundaries, approval on the wrong quote version, and replay after a timed-out invoice response. Decide when to hold and when to ask Finance to correct a published booking. Use an immutable order version and stable installment key. Describe how a revised order is approved and how a billing correction is linked.
3. Run `python -m revops quote-to-cash` and reconcile to the CSV. For O012 calculate open receivables and days past due at cut. For O013 calculate the exposure from issuing both invoices and determine your first action. Keep the case ledger's invoice-grain rows separate from the opportunity-grain booking base.
4. Write a handoff with incident severity, accountable owner, evidence, decision and release criteria. Propose an operational metric for duplicate installments and another for overdue balances. Explain which failures a pre-release control can prevent and which need detective reconciliation.

**Interview prompt** CRM reports a $128,840 booking contract value. Billing issued $46,280 and received it. What numbers does leadership receive, and what do you ask Finance to verify?

Check your decisions against the [quote-to-cash solution](../solutions/09-quote-to-cash.md).
