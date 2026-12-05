# Investigation workflow reference

Begin with billing, renewal and baseline capacity requests. The baseline shortfall gives the model a reason to request the delayed-ramp scenario. The full replay exercises both calls and four independent actions.

```console
python -m revops investigate --requests examples/investigation-requests.json --proposals examples/investigation-proposals.json
```

| Draft | Evidence and amount | Reviewer |
| --- | --- | --- |
| Hold O014 invoice release | October 31 stale approval, $37,800 expected installment | Deal Desk |
| Review INV-013B | October 31 duplicate installment, $41,372 disputed | Billing |
| Resolve O031 | September 30, 2026 unresolved outcome, $24,624 opening exposure | Customer Success |
| Review the delayed ramp | Q4 planning scenario, $599,000 target gap | Sales Planning |

All four drafts should remain pending human review. The billing reviewer still determines which invoice remains valid. Finance decides whether any booking correction is necessary. CS confirms extension or churn evidence with Legal. Sales Planning assesses the operational feasibility of a ramp or coverage change.

Use $507,000 against delayed-ramp evidence and expect an amount mismatch. Cite the renewal tool for O014 billing and expect an unsupported action or evidence response. A proposal to hold a clean invoice with the correct amount still fails its action predicate. Keep structured results and prose review together because a reference to the right cents does not validate a narrative explanation. A monitoring measure is rejected proposals divided by all structurally valid proposals, segmented by rejection reason. Track unsupported statements separately through human review.
