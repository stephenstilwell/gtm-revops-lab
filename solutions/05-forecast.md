# Forecast reference

| Date | Booked | Commit call | Upside call | Weighted call |
| --- | ---: | ---: | ---: | ---: |
| Aug 15 | $258,612 | $1,017,252 | $1,613,820 | $1,835,690.40 |
| Sep 15 | $1,677,960 | $2,448,576 | $3,038,220 | $2,863,102.80 |

Commit adds Commit-category open ARR to Booked. Upside adds Best Case. The weighted call adds stage-probability-weighted open ARR to Booked. Each open deal contributes at most once to each call. The percentages are teaching assumptions.

## Open pipeline bridge

| Movement | ARR |
| --- | ---: |
| August 15 open | $3,336,720 |
| New to snapshot | +$436,800 |
| Won | −$976,752 |
| Lost | −$487,884 |
| Pushed out | −$507,792 |
| Retained amount change | $0 |
| September 15 open | $1,801,092 |

O008 moves from September 7 to October 5 with $48,720 prior ARR. The bridge labels observed changes in ending balance. A deal first observed and won between snapshots can add to bookings without appearing in either open balance. “New to snapshot” records presence, so check creation date or source history before asserting it was created in the period. Missing rows require source review. The SQL fixes an explicit priority for overlaps, so a deal that closes outside Q3 is treated as a date exit in this bridge.

## September call

| Evidence | Decision | Commit impact | Owner and review trigger |
| --- | --- | ---: | --- |
| C1 | Remove from Q3 forecast due to buyer's October committee | −$180,000 | Account owner checks new procurement date |
| C2 | Promote Best Case to Commit pending internal booking | +$75,000 | Manager signs the override and Finance checks September 16 |
| C3 | Retain Pipeline pending dated evidence | $0 | Rep supplies a buyer milestone by next inspection |

Submit **$2,343,576 adjusted Commit** and **$2,858,220 adjusted Upside**. C2 was already included in Upside. All decisions use September 15 evidence. Final booked ARR is $2,222,904. Using forecast minus actual, August baseline Commit was −$1,205,652, September baseline was +$225,672 and September scenario Commit is +$120,672. One scenario gives no proof of calibration or a better policy. Compare forecast errors over multiple quarters, at equal days before deadline, and segment by stage, motion and materiality before changing weights.
