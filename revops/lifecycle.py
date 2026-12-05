"""Deterministic commercial workflows over the baseline and lifecycle cases."""

import csv
from calendar import monthrange
from collections import Counter
from datetime import date, timedelta
from decimal import Decimal

from .data import ROOT
from .policy import END, FINAL, SNAPSHOTS, START, approval_routes, rounded, scope

BILLING_AS_OF = date(2025, 10, 31)
RENEWAL_AS_OF = date(2026, 9, 30)
Q4_TARGET_CENTS = 240_000_000


def case_rows(name):
    path = ROOT / "data/lifecycle" / f"{name}.csv"
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def booked_deals(db):
    rows = db.execute("""
        SELECT o.opportunity_id, o.account_id, o.motion, s.close_date, s.amount_cents,
               q.seats, q.unit_cents, q.discount_bps, q.term_months,
               q.services_cents, q.payment_days, q.custom_terms
        FROM opportunities AS o JOIN quotes AS q USING (opportunity_id)
        JOIN snapshots AS s USING (opportunity_id)
        WHERE s.snapshot_date = ? AND s.stage = 'Closed Won'
          AND s.close_date >= ? AND s.close_date < ?
    """, (FINAL.isoformat(), START.isoformat(), END.isoformat()))
    return {row["opportunity_id"]: row for row in rows}


def quote_to_cash(db):
    """Inspect first-installment release, billing and collections independently."""
    deals = booked_deals(db)
    source = case_rows("orders")
    # This extract contains only first installments, with one expected per deal.
    invoice_count = Counter(row["opportunity_id"] for row in source if row["invoice_id"])
    invoice_ids = [row["invoice_id"] for row in source if row["invoice_id"]]
    if len(invoice_ids) != len(set(invoice_ids)):
        raise ValueError("Expected one ledger row per invoice ID")
    result = []
    for row in source:
        deal = deals[row["opportunity_id"]]
        pricing = scope(deal["seats"], deal["unit_cents"], deal["discount_bps"],
                        deal["term_months"], deal["services_cents"])
        required = approval_routes(deal["discount_bps"], deal["term_months"],
                                   deal["payment_days"], deal["custom_terms"])
        expected = pricing["arr_cents"] + deal["services_cents"]
        invoice = int(row["invoice_cents"])
        cash = int(row["cash_cents"])
        exceptions = []
        if row["signed_version"] != row["approved_version"]:
            exceptions.append("stale_approval_version")
        if set(required) - set(row["approved_routes"].split("|")):
            exceptions.append("missing_approval")
        if pricing["arr_cents"] != deal["amount_cents"]:
            exceptions.append("booked_arr_mismatch")
        if not row["invoice_id"]:
            exceptions.append("invoice_missing")
            if invoice or cash:
                exceptions.append("amount_without_invoice")
        else:
            invoice_date = date.fromisoformat(row["invoice_date"])
            due_date = date.fromisoformat(row["due_date"])
            if invoice_date > BILLING_AS_OF:
                raise ValueError("Invoice postdates the case cut")
            if invoice_count[row["opportunity_id"]] > 1:
                exceptions.append("duplicate_installment")
            if invoice_date < date.fromisoformat(deal["close_date"]):
                exceptions.append("invoiced_before_booking")
            if due_date != invoice_date + timedelta(days=deal["payment_days"]):
                exceptions.append("due_date_mismatch")
            if invoice != expected:
                exceptions.append("invoice_amount_mismatch")
            if not 0 <= cash <= invoice:
                exceptions.append("cash_application_mismatch")
            elif due_date < BILLING_AS_OF and cash < invoice:
                exceptions.append("past_due_balance")
        result.append({
            "opportunity_id": row["opportunity_id"], "invoice_id": row["invoice_id"] or None,
            "booked_arr_cents": deal["amount_cents"], "tcv_cents": pricing["tcv_cents"],
            "expected_first_invoice_cents": expected, "invoice_cents": invoice,
            "cash_applied_cents": cash, "invoice_balance_cents": invoice - cash,
            "invoice_date": row["invoice_date"] or None, "due_date": row["due_date"] or None,
            "required_approvals": required, "signed_version": int(row["signed_version"]),
            "approved_version": int(row["approved_version"]),
            "exceptions": exceptions,
        })
    return {"as_of": BILLING_AS_OF.isoformat(), "installments": result}


def anniversary(day, months):
    year, month_index = divmod(day.year * 12 + day.month - 1 + months, 12)
    month = month_index + 1
    return date(year, month, min(day.day, monthrange(year, month)[1]))


def renewals(db):
    """Compute a contract cohort bridge, with unresolved outcomes held open."""
    deals = booked_deals(db)
    items = []
    account_ids = set()
    for row in case_rows("renewals"):
        deal = deals[row["opportunity_id"]]
        expiration = anniversary(date.fromisoformat(deal["close_date"]), deal["term_months"])
        if deal["motion"] != "New" or not date(2026, 7, 1) <= expiration <= RENEWAL_AS_OF:
            raise ValueError("Contract is outside the renewal cohort")
        if deal["account_id"] in account_ids:
            raise ValueError("Expected one originating contract per account")
        account_ids.add(deal["account_id"])
        starting = deal["amount_cents"]
        outcome = row["outcome"]
        renewal, expansion = int(row["renewal_arr_cents"]), int(row["expansion_arr_cents"])
        evidence = date.fromisoformat(row["evidence_date"]) if row["evidence_date"] else None
        if outcome not in {"Pending", "Renewed", "Churned"} or min(renewal, expansion) < 0:
            raise ValueError("Invalid renewal outcome or amount")
        if outcome == "Pending":
            if evidence or renewal or expansion:
                raise ValueError("Pending outcomes require absent signed evidence and zero confirmed ARR")
        elif not evidence or evidence > min(expiration, RENEWAL_AS_OF):
            raise ValueError("Outcome requires effective evidence by the cohort cut")
        if (outcome == "Churned" and (renewal or expansion)
                or outcome == "Renewed" and (not 0 < renewal <= starting)):
            raise ValueError("Renewal and expansion must be classified separately")
        items.append({
            "account_id": deal["account_id"], "opportunity_id": row["opportunity_id"],
            "expiration": expiration.isoformat(), "outcome": outcome,
            "opening_cents": starting, "renewal_cents": renewal, "expansion_cents": expansion,
            "contraction_cents": starting - renewal if outcome == "Renewed" else 0,
            "churn_cents": starting if outcome == "Churned" else 0,
            "unresolved_cents": starting if outcome == "Pending" else 0,
            "risk_note": row["risk_note"],
        })
    totals = {key: sum(item[key] for item in items) for key in (
        "opening_cents", "renewal_cents", "expansion_cents",
        "contraction_cents", "churn_cents", "unresolved_cents",
    )}
    if not totals["opening_cents"]:
        raise ValueError("Renewal cohort is empty")
    ending = totals["renewal_cents"] + totals["expansion_cents"]
    pending = totals["unresolved_cents"]
    opening = totals["opening_cents"]
    return {
        "as_of": RENEWAL_AS_OF.isoformat(), **totals, "confirmed_ending_cents": ending,
        "confirmed_grr_bps": rounded(Decimal(totals["renewal_cents"] * 10_000) / opening),
        "confirmed_nrr_bps": rounded(Decimal(ending * 10_000) / opening),
        "status": "Provisional" if pending else "Final",
        "contracts": items,
    }


def capacity(db, hire_delay=False):
    """Compare productivity and qualified demand under two Q4 ramp plans."""
    reps = dict(db.execute("SELECT rep_id, territory FROM reps"))
    rows = []
    for inputs in case_rows("capacity"):
        rep = inputs["rep_id"]
        ramp = [int(inputs[f"{month}_ramp_pct"]) for month in ("oct", "nov", "dec")]
        if rep == "R3" and hire_delay:
            ramp = [0, *ramp[:2]]
        attainment = int(inputs["attainment_pct"])
        win_rate = int(inputs["win_rate_pct"])
        monthly = int(inputs["monthly_productivity_cents"])
        pipeline = int(inputs["qualified_pipeline_cents"])
        if not all(0 <= value <= 100 for value in (*ramp, attainment, win_rate)) or min(monthly, pipeline) < 0:
            raise ValueError("Invalid capacity inputs")
        staffing = rounded(Decimal(monthly * sum(ramp) * attainment) / 10_000)
        demand = rounded(Decimal(pipeline * win_rate) / 100)
        rows.append({
            "rep_id": rep, "territory": reps[rep], "ramp_pct_by_month": ramp,
            "staffing_cents": staffing, "demand_cents": demand,
            "feasible_cents": min(staffing, demand),
            "constraint": "staffing" if staffing < demand else "demand" if demand < staffing else "both",
        })
    if len(rows) != len(reps) or {row["rep_id"] for row in rows} != reps.keys():
        raise ValueError("Expected one capacity scenario per rep")
    feasible = sum(row["feasible_cents"] for row in rows)
    return {"scenario": "Delayed R3 ramp" if hire_delay else "Base", "target_cents": Q4_TARGET_CENTS,
            "feasible_cents": feasible, "gap_cents": Q4_TARGET_CENTS - feasible, "territories": rows}


def territory_transition(db):
    """Preview November assignments and flag late-stage deals at the planning cut."""
    planning_cut = SNAPSHOTS[1].isoformat()
    rows = db.execute("""
        SELECT a.account_id, a.employees, source.rep_id AS from_rep_id,
               destination.rep_id AS to_rep_id
        FROM accounts AS a
        JOIN reps AS source ON source.territory = a.region || '-Enterprise'
        JOIN reps AS destination ON destination.territory = a.region || '-Growth'
        WHERE a.employees >= 1000 AND a.employees < 2500
        ORDER BY a.account_id
    """)
    assignments = {row["account_id"]: {**dict(row), "holdover_opportunity_ids": []} for row in rows}
    for row in db.execute("""
        SELECT o.account_id, o.opportunity_id
        FROM opportunities AS o JOIN snapshots AS s USING (opportunity_id)
        WHERE s.snapshot_date = ? AND s.stage IN ('Proposal', 'Negotiation')
        ORDER BY o.opportunity_id
    """, (planning_cut,)):
        if row["account_id"] in assignments:
            assignments[row["account_id"]]["holdover_opportunity_ids"].append(row["opportunity_id"])
    return {"planning_cut": planning_cut, "effective_date": "2025-11-01",
            "assignments": list(assignments.values())}
