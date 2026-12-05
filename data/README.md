# Data dictionary

All people, companies and identifiers are synthetic. Dates are calendar dates stored in ISO format. Columns ending in `_cents` are integer USD cents. Basis points divide by 10,000. The raw intake amount is text in USD dollars.

| CSV | Grain and keys | Field meanings |
| --- | --- | --- |
| reps | One row per rep. PK `rep_id`. | Name, assigned territory, and effective planning ramp percentage. |
| accounts | One row per account. PK `account_id`. Canonical domain is unique. | Name, reserved `.example` domain, region, employees, and modeled addressable ARR potential. |
| opportunities | One row per opportunity. PK `opportunity_id`. FKs to account and rep. | Creation date, New or Expansion motion, and a sample next step. |
| quotes | One scenario quote per opportunity. PK and FK `opportunity_id`. | Seat count, annual unit list price, discount, term months, one-time services, payment days, custom terms flag, and pipe-separated approved departments. |
| snapshots | One opportunity per snapshot date. Composite PK `snapshot_date, opportunity_id`. | Stage as observed, expected or actual close date, and projected or booked ARR. Later snapshots include opportunities created after August 15. |
| crm_intake | One inbound candidate per source key. PK `source_id`. | Submitted domain and account ID, free-text stage, close date, amount and next step. Malformed, stale and conflicting rows are intentional. |

There are 72 accounts, 144 opportunities and three snapshot dates. The seed and generation rules are in [revops/data.py](../revops/data.py). A duplicate domain is a review signal. The feed lacks a source opportunity key with which to make an automatic merge decision.

## Lifecycle case overlays

The files under `data/lifecycle/` are curated case inputs. The generator preserves them, and their joins use the baseline deal and rep IDs.

| File | Grain and meaning |
| --- | --- |
| orders.csv | First-installment invoice or an uninvoiced order case row, joined to the Q3 deal by opportunity ID. Versions refer to signed and approved quotes. The approval list belongs to the approved version. Cash applied is cumulative to the cut. |
| renewals.csv | One outcome per originating opportunity in a selected annual renewal cohort, with signed or approved evidence date where resolved. Renewal amount is retained base ARR. Expansion amount is incremental ARR. Pending exposure stays on the original contract. |
| capacity.csv | One Q4 planning assumption set per rep. Percentages are whole percentages, full-ramp productivity is monthly, and qualified pipeline is a quarter total. |

See [case conventions](../cases/lifecycle.md) for dates and scope. The training-org [seed files](../salesforce/seed) are a subset and preserve the same account and opportunity keys.
