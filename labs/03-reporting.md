# 03 Commercial reporting

**Scenario** The CFO needs quarter-close bookings and the VP of Sales needs a territory summary. Joining three snapshots together by opportunity ID alone will multiply dollars.

**Objective** Produce a four-territory quarter report, document metric denominators, and reconcile independently to booked ARR.

1. Open `build/lab.sqlite` in a SQLite client or Python. Confirm uniqueness of `(snapshot_date, opportunity_id)`. Join to the Opportunity and Rep grains and filter to one snapshot before grouping.
2. From the October 1 snapshot, use the half-open close date window July 1 to October 1. Calculate won ARR, open ARR, wins and losses using conditional aggregates. Add count-based win rate with `NULLIF(wins + losses, 0)` and per-territory coverage using the plan quotas.
3. Run an independent deal-grain query with just snapshot and close filters. Inspect one closed won row and use its quote to recompute booked ARR. In Salesforce, build an Opportunities report grouped by owner with explicit closed-won and close-date filters. Document why the training org's small live report and the synthetic warehouse will have different totals.
4. Compare with [quarter.sql](../sql/quarter.sql) and run `python -m revops report --as-of 2025-10-01`.

**Check** Four territory rows sum to $2,222,904. Re-running at August 15 gives $258,612 booked ARR. Explain why the amount represents annualized subscription bookings, and why using TCV or omitting the snapshot filter changes the CFO's metric.
