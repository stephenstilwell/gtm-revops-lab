"""Run with python -m revops COMMAND from the repository root."""

import argparse
import json
import sqlite3
from contextlib import closing
from datetime import date

from .data import ROOT, generate, load
from .integration import replay, review_packet
from .operations import audit, deal_desk, forecast, movements, payouts, plan, report
from .policy import AS_OF, FINAL, SNAPSHOTS


def capstone(db):
    actual = sum(row["booked_cents"] for row in report(db, FINAL))
    initial = forecast(db, AS_OF)
    ledger = payouts(db)
    if actual != sum(row["credit_cents"] for row in ledger):
        raise ValueError("Bookings and compensation credit failed to reconcile")
    return {
        "actual_booked_arr_cents": actual,
        "august_commit_variance_cents": initial["commit_call_cents"] - actual,
        "forecast_by_snapshot": {day.isoformat(): forecast(db, day) for day in SNAPSHOTS},
        "slipped_opportunities": movements(db),
        "intake_exceptions": audit(db),
        "approval_queue_as_of_august_15": deal_desk(db),
        "final_report": report(db, FINAL),
        "payout_ledger": ledger,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("build", "audit", "report", "desk", "forecast", "slippage",
                                           "plan", "payouts", "api", "agent", "capstone"))
    parser.add_argument("--as-of", type=date.fromisoformat, choices=SNAPSHOTS, default=AS_OF,
                        help="Snapshot date for report and forecast (default 2025-08-15)")
    args = parser.parse_args()
    database = ROOT / "build/lab.sqlite"
    if args.command == "build":
        generate(ROOT / "data")
        load(database)
        print("Generated data/ and built build/lab.sqlite")
        return
    if args.command == "api":
        result = replay()
    else:
        if not database.is_file():
            parser.error("Run python -m revops build first")
        with closing(sqlite3.connect(database.as_uri() + "?mode=ro", uri=True)) as db:
            db.row_factory = sqlite3.Row
            handlers = {"audit": audit, "report": lambda con: report(con, args.as_of),
                        "desk": deal_desk, "forecast": lambda con: forecast(con, args.as_of),
                        "slippage": movements, "plan": plan, "payouts": payouts,
                        "agent": review_packet, "capstone": capstone}
            result = handlers[args.command](db)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
