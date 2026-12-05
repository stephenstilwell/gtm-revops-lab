# Data governance reference

| Source | Finding and disposition |
| --- | --- |
| I001 | Duplicate intake domain. Hold for source deal identity even though A001 matches. |
| I002 | Duplicate domain, canonical account mismatch, stale close and missing next step. Quarantine. Sales verifies the buyer and close milestone. Partner Ops resolves the source identifiers. |
| I003 | Unknown account and stage, invalid close date and amount, and missing next step. Quarantine pending source correction and Sales validation. |
| I004 | Passes structural checks. Advance to reviewed staging. Require a confirmed opportunity key and Sales authorization before write. |
| I005 | Negative amount. Quarantine. Finance decides whether this is a mislabeled credit event or a source error. |

Four rows produce 11 issue instances. A domain identifies a candidate Account, and multiple real opportunities can share it. The Account master governs canonical IDs, Sales owns the deal event and next step, and Finance confirms booked ARR. Write the expected contracts in a field mapping with data type, allowed states, provenance, owner and rejection behavior.

Store raw submissions with arrival timestamps, tenant and batch IDs, and a content hash. Use `(tenant, source_id)` as the intake identity assuming uniqueness within tenant, and preserve source versions or collisions separately. An identical retry reuses the prior disposition. A changed payload under the same identity enters conflict review unless a verified upstream version advances. Persist a decision ID and a candidate write ID before writing. Use an approved stable external opportunity key for an upsert when available. If a write succeeds but acknowledgement fails, reconcile by that key before marking complete. Without a key this batch remains review-only. Restrict quarantine access to named reviewers and preserve event history according to agreed retention.

Pause publication from the feed, open an incident within four business hours of detection, and log a decision by the corresponding time on the next business day under the team's calendar. Reject the request to include I002 in coverage without evidence. Report distinct quarantined identities divided by distinct received identities for the batch, and age from first quarantine timestamp measured over business hours. Retries must not inflate either count.

The REST replay returns three distinct IDs, ending with Cairn Logistics. On transport timeout retry the same read with bounded backoff or restart the query and deduplicate by ID. Repeated cursors are a contract failure. In a live incremental process, commit the checkpoint after durable storage, retain an overlap window, and handle deletion or merge events.
