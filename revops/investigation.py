"""Read-only investigation tool calls and structured proposal evaluation."""

import json
from hashlib import sha256

from .lifecycle import capacity, quote_to_cash, renewals

REVIEWERS = {
    "hold_invoice_release": ("quote_to_cash", "Deal Desk", "stale_approval_version"),
    "review_duplicate_installment": ("quote_to_cash", "Billing", "duplicate_installment"),
    "resolve_renewal_status": ("renewals", "Customer Success", "Pending"),
    "review_capacity_gap": ("capacity", "Sales Planning", None),
}
TOOLS = {
    "quote_to_cash": quote_to_cash,
    "renewals": renewals,
    "capacity": capacity,
}


def tool_facts(tool, result):
    if tool == "quote_to_cash":
        return {row["invoice_id"] or row["opportunity_id"]: (
            row["exceptions"], row["expected_first_invoice_cents"],
        ) for row in result["installments"]}
    if tool == "renewals":
        return {row["opportunity_id"]: (
            row["outcome"], row["opening_cents"],
        ) for row in result["contracts"]}
    return {"Q4": (result["scenario"], result["gap_cents"])}


def investigate(db, requests):
    if not isinstance(requests, list) or not 1 <= len(requests) <= 4:
        raise ValueError("Request one to four read-only tools")
    evidence = {}
    for request in requests:
        if not isinstance(request, dict) or set(request) != {"tool", "arguments"}:
            raise ValueError("Use only tool and arguments keys")
        tool, args = request["tool"], request["arguments"]
        if not isinstance(tool, str) or tool not in TOOLS or not isinstance(args, dict):
            raise ValueError("Unsupported tool or arguments")
        if tool == "capacity":
            if set(args) != {"hire_delay"} or type(args["hire_delay"]) is not bool:
                raise ValueError("Capacity requires a boolean hire_delay")
        elif args:
            raise ValueError("This tool takes no arguments")
        result = TOOLS[tool](db, **args)
        payload = {"request": request, "result": result}
        evidence_id = sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()[:16]
        if evidence_id in evidence:
            raise ValueError("Repeated tool call")
        evidence[evidence_id] = payload
    return evidence


def evaluate(evidence, proposals):
    """Check exact amounts and policy predicates. Accepted drafts still need review."""
    if not isinstance(proposals, list) or not 1 <= len(proposals) <= 8:
        raise ValueError("Submit one to eight proposals")
    keys = {"action", "subject", "evidence_id", "amount_cents"}
    results = []
    seen = set()
    for proposal in proposals:
        if (not isinstance(proposal, dict) or set(proposal) != keys
                or any(not isinstance(proposal[key], str) for key in keys - {"amount_cents"})
                or type(proposal["amount_cents"]) is not int):
            raise ValueError("Proposal requires action, subject, evidence_id and integer amount_cents")
        action, subject = proposal["action"], proposal["subject"]
        cited = evidence.get(proposal["evidence_id"])
        policy = REVIEWERS.get(action)
        reasons = []
        identity = (action, subject)
        if not policy or not cited or cited["request"]["tool"] != policy[0]:
            reasons.append("unsupported_action_or_evidence")
        else:
            tool, _, predicate = policy
            fact = tool_facts(tool, cited["result"]).get(subject)
            if not fact:
                reasons.append("subject_not_found")
            else:
                state, amount = fact
                supported = (predicate in state if tool == "quote_to_cash" else
                             state == predicate if tool == "renewals" else amount > 0)
                if not supported:
                    reasons.append("action_predicate_failed")
                if amount != proposal["amount_cents"]:
                    reasons.append("amount_mismatch")
                if action == "review_duplicate_installment" and supported:
                    installment = next(row for row in cited["result"]["installments"]
                                       if row["invoice_id"] == subject)
                    identity = (action, installment["opportunity_id"])
        if identity in seen:
            reasons.append("duplicate_proposal")
        if not reasons:
            seen.add(identity)
        results.append({
            "proposal": proposal, "status": "Rejected" if reasons else "Pending human review",
            "reviewer": policy[1] if policy else None, "reasons": reasons,
        })
    return results
