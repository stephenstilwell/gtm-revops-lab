"""Reporting, exception triage, forecast, planning and compensation workflows."""

from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation

from .data import ROOT
from .policy import AS_OF, END, FINAL, QUOTA_POOL, SNAPSHOTS, STAGES, START
from .policy import allocate_quota, approval_routes, commission, rounded, territory


def report(db, as_of):
    sql = (ROOT / "sql/quarter.sql").read_text(encoding="utf-8")
    return [dict(row) for row in db.execute(sql, dict(as_of=as_of.isoformat(), start=START.isoformat(), end=END.isoformat()))]


def audit(db, as_of=AS_OF):
    findings = []
    intake = list(db.execute("SELECT * FROM crm_intake ORDER BY source_id"))
    accounts = dict(db.execute("SELECT account_id, domain FROM accounts"))
    duplicates = Counter(row["domain"].strip().lower() for row in intake)
    for row in intake:
        domain = row["domain"].strip().lower()
        issues = []
        if duplicates[domain] > 1:
            issues.append("duplicate_intake_domain")
        if row["account_id"] not in accounts:
            issues.append("unknown_account")
        elif domain != accounts[row["account_id"]]:
            issues.append("account_domain_mismatch")
        stage = row["stage"]
        if stage not in STAGES:
            issues.append("unknown_stage")
        try:
            close = date.fromisoformat(row["close_date"])
            if stage in STAGES and STAGES[stage][0] in {"Pipeline", "Best Case", "Commit"} and close < as_of:
                issues.append("past_due_close")
        except ValueError:
            issues.append("invalid_close_date")
        try:
            amount = Decimal(row["amount"])
            if not amount.is_finite() or amount <= 0:
                issues.append("invalid_amount")
        except InvalidOperation:
            issues.append("invalid_amount")
        if stage not in {"Closed Won", "Closed Lost"} and not row["next_step"].strip():
            issues.append("missing_next_step")
        if issues:
            findings.append({"source_id": row["source_id"], "issues": issues})
    return findings


def deal_desk(db):
    queue = []
    for row in db.execute("""
        SELECT q.*
        FROM quotes AS q JOIN snapshots AS s USING (opportunity_id)
        WHERE s.snapshot_date = ? AND s.stage NOT IN ('Closed Won', 'Closed Lost')
        ORDER BY q.opportunity_id
    """, (AS_OF.isoformat(),)):
        routes = approval_routes(row["discount_bps"], row["term_months"],
                                 row["payment_days"], row["custom_terms"])
        pending = [route for route in routes if route not in row["approved_routes"].split("|")]
        if pending:
            queue.append({"opportunity_id": row["opportunity_id"], "pending": pending})
    return queue


def forecast(db, as_of):
    if not db.execute("SELECT 1 FROM snapshots WHERE snapshot_date = ?", (as_of.isoformat(),)).fetchone():
        raise ValueError(f"Unknown snapshot date: {as_of}")
    buckets = dict.fromkeys(("Closed", "Commit", "Best Case", "Pipeline"), 0)
    weighted_open = 0
    for stage, amount in db.execute(
        "SELECT stage, amount_cents FROM snapshots WHERE snapshot_date = ? "
        "AND close_date >= ? AND close_date < ?", (as_of.isoformat(), START.isoformat(), END.isoformat()),
    ):
        category, probability = STAGES[stage]
        if category in buckets:
            buckets[category] += amount
        if category in {"Commit", "Best Case", "Pipeline"}:
            weighted_open += amount * probability
    return {
        "buckets_cents": buckets,
        "commit_call_cents": buckets["Closed"] + buckets["Commit"],
        "upside_call_cents": buckets["Closed"] + buckets["Commit"] + buckets["Best Case"],
        "weighted_call_cents": buckets["Closed"] + rounded(Decimal(weighted_open) / 100),
    }


def movements(db, earlier=AS_OF, later=FINAL):
    return [dict(row) for row in db.execute("""
        SELECT a.opportunity_id, a.close_date AS prior_close, b.close_date AS later_close,
               b.stage AS later_stage, a.amount_cents AS prior_arr_cents
        FROM snapshots AS a JOIN snapshots AS b USING (opportunity_id)
        WHERE a.snapshot_date = ? AND b.snapshot_date = ?
          AND a.close_date >= ? AND a.close_date < ? AND b.close_date >= ?
          AND a.stage NOT IN ('Closed Won', 'Closed Lost')
        ORDER BY a.opportunity_id
    """, (earlier.isoformat(), later.isoformat(), START.isoformat(), END.isoformat(), END.isoformat()))]


def pipeline_bridge(db, ending, opening=AS_OF):
    if opening not in SNAPSHOTS or ending not in SNAPSHOTS or ending <= opening:
        raise ValueError("Choose two supported snapshot dates in chronological order")
    sql = (ROOT / "sql/pipeline_bridge.sql").read_text(encoding="utf-8")
    params = dict(opening=opening.isoformat(), ending=ending.isoformat(),
                  start=START.isoformat(), end=END.isoformat())
    rows = [dict(row) for row in db.execute(sql, params)]
    summary = defaultdict(int)
    for row in rows:
        summary[row["movement"]] += row["delta_cents"]
    return {
        "opening": opening.isoformat(),
        "ending": ending.isoformat(),
        "opening_cents": sum(row["opening_cents"] for row in rows),
        "ending_cents": sum(row["ending_cents"] for row in rows),
        "movement_cents": dict(sorted(summary.items())),
        "opportunities": rows,
    }


def plan(db):
    potential = defaultdict(int)
    for region, employees, amount in db.execute("SELECT region, employees, potential_cents FROM accounts"):
        potential[territory(region, employees)] += amount
    reps = list(db.execute("SELECT * FROM reps ORDER BY rep_id"))
    weights = {row["rep_id"]: potential[row["territory"]] * row["ramp_pct"] for row in reps}
    quotas = allocate_quota(weights, QUOTA_POOL)
    return [{"rep_id": row["rep_id"], "territory": row["territory"],
             "potential_cents": potential[row["territory"]], "ramp_pct": row["ramp_pct"],
             "quota_cents": quotas[row["rep_id"]]} for row in reps]


def payouts(db):
    credit = dict(db.execute("""
        SELECT o.rep_id, SUM(s.amount_cents)
        FROM snapshots AS s JOIN opportunities AS o USING (opportunity_id)
        WHERE s.snapshot_date = ? AND s.stage = 'Closed Won'
          AND s.close_date >= ? AND s.close_date < ?
        GROUP BY o.rep_id
    """, (FINAL.isoformat(), START.isoformat(), END.isoformat())))
    return [{**row, "credit_cents": credit.get(row["rep_id"], 0),
             "commission_cents": commission(credit.get(row["rep_id"], 0), row["quota_cents"])}
            for row in plan(db)]
