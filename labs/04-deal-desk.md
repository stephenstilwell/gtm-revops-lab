# 04 Deal scoping and deal desk

**Scenario** A Growth account requests 100 seats at $240 per seat annually. Procurement wants 10% off, a 24-month term, $5,000 implementation and net 60. Legal terms are standard.

**Objective** Calculate three amounts, route three boundary cases and describe the approval record required to release a quote.

1. Capture product, seats, term, billing frequency, payment days, implementation scope, signer, and any nonstandard language. Meridian Relay prices annually. ARR is seats times annual unit price times one minus discount. Subscription contract value scales net ARR by term months divided by 12. Add one-time services for TCV.
2. Route above 10% discount to Sales. Add Finance above 20% discount or beyond net 45. Add Legal for custom terms or terms over 36 months. Any missing required approval keeps the quote pending. Test 10% versus 10.01%, net 45 versus net 46, and 36 versus 37 months.
3. Run `python -m revops desk`. Choose one pending deal and write an internal approval request with the scope, ARR, TCV, deviation, and requested decision. Explain how a quote change would invalidate approval on a previous version. With the Salesforce Flow lab, show how the transition into Pending generates one review task.
4. Compare your implementation with [policy.py](../revops/policy.py). Even where discount is attractive, calculate the impact of delayed payment and ask who has authority to accept the trade-off.

**Check** The request yields $21,600 ARR, $43,200 subscription value and $48,200 TCV. Finance alone is required for the base case. Increasing the discount to 20.01% and enabling custom terms requires Sales, Finance and Legal.
