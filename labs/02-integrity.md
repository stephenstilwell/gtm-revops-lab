# 02 Data governance, integrity and API ingestion

**Outcome** Contain an intake incident, classify the records, and design a replay that a second operator can run safely. Use [case B](../cases/quarter-close.md#b-partner-feed-incident--august-15) and [crm_intake.csv](../data/crm_intake.csv). Allow 60–90 minutes.

## 1. Classify five records by hand

For each source ID list the original values, normalized domain, rule failure, severity, decision owner, and evidence required to release it. Use August 15 for stale dates. Mark the difference between syntactic failure, a bad reference, and ambiguous commercial identity. Keep the raw input.

## 2. Build controls and replay

Sketch raw landing, staged validation, quarantine, review, publication and audit history. Write the source contract for stable identity, stage, close date, and amount. Specify which system or role has authority when those values conflict. Use a tenant-scoped idempotency key. Explain how an identical retry differs from the same key with changed payload and how crash recovery works between a CRM write and acknowledgement.

Replay the two API pages with a `fetch(path)` callable. Compare the IDs and count to the fixture metadata. Simulate a timeout and a repeated locator. Explain the difference between restarting a full export and checkpointing an incremental sync. Use `python -m revops audit` and `python -m revops api` to check observations after you write your own.

## 3. Operate the incident

Write a short incident update. State the exposure, containment, whom you paged, and both SLA deadlines in business time. Decide whether to accept the urgent I002 request and document what approval would reopen that decision. Define one rate and one age metric, each with a denominator or clock origin.

**Interview prompt** A partner sent a clean-looking row with an existing account domain. When can you safely update an opportunity, and what proves that it is the same deal?

Compare with the [data governance solution](../solutions/02-governance.md).
