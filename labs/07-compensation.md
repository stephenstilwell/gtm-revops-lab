# 07 Sales compensation and dispute resolution

**Outcome** Reconcile a baseline payout and correct a disputed statement without changing the booking history. Use [case D](../cases/quarter-close.md#d-compensation-dispute--october-3). Allow 75 minutes.

## 1. Build a baseline statement

Select eligible final-Q3 opportunity IDs, booking dates, reps and ARR. Aggregate credit by rep and join to quota. Compute attainment, base payout and accelerator payout. Cover zero credit, a dollar exactly at quota, and credit above the threshold. Use `python -m revops payouts` to verify after calculating manually. Tie total credit to the independent Finance report.

## 2. Investigate the disputed booking

Draw the timeline for booking, owner change, plan exception and statement freeze. Decide which evidence controls. Build an original and corrected statement for each rep with credit, quota, attainment, and rates. Show signed credit and payout deltas. Reconcile at rep and booking level and explain why total payout can change while total credit stays fixed.

## 3. Prepare an approval packet

Create an adjustment record with booking ID, source versions, effective date, statement version, deltas, reason and a stable adjustment key. Assign an approver and someone responsible for payout release. Explain how a rerun before release and an adjustment after payroll would be handled differently. Keep the original statement accessible and show evidence that nobody was paid twice.

**Interview prompt** A VP asks for all commission to follow the current Opportunity Owner. What evidence do you request, and what do you do if the plan or side agreement is ambiguous?

Compare with the [compensation solution](../solutions/07-compensation.md).
