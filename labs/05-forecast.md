# 05 Forecasting and weekly inspection

**Outcome** Build a snapshot-based forecast, reconcile pipeline movement, and defend a management call using only information available on the meeting date. Start with [case C](../cases/quarter-close.md#c-forecast-call--september-15). Allow 90 minutes.

## 1. Calculate the baseline

At each of August 15 and September 15, compute booked ARR, open amounts by category, Commit, Upside and weighted calls. Use one snapshot and the Q3 close window. Write the formula for each and show why simply summing every amount plus bookings can double count. Use [policy.py](../revops/policy.py) for stage definitions.

## 2. Reconcile the movement

At opportunity grain, bridge August 15 in-quarter open ARR to September 15 in-quarter open ARR. Partition changes into deal arrivals, pushed or pulled dates, won, lost, retained and resized. Identify any records that vanish and flag them for source review. Compute an independent ending total. Then use `python -m revops bridge` and compare with the [SQL reference](../sql/pipeline_bridge.sql). Explain why this bridge measures open pipeline balance rather than missed bookings.

## 3. Run the forecast meeting

Freeze your September baseline. Log each case adjustment with dated evidence, previous and proposed category, owner and review trigger. Submit a point call and describe the upside you would communicate. Reveal October 1 afterward, calculate signed forecast errors, and explain the limits of comparing calls at different horizons. Propose a calibration check that compares cohorts at the same number of days before quarter close.

**Interview prompt** Your Commit is falling while booked ARR is rising. What questions help distinguish healthy conversion from a deteriorating forecast?

Compare with the [forecast solution](../solutions/05-forecast.md).
