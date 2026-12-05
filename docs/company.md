# Meridian Relay operating brief

Meridian Relay sells vendor compliance software on annual and multi-year subscriptions. A buyer typically identifies a compliance gap, runs a security evaluation, then negotiates scope and payment terms. Sales owns the opportunity and its next step. Deal Desk approves deviations before signature. RevOps maintains pipeline definitions and snapshots. Finance reconciles bookings and publishes approved payouts.

The board wants a Q3 2025 forecast, a defensible territory plan, and a quarter-close ledger. Four reps cover Growth and Enterprise across the Americas and EMEA. The EMEA Growth rep is ramping at 75%. Some opportunities slip into Q4, and a CRM intake feed has conflicting identifiers. A VP wants exceptions summarized before the forecast meeting.

## Commercial definitions

| Concept | Meridian Relay policy |
| --- | --- |
| Quarter | July 1 inclusive to October 1 exclusive. October 1 is the final reporting snapshot. |
| Booked ARR | Annualized net subscription amount for a Closed Won opportunity whose actual close date falls in the quarter. Open deals carry projected ARR. Expansion rows represent incremental ARR. |
| TCV | Net subscription value over the term plus one-time services. Cash collection and accounting revenue recognition follow separate schedules. |
| Win rate | Closed won count divided by won plus lost count in the period. A zero denominator yields an undefined result. |
| Coverage | Open in-quarter ARR divided by remaining quota after booked ARR. If the remainder is zero or negative, mark coverage as undefined. |
| Forecast | Snapshot-specific, quarter-bounded calls. Forecast category and percentage are derived from stage for this lab. |
| Quota | $1.8M company target allocated by territory potential times ramp percentage. |
| Compensation | Each eligible deal credits 100% of its ARR to its booked owner in this dataset. Apply 8% through quota and 12% to the portion above quota. Aggregate before rounding to cents. |
| Scope | USD only, four single-owner territories, and one quote per opportunity. Plans and operational roles are fictional. |

## Lifecycle and system boundaries

Account is the company, Contact represents a person, and Opportunity tracks a distinct commercial motion. A lead can convert to an Account, Contact, and optionally an Opportunity after qualification. A second opportunity on the same account may be valid. Use external IDs for deterministic import matching and domain flags for human review.

The quote turns product units and terms into an approval request. CRM stages track buyer progress. Snapshots preserve what the team knew at each review date. A close-date edit changes current pipeline, while the prior snapshot still records the earlier expectation. Finance owns financial posting and payment decisions.

The generated warehouse contains canonical accounts, reps, opportunities, quotes and snapshots. The intake table is an untrusted staging area. The quote approval export is a single exercise fixture interpreted at the August review, with no approval event history. Origination, expansion timing, legal approvals, and actual contract accounting are simplified to keep quarter-close attribution inspectable.
