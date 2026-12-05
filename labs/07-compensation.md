# 07 Sales compensation

**Scenario** Sales challenges a commission statement. Finance needs an auditable path from a booking through rep credit to payout.

**Objective** Reconcile all rep credit to booked ARR and explain marginal accelerators with a hand calculation.

1. Use final Q3 Closed Won opportunity ARR and the owner recorded on the opportunity. Exclude open, lost and October deals. Group by rep, then join to quotas with zero for reps without credit.
2. Compute attainment as credit divided by quota. Calculate payout as 8% through quota and 12% above quota. Round once at the rep-quarter payout level using half-up rounding. On $125,000 credit and $100,000 quota, the first $100,000 earns $8,000 and the next $25,000 earns $3,000.
3. Run `python -m revops payouts` and compare with the October report. Produce a rep statement with the eligible opportunity IDs, credit, attainment and payout. Use the ledger command for totals and query the snapshot and opportunity tables for detail.
4. Draft a dispute record for a hypothetical owner transfer shortly before close. Include source evidence, plan version, effective date, disputed amount, reviewer and decision. Specify who can approve an adjustment and how to preserve the original payout history.

**Check** Total credit is $2,222,904. The example payout is $11,000. Test zero credit and exactly-at-quota credit. Describe why a calculation rerun and a payment posting need distinct idempotency controls.
