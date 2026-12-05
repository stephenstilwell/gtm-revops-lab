# Q3 operating packet

These are exercise injects. Use the effective date listed in each case. The baseline CSVs and reference commands retain their original values.

## A. Salesforce release incident · September 8

Two new reps can see Approval Status on shared Opportunities. Rep A can edit it through an integration client even though the page layout hides the field. Rep B cannot open an unshared Opportunity owned by another region. Deal Desk wants one task per approval cycle, including when a rejected deal is resubmitted. The current rule fails an unrelated edit on a legacy Proposal with a blank Next Step. The integration team uses a nightly field update and cannot pause all writes during rollout.

Sales leadership wants the control live before the next review. You own the release recommendation. Identify which behavior is expected, reproduce the unexpected behavior, and document a rollout and backout plan.

## B. Partner feed incident · August 15

Five candidate deals arrived on a new feed. After a timeout the partner resent the same batch byte for byte. Source IDs are stable across retries for this batch. The partner cannot yet guarantee ID uniqueness across tenants. There is no source opportunity key suitable for matching existing CRM opportunities. I001 and I002 share a normalized domain. I002 references an Account with a different canonical domain. A manager asks you to accept I002 before the coverage meeting.

Determine which rows should reach a reviewed staging queue and what evidence is needed before any CRM write. Assume a four-business-hour triage SLA and one business day for a remediation decision. Partner Ops owns source correction, Sales owns deal identity and dates, and RevOps owns replay.

## C. Forecast call · September 15

Start with the stage-derived Commit call. A manager sends three items before the meeting, authenticated for the purposes of this exercise:

| Deal evidence | Amount | Baseline category | Fact available on September 15 |
| --- | ---: | --- | --- |
| Scenario C1 | $180,000 | Commit | Buyer confirmed procurement committee moved to October 8. |
| Scenario C2 | $75,000 | Best Case | Signed order received on September 15, countersignature and booking confirmation pending until September 16. Manager verified buyer budget and purchasing authority. |
| Scenario C3 | $125,000 | Pipeline | Rep says the buyer is confident. No dated next milestone or evidence of approval. |

The three rows represent slices already present in the category totals. They are scenario stand-ins, so they have no warehouse opportunity IDs. Operating convention for this exercise allows verified buyer-signed orders pending internal booking in Commit after manager sign-off. It requires Finance confirmation for Closed. Keep a dated adjustment log with the old and proposed category and the owner.

## D. Compensation dispute · October 3

Treat this as a standalone miniature ledger. All figures are USD. Finance booked D101 for $50,000 ARR on September 29 and approved the booking. Rep A had $90,000 in eligible Q3 ARR already and rep B had $70,000. Each has a $100,000 quota. The initial statement credited all $50,000 to A.

The written Q3 plan credits 100% of ARR in aggregate across reps. A signed exception approved before booking assigns 60% to the originating rep A and 40% to the closing rep B. The CRM owner changed to B on October 2. Finance has frozen the original statement but has not sent it to payroll. Use the approved exception effective September 29. The policy pays 8% through quota and 12% above quota. Corrections after freeze require a versioned adjustment, approver and trace to original source evidence.

## E. Executive review · October 2

The CFO wants Q3 bookings and quota attainment. The CRO wants to know whether to change the forecast inspection cadence for Q4. The CRM live report run October 2 includes a $75,000 booking with an October 1 close date, and a September $50,000 deal appears twice after a product-line join. These are conceptual discrepancies for you to quantify against the Q3 baseline. The October 1 warehouse snapshot is the reporting freeze. If a late correction truly belongs to September, Finance approves a new publication version and preserves the original.

Both leaders have five minutes. Give each one clear action and use an appendix to show the reconciliation.
