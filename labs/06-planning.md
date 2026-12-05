# 06 Territories and quotas

**Scenario** Leadership sets a $1.8M target and wants a transparent allocation. Account count is equal across territories, but opportunity potential and ramp differ.

**Objective** Route 72 accounts, allocate the exact quota pool, and quantify a ramp change.

1. Route by region then by employee count. Enterprise begins at 1,000 employees. Test 999, 1,000 and an unsupported region. Trace each assignment to the matching rep.
2. Aggregate modeled addressable ARR by territory. Multiply potential by rep ramp. Allocate the pool proportionally, floor to cents, then award remaining cents to the largest fractional entitlements using rep ID to break ties.
3. Run `python -m revops plan`. Recompute using 100% ramp for EMEA Growth in a scratch calculation with `allocate_quota`. Explain the change for that rep and the offset to the other territories.
4. Write a planning note describing what the model needs to know about account workload, demand, rep capacity and ownership transition dates. Use a clear effective date for any proposed ownership change so historical credit stays attributable.

**Check** R3 receives $61,054.46 at 75% ramp. Quotas sum to exactly $1,800,000 under either ramp assumption. Raise a review exception for an unknown region and confirm that an account cannot belong to two territories under the rules.
