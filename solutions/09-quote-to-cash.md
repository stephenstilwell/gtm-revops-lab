# Quote-to-cash reference

| Deal | Booked ARR | TCV | First annual installment | Action |
| --- | ---: | ---: | ---: | --- |
| O002 | $41,280 | $128,840 | $46,280 | Clean. $46,280 applied by cut. Future service periods have separate billing and recognition treatment. |
| O012 | $26,316 | $31,316 | $31,316 | $6,316 remains unpaid, 10 calendar days past the October 21 due date. Verify cash application and contact the customer. |
| O013 | $39,372 | $41,372 | $41,372 | Net 60 from September 25 yields November 24. Two matching installments create $41,372 of duplicate invoice exposure. Hold collections on the duplicate until Billing verifies the valid document and remedy. |
| O014 | $37,800 | $37,800 | $37,800 | Hold release pending version-two Sales and Finance approvals and Finance review of booked status. |

For O002 the contracted subscription is $123,840 over three years. Services account for $5,000 of TCV and the first bill. Finance owns the recognition schedule and validates service obligations and dates. Annualized bookings and invoices answer different operating questions.

Use a quote version ID with immutable pricing and approvals, then persist an installment key such as `(signed_order_id, signed_version, period_index)`. Use that key in both the billing request and reconciliation. After a timeout query by key before retrying. On duplicate issuance suppress collection on the disputed document, confirm which was delivered and whether cash was applied, and use the approved cancellation or credit process. Finance owns any correction to the published booking pack. Track duplicate distinct installment groups over attempted installments and aging by outstanding invoice balance. A payment status or account credit cannot authorize a quote.
