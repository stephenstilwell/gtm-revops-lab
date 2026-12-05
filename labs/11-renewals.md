# 11 Retention, renewals and expansion

**Outcome** Build a dated operational renewal queue, publish a cohort bridge and distinguish expansion from renewal value. Use the retention section of the [lifecycle case](../cases/lifecycle.md).

1. Join originating wins to their quote terms and calculate end dates. Create a renewal calendar with 90-, 60- and 30-day checks. Each row should carry account, contract, owner, ARR exposure, date, next action and documented risk. Identify the one case that still requires a decision at the cut.
2. Bridge starting ARR to renewal base, contraction, churn, pending exposure and expansion. Use the same starting cohort when computing gross revenue retention (GRR) and net revenue retention (NRR). Compute confirmed rates, then a sensitivity where the pending deal renews flat. Explain how the metrics would change if a reader interpreted provisional reduction as confirmed churn.
3. Run `python -m revops renewals`. Trace O013 across quotes, billing and renewal, and explain what evidence is needed to tie those events causally. For O016 draft separate renewal and expansion booking lines. Define how CS and Sales share responsibility without doubling ARR.
4. Write a renewal review brief with a resolution deadline for O031, signed evidence required to change the status, and the plan for updating the published version. Propose who owns expansion discovery and when an expansion should become a separate qualified opportunity.

**Interview prompt** NRR improved while GRR fell. What can the board infer, and what does it need to see before deciding whether retention is healthy?

Compare with the [renewals solution](../solutions/11-renewals.md).
