"""Commercial policy for the fictional company. Money is integer USD cents."""

from datetime import date
from decimal import Decimal, ROUND_HALF_UP

START = date(2025, 7, 1)
END = date(2025, 10, 1)
AS_OF = date(2025, 8, 15)
FINAL = date(2025, 10, 1)
SNAPSHOTS = (AS_OF, date(2025, 9, 15), FINAL)
QUOTA_POOL = 180_000_000
STAGES = {
    "Discovery": ("Pipeline", 20),
    "Evaluation": ("Pipeline", 40),
    "Proposal": ("Best Case", 60),
    "Negotiation": ("Commit", 85),
    "Closed Won": ("Closed", 100),
    "Closed Lost": ("Omitted", 0),
}


def rounded(value):
    return int(Decimal(value).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def scope(seats, unit_cents, discount_bps, term_months, services_cents):
    if min(seats, unit_cents, term_months) <= 0 or services_cents < 0:
        raise ValueError("Invalid quote inputs")
    if not 0 <= discount_bps <= 10_000:
        raise ValueError("Invalid discount")
    annual = rounded(Decimal(seats * unit_cents * (10_000 - discount_bps)) / 10_000)
    subscription = rounded(Decimal(annual * term_months) / 12)
    return {"arr_cents": annual, "subscription_cents": subscription,
            "tcv_cents": subscription + services_cents}


def approval_routes(discount_bps, term_months, payment_days, custom_terms):
    routes = []
    if discount_bps > 1000:
        routes.append("Sales")
    if discount_bps > 2000 or payment_days > 45:
        routes.append("Finance")
    if custom_terms or term_months > 36:
        routes.append("Legal")
    return routes


def territory(region, employees):
    if region not in {"Americas", "EMEA"} or employees <= 0:
        raise ValueError("Account requires territory review")
    return f"{region}-{'Enterprise' if employees >= 1000 else 'Growth'}"


def allocate_quota(weights, pool):
    if not weights or min(weights.values()) <= 0 or pool <= 0:
        raise ValueError("Quota requires positive weights and pool")
    total = sum(weights.values())
    quotas = {rep: pool * weight // total for rep, weight in weights.items()}
    order = sorted(weights, key=lambda rep: (-(pool * weights[rep] % total), rep))
    for rep in order[:pool - sum(quotas.values())]:
        quotas[rep] += 1
    return quotas


def commission(credit, quota):
    if credit < 0 or quota <= 0:
        raise ValueError("Invalid credit or quota")
    return rounded(Decimal(min(credit, quota) * 8 + max(0, credit - quota) * 12) / 100)
