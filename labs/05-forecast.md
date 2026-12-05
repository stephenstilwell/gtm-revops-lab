# 05 Pipeline forecasting

**Scenario** The VP asks how much Q3 the team can call and what changed between August and September.

**Objective** Produce three calls for two snapshots, identify a slipped deal, and calculate a signed forecast variance against actuals.

1. Use the stage map in [policy.py](../revops/policy.py). Sum mutually exclusive category amounts. Commit call is Closed plus Commit. Upside adds Best Case. Weighted call adds Closed to probability-weighted open ARR, rounding once. Categories are stage-derived for the baseline. Managers may use buyer evidence to challenge these calls.
2. Run `python -m revops forecast --as-of 2025-08-15` and again for September 15. Explain why a later forecast can be less accurate even as booked ARR grows. Compare each call to final actuals and use a consistent error sign, forecast minus actual.
3. Run `python -m revops slippage`. Trace O008 from the August snapshot to the final snapshot. Slippage here means an open deal targeting Q3 at the prior snapshot with a Q4-or-later close date in the later snapshot. Separate losses, new pipeline and amount changes if you build a full waterfall. The command reports only the slippage component.
4. Prepare a meeting note for one deal, with owner, evidence needed from the buyer, and date to revisit the call. Discuss which calibration data would be needed before interpreting weighted pipeline as an expected value.

**Check** August Commit is $1,017,252 and September Commit is $2,448,576. Final actuals are $2,222,904, so signed errors are −$1,205,652 and +$225,672. O008 moves from September 7 to October 5 with $48,720 prior ARR.
