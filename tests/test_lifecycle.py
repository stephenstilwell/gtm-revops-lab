import csv
import json
import sqlite3
import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

from revops.data import ROOT, load
from revops.investigation import evaluate, investigate
from revops.lifecycle import anniversary, booked_deals, capacity, quote_to_cash, renewals, territory_transition


class LifecycleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        database = Path(folder.name) / "lab.sqlite"
        load(database)
        cls.db = sqlite3.connect(database)
        cls.db.row_factory = sqlite3.Row
        cls.addClassCleanup(cls.db.close)

    def test_first_installment_reconciles_at_invoice_grain(self):
        installments = quote_to_cash(self.db)["installments"]
        by_id = {row["invoice_id"] or row["opportunity_id"]: row for row in installments}
        self.assertEqual(by_id["INV-002"]["tcv_cents"], 12_884_000)
        self.assertEqual(by_id["INV-002"]["expected_first_invoice_cents"], 4_628_000)
        self.assertEqual(by_id["INV-002"]["exceptions"], [])
        self.assertEqual(by_id["INV-012"]["invoice_balance_cents"], 631_600)
        self.assertIn("past_due_balance", by_id["INV-012"]["exceptions"])
        self.assertEqual(by_id["INV-013A"]["due_date"], "2025-11-24")
        for duplicate in ("INV-013A", "INV-013B"):
            self.assertEqual(by_id[duplicate]["exceptions"], ["duplicate_installment"])
        self.assertEqual(by_id["O014"]["exceptions"], ["stale_approval_version", "invoice_missing"])

    def test_cohort_bridge_distinguishes_churn_and_unknown(self):
        result = renewals(self.db)
        self.assertEqual(result["status"], "Provisional")
        self.assertEqual(result["opening_cents"], 20_851_200)
        self.assertEqual(result["unresolved_cents"], 2_462_400)
        self.assertEqual(result["churn_cents"], 3_780_000)
        self.assertEqual(result["confirmed_nrr_bps"], 7132)
        self.assertEqual(result["confirmed_grr_bps"], 6557)
        self.assertEqual(result["opening_cents"] - result["contraction_cents"] - result["churn_cents"]
                         - result["unresolved_cents"] + result["expansion_cents"],
                         result["confirmed_ending_cents"])
        self.assertEqual(anniversary(date(2024, 2, 29), 12), date(2025, 2, 28))

    def test_capacity_bottlenecks_and_delayed_hire(self):
        base, delayed = capacity(self.db), capacity(self.db, hire_delay=True)
        self.assertEqual(base["feasible_cents"], 189_300_000)
        self.assertEqual(delayed["gap_cents"], 59_900_000)
        base_reps = {row["rep_id"]: row for row in base["territories"]}
        for row in delayed["territories"]:
            initial = base_reps[row["rep_id"]]
            if row["rep_id"] == "R3":
                self.assertEqual(row["ramp_pct_by_month"], [0, 50, 75])
                self.assertEqual(initial["feasible_cents"] - row["feasible_cents"], 9_200_000)
            else:
                self.assertEqual(row, initial)

    def test_org_seed_ties_to_bookings_and_accounts(self):
        deals = booked_deals(self.db)
        with (ROOT / "salesforce/seed/opportunities.csv").open(encoding="utf-8", newline="") as file:
            for row in csv.DictReader(file):
                deal = deals[row["Lab_Opportunity_ID__c"]]
                self.assertEqual((row["Lab_Account_Key"], row["CloseDate"], int(row["Amount"]) * 100),
                                 (deal["account_id"], deal["close_date"], deal["amount_cents"]))
        accounts = {row["account_id"]: (row["name"], row["domain"])
                    for row in self.db.execute("SELECT * FROM accounts")}
        with (ROOT / "salesforce/seed/accounts.csv").open(encoding="utf-8", newline="") as file:
            for row in csv.DictReader(file):
                self.assertEqual((row["Name"], row["Website"]), (
                    accounts[row["Lab_Account_ID__c"]][0],
                    "https://" + accounts[row["Lab_Account_ID__c"]][1],
                ))

    def test_territory_preview_keeps_late_stage_deals_with_the_current_owner(self):
        preview = territory_transition(self.db)
        self.assertEqual((preview["planning_cut"], preview["effective_date"]), ("2025-09-15", "2025-11-01"))
        self.assertEqual([row["account_id"] for row in preview["assignments"]],
                         ["A024", "A030", "A038", "A052", "A054", "A056"])
        self.assertEqual({oid for row in preview["assignments"] for oid in row["holdover_opportunity_ids"]},
                         {"O024", "O054", "O110", "O126"})

    def test_example_investigation_grounds_proposals_and_rejects_wrong_facts(self):
        requests = json.loads((ROOT / "examples/investigation-requests.json").read_text(encoding="utf-8"))
        proposals = json.loads((ROOT / "examples/investigation-proposals.json").read_text(encoding="utf-8"))
        evidence = investigate(self.db, requests)
        evaluated = evaluate(evidence, proposals)
        self.assertEqual([row["status"] for row in evaluated], ["Pending human review"] * 4)
        self.assertEqual([row["reviewer"] for row in evaluated],
                         ["Deal Desk", "Billing", "Customer Success", "Sales Planning"])
        altered = [
            {**proposals[0], "evidence_id": proposals[2]["evidence_id"]},
            {**proposals[3], "amount_cents": 50_700_000},
            {**proposals[0], "subject": "INV-002", "amount_cents": 4_628_000},
        ]
        self.assertEqual([row["reasons"] for row in evaluate(evidence, altered)], [
            ["unsupported_action_or_evidence"], ["amount_mismatch"], ["action_predicate_failed"],
        ])
        self.assertIn("duplicate_proposal", evaluate(evidence, [proposals[0]] * 2)[1]["reasons"])
        duplicate_invoice = {**proposals[1], "subject": "INV-013A"}
        self.assertEqual(evaluate(evidence, [proposals[1], duplicate_invoice])[1]["reasons"],
                         ["duplicate_proposal"])
        missing_invoice = {**proposals[1], "subject": "O014", "amount_cents": 3_780_000}
        self.assertEqual(evaluate(evidence, [missing_invoice])[0]["reasons"], ["action_predicate_failed"])

    def test_investigation_limits_tool_names_and_arguments(self):
        for request in ({"tool": "update_crm", "arguments": {}},
                        {"tool": "renewals", "arguments": {"as_of": "2027-01-01"}},
                        {"tool": "capacity", "arguments": {"hire_delay": 1}}):
            with self.subTest(request=request), self.assertRaises(ValueError):
                investigate(self.db, [request])
