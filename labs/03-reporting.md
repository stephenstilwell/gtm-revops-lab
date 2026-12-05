# 03 Commercial and executive reporting

**Outcome** Publish a reconciled scorecard and give the CFO and CRO separate decisions. Use [case E](../cases/quarter-close.md#e-executive-review--october-2). Allow 75 minutes.

## 1. Establish the grain

Inspect the snapshot key in [schema.sql](../sql/schema.sql). Choose the October 1 snapshot and filter to the half-open Q3 close window. Explain why the snapshot date and close date serve different purposes. Compute territory booked ARR, wins and losses. Compute company win rate from total counts and company attainment from total quota. Distinguish bookings, TCV, recognized revenue and cash.

## 2. Reconcile and investigate

Write a second query at opportunity grain without joining any product detail. Sample one booked deal and tie its ARR to a quote. Explain how a product join could cause duplication and why `SUM(DISTINCT amount_cents)` would drop different deals with equal value. Quantify the two live-report discrepancies in the case and show a signed bridge from the hypothetical live total to the frozen total. Run `python -m revops report --as-of 2025-10-01` after building your query.

Calculate coverage as of September 15 using the [company policy](../docs/company.md). Decide what to show when the quota remainder is already covered by bookings. Investigate one territory that looks materially different from the company aggregate.

## 3. Present the decision

Publish a one-page brief with as-of date, metric definitions and sign-off. Give the CFO a release or hold decision and the CRO a Q4 operating action. Identify an owner and review date for each. Add an appendix with the independent query, reconciliations, and the versioning policy for a late correction.

**Interview prompt** The CFO and a Salesforce dashboard disagree by $125,000. Walk through how you isolate timing differences from grain errors.

Compare with the [executive reporting solution](../solutions/03-reporting.md).
