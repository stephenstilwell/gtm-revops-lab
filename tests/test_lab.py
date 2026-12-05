import sqlite3
import unittest
from contextlib import closing
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

from revops.__main__ import capstone
from revops.data import ROOT, TABLES, generate, load
from revops.integration import query_records, replay, review_packet, review_tool
from revops.operations import audit, deal_desk, forecast, movements, payouts, pipeline_bridge, plan, report
from revops.policy import AS_OF, FINAL, QUOTA_POOL, allocate_quota, approval_routes
from revops.policy import commission, scope, territory


class CommercialPolicyTests(unittest.TestCase):
    def test_quote_and_approval_thresholds(self):
        self.assertEqual(scope(100, 24_000, 1_000, 24, 500_000), {
            "arr_cents": 2_160_000, "subscription_cents": 4_320_000, "tcv_cents": 4_820_000,
        })
        self.assertEqual(approval_routes(1000, 36, 45, False), [])
        self.assertEqual(approval_routes(1001, 36, 45, False), ["Sales"])
        self.assertEqual(approval_routes(1000, 36, 46, False), ["Finance"])
        self.assertEqual(approval_routes(1000, 37, 45, False), ["Legal"])
        self.assertEqual(approval_routes(2001, 12, 30, True), ["Sales", "Finance", "Legal"])
        with self.assertRaises(ValueError):
            scope(0, 24_000, 1_000, 24, 500_000)

    def test_territory_boundary_and_rounding(self):
        self.assertEqual(territory("Americas", 999), "Americas-Growth")
        self.assertEqual(territory("Americas", 1000), "Americas-Enterprise")
        with self.assertRaises(ValueError):
            territory("Unknown", 1000)
        self.assertEqual(allocate_quota({"B": 1, "A": 1, "C": 1}, 100),
                         {"A": 34, "B": 33, "C": 33})

    def test_marginal_accelerator(self):
        quota = 10_000_000
        self.assertEqual(commission(0, quota), 0)
        self.assertEqual(commission(quota, quota), 800_000)
        self.assertEqual(commission(12_500_000, quota), 1_100_000)


class WarehouseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.folder = Path(temp.name) / "data"
        generate(cls.folder)
        cls.path = Path(temp.name) / "lab.sqlite"
        load(cls.path, cls.folder)
        cls.db = sqlite3.connect(cls.path)
        cls.addClassCleanup(cls.db.close)
        cls.db.row_factory = sqlite3.Row

    def test_fixture_reproducibility_and_integrity(self):
        for table in TABLES:
            filename = f"{table}.csv"
            self.assertEqual((self.folder / filename).read_bytes().splitlines(),
                             (ROOT / "data" / filename).read_bytes().splitlines(), filename)
        self.assertEqual(self.db.execute("PRAGMA foreign_key_check").fetchall(), [])
        for table, expected in (("accounts", 72), ("opportunities", 144)):
            self.assertEqual(self.db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0], expected)
        future = self.db.execute("""
            SELECT COUNT(*) FROM snapshots AS s JOIN opportunities AS o USING (opportunity_id)
            WHERE o.created_date > s.snapshot_date
        """).fetchone()[0]
        self.assertEqual(future, 0)

    def test_failed_reload_preserves_existing_database(self):
        with TemporaryDirectory() as temp:
            folder = Path(temp) / "data"
            database = Path(temp) / "lab.sqlite"
            generate(folder)
            load(database, folder)
            (folder / "snapshots.csv").write_text("bad_header\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Unexpected header"):
                load(database, folder)
            with closing(sqlite3.connect(database)) as db:
                self.assertEqual(db.execute("SELECT COUNT(*) FROM accounts").fetchone()[0], 72)

    def test_intake_and_approval_queue(self):
        issues = {row["source_id"]: row["issues"] for row in audit(self.db)}
        self.assertEqual({key: len(value) for key, value in issues.items()},
                         {"I001": 1, "I002": 4, "I003": 5, "I005": 1})
        self.assertIn("account_domain_mismatch", issues["I002"])
        queue = deal_desk(self.db)
        self.assertTrue(queue)
        for item in queue:
            self.assertTrue(item["pending"])
            stage = self.db.execute(
                "SELECT stage FROM snapshots WHERE opportunity_id = ? AND snapshot_date = ?",
                (item["opportunity_id"], AS_OF.isoformat()),
            ).fetchone()[0]
            self.assertNotIn(stage, ("Closed Lost", "Closed Won"))

    def test_report_forecast_and_slippage(self):
        self.assertEqual(sum(row["booked_cents"] for row in report(self.db, AS_OF)), 25_861_200)
        self.assertEqual(forecast(self.db, AS_OF)["commit_call_cents"], 101_725_200)
        self.assertEqual(forecast(self.db, date(2025, 9, 15))["commit_call_cents"], 244_857_600)
        with self.assertRaises(ValueError):
            forecast(self.db, date(2025, 8, 14))
        deal = next(row for row in movements(self.db) if row["opportunity_id"] == "O008")
        self.assertEqual((deal["prior_close"], deal["later_close"], deal["prior_arr_cents"]),
                         ("2025-09-07", "2025-10-05", 4_872_000))

    def test_quota_and_credit_reconcile(self):
        quotas = plan(self.db)
        self.assertEqual(sum(row["quota_cents"] for row in quotas), QUOTA_POOL)
        self.assertEqual(next(row for row in quotas if row["rep_id"] == "R3")["quota_cents"], 6_105_446)
        actual = sum(row["booked_cents"] for row in report(self.db, FINAL))
        self.assertEqual(sum(row["credit_cents"] for row in payouts(self.db)), actual)
        packet = capstone(self.db)
        self.assertEqual(packet["actual_booked_arr_cents"], 222_290_400)
        self.assertEqual(packet["august_commit_variance_cents"], -120_565_200)

    def test_pipeline_bridge_ties_to_independent_snapshot_reports(self):
        for ending in (date(2025, 9, 15), FINAL):
            with self.subTest(ending=ending):
                bridge = pipeline_bridge(self.db, ending)
                for date_key, balance_key in ((AS_OF, "opening_cents"), (ending, "ending_cents")):
                    self.assertEqual(bridge[balance_key],
                                     sum(row["open_cents"] for row in report(self.db, date_key)))
                self.assertEqual(bridge["opening_cents"] + sum(bridge["movement_cents"].values()),
                                 bridge["ending_cents"])
        september = pipeline_bridge(self.db, date(2025, 9, 15))
        self.assertEqual(september["movement_cents"]["Pushed out"], -50_779_200)
        deal = next(row for row in september["opportunities"] if row["opportunity_id"] == "O008")
        self.assertEqual((deal["movement"], deal["delta_cents"]), ("Pushed out", -4_872_000))
        with self.assertRaises(ValueError):
            pipeline_bridge(self.db, AS_OF)

    def test_bridge_distinguishes_missing_and_pulled_in_deals(self):
        with closing(sqlite3.connect(":memory:")) as db:
            db.row_factory = sqlite3.Row
            db.execute("CREATE TABLE snapshots (snapshot_date, opportunity_id, stage, close_date, amount_cents)")
            db.executemany("INSERT INTO snapshots VALUES (?, ?, 'Proposal', ?, ?)", [
                ("2025-08-15", "missing", "2025-09-30", 500),
                ("2025-08-15", "pulled", "2025-10-01", 300),
                ("2025-09-15", "pulled", "2025-09-30", 300),
                ("2025-08-15", "resized", "2025-09-30", 600),
                ("2025-09-15", "resized", "2025-09-30", 800),
            ])
            self.assertEqual(pipeline_bridge(db, date(2025, 9, 15))["movement_cents"], {
                "Missing from ending snapshot": -500, "Pulled into quarter": 300, "Resized": 200,
            })

    def test_agent_packet_has_dated_evidence(self):
        packet = review_packet(self.db)
        self.assertEqual([row["evidence_id"] for row in packet], ["E1", "E2", "E3"])
        self.assertEqual(packet[1]["as_of"], AS_OF.isoformat())
        self.assertEqual(packet[0]["result"]["commit_call_cents"], 244_857_600)
        with self.assertRaises(ValueError):
            review_tool(self.db, "update_opportunity", AS_OF)
        with self.assertRaises(ValueError):
            review_tool(self.db, "intake_audit", FINAL)


class SalesforceReplayTests(unittest.TestCase):
    def test_query_follows_last_page(self):
        records = replay()
        self.assertEqual(len({record["id"] for record in records}), 3)
        self.assertEqual(records[-1]["name"], "Cairn Logistics")

    def test_cursor_cannot_repeat_or_leave_origin(self):
        path = "/services/data/v60.0/query"
        for cursor in (path, "https://invalid.example/services/data/query", "//invalid.example/x"):
            with self.subTest(cursor=cursor), self.assertRaises(ValueError):
                list(query_records(lambda _: {"done": False, "records": [], "nextRecordsUrl": cursor}, path))
