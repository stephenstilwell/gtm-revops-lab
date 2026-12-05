# 10 Territory design, quota and sales capacity

**Outcome** Show whether a target is feasible from both headcount and pipeline, and design an effective-dated account migration. Start with [lab 06](06-planning.md) and the Q4 plan in the [lifecycle case](../cases/lifecycle.md).

1. Reconcile the Q3 allocation pool and rep quotas. Explain quota versus target, productivity, sizing potential and pipeline coverage. Review the Q4 planning assumptions in [capacity.csv](../data/lifecycle/capacity.csv).
2. Calculate monthly full-ramp productivity scaled by attainment and monthly ramp. Sum by rep. Separately estimate demand as qualified pipeline ARR times win rate. Use the smaller bound for each territory. Compare `python -m revops capacity` with `python -m revops capacity --hire-delay`. Show the allocation of the shortfall and which lever can actually move a constrained territory.
3. Simulate the November 1 boundary change in SQL or Python using the existing Accounts and September snapshot. Produce lists of affected accounts, ongoing deals to protect and explicit exceptions. Compare with `python -m revops territory-transition`. Keep the scenario's dated planning cut and do not assume September-stage records will be unchanged in November. Explain how ownership changes flow to routing, forecast rollups, quota assignment and credited sales.
4. Write a leadership memo with a base case, downside case and one action per constraint type. State what would make pipeline conversion assumptions misleading. Gate the transfer on approved assignments, effective dates and independent totals before and after.

**Interview prompt** The CEO asks why increasing quota won't close the gap. Which assumption would you validate first and why?

See the [capacity solution](../solutions/10-capacity.md) after finishing.
