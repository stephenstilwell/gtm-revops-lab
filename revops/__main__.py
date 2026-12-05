"""Run with python -m revops COMMAND from the repository root."""

import argparse
import json
import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path

from .data import ROOT, generate, load
from .integration import replay, review_packet
from .investigation import evaluate, investigate
from .lifecycle import capacity, quote_to_cash, renewals, territory_transition
from .operations import audit, deal_desk, forecast, movements, payouts, pipeline_bridge, plan, report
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
                                           "bridge", "plan", "payouts", "api", "agent", "capstone",
                                           "quote-to-cash", "renewals", "capacity", "investigate",
                                           "territory-transition"))
    parser.add_argument("--as-of", type=date.fromisoformat, choices=SNAPSHOTS,
                        help="Snapshot date for report, forecast, or the ending date for bridge")
    parser.add_argument("--hire-delay", action="store_true", help="Use the delayed R3 ramp in capacity")
    parser.add_argument("--requests", type=Path, help="JSON tool requests for investigate")
    parser.add_argument("--proposals", type=Path, help="Optional JSON proposals for investigate to evaluate")
    args = parser.parse_args()
    if args.command == "investigate" and not args.requests:
        parser.error("investigate requires --requests")
    if args.command != "investigate" and (args.requests or args.proposals):
        parser.error("--requests and --proposals apply to investigate")
    if args.command != "capacity" and args.hire_delay:
        parser.error("--hire-delay applies to capacity")
    as_of = args.as_of or (SNAPSHOTS[1] if args.command == "bridge" else AS_OF)
    if args.command == "bridge" and as_of <= AS_OF:
        parser.error("The bridge ending date must be later than August 15")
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
            handlers = {"audit": audit, "report": lambda con: report(con, as_of),
                        "desk": deal_desk, "forecast": lambda con: forecast(con, as_of),
                        "bridge": lambda con: pipeline_bridge(con, as_of),
                        "slippage": movements, "plan": plan, "payouts": payouts,
                        "agent": review_packet, "capstone": capstone,
                        "quote-to-cash": quote_to_cash, "renewals": renewals,
                        "territory-transition": territory_transition,
                        "capacity": lambda con: capacity(con, hire_delay=args.hire_delay)}
            if args.command == "investigate":
                try:
                    evidence = investigate(db, json.loads(args.requests.read_text(encoding="utf-8")))
                    result = {"evidence": evidence}
                    if args.proposals:
                        proposals = json.loads(args.proposals.read_text(encoding="utf-8"))
                        result["review"] = evaluate(evidence, proposals)
                except (ValueError, OSError) as error:
                    parser.error(str(error))
            else:
                result = handlers[args.command](db)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
