# Commercial and executive reporting reference

**Reporting freeze** October 1, 2025. Q3 close dates are July 1 inclusive to October 1 exclusive. Use one opportunity per snapshot. The final quarter books $2,222,904 against $1,800,000 quota, or 123.5%. The 47 wins and 37 losses yield 56.0% count win rate. A weighted average across territories must use their opportunity counts.

| Territory | Booked ARR | Wins | Losses |
| --- | ---: | ---: | ---: |
| Americas Enterprise | $828,648 | 12 | 10 |
| Americas Growth | $288,864 | 10 | 11 |
| EMEA Enterprise | $879,744 | 16 | 5 |
| EMEA Growth | $225,648 | 9 | 11 |

The hypothetical live view totals $2,347,904. Subtract $75,000 for the October close and $50,000 for the duplicate Q3 product join. The frozen report reconciles to $2,222,904. A product-level report must aggregate lines at Opportunity grain before joining, or use a trusted header amount once per Opportunity. Equal ARR on two deals is valid.

```sql
SELECT COUNT(*) AS wins, SUM(amount_cents) AS booked_cents
FROM snapshots
WHERE snapshot_date = '2025-10-01'
  AND close_date >= '2025-07-01' AND close_date < '2025-10-01'
  AND stage = 'Closed Won';
```

On September 15 company coverage is $1,801,092 open divided by $122,040 remaining quota, or 14.76×. The small denominator makes company coverage large. For a territory with no remaining gap, show booked attainment and open pipeline separately and mark coverage undefined. EMEA Enterprise finished just under its $884,411.69 quota despite the company exceeding target. A company aggregate can conceal regional follow-up needs.

**CFO decision** Release the frozen Q3 bookings pack after Finance signs the two reconciled exceptions. Publish any confirmed late Q3 correction as a new version with a dated bridge. **CRO decision** Have Sales Ops pilot a weekly buyer-milestone review on material Commit deals during October, and evaluate whether late slips decline by the November operating review. The companion [forecast solution](05-forecast.md) supplies the variance and movement evidence.
