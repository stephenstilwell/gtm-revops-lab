# 02 Sales data integrity and API ingestion

**Scenario** A partner feed sends five opportunity candidates. An account mismatch could assign pipeline to the wrong rep, while an ambiguous duplicate could inflate forecast coverage.

**Objective** Identify 11 issue instances across four rows and prove that a two-page export retains its final record.

1. Inspect [crm_intake.csv](../data/crm_intake.csv). Normalize domain case and whitespace, check the referenced Account, compare canonical domain, validate stage and close date, and check amount and next step. Evaluate stale dates as of August 15. Preserve the original input values.
2. Build a disposition table with source ID, issues, evidence, remediation owner and next action. Hold I001 and I002 as a group for opportunity identity review. Ask the source owner for a unique deal ID and the sales owner to confirm the right account and date. Send I003 back for account, stage and amount resolution. Ask Finance whether I005 is a malformed deal or a credit event that belongs in a different workflow.
3. Build a paginated client around a `fetch(path)` callable. Keep the query locator opaque, detect repeated cursors, and validate that the transport only accepts relative Salesforce paths. In the training org, reconcile count and unique IDs after the export. In a real incremental pipeline, add a stable watermark, replay window, idempotent upsert and deletion handling.
4. Run `python -m revops audit` and `python -m revops api`. Compare with [operations.py](../revops/operations.py) and [integration.py](../revops/integration.py).

**Check** Issues per failed row are 1, 4, 5 and 1 for I001, I002, I003 and I005. I004 is clean. The final API record is Cairn Logistics. Explain why passing schema validation and passing commercial identity review require separate decisions.
