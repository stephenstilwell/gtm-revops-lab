"""Generate replayable CRM exports and load them into SQLite."""

import csv
import random
import sqlite3
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path

from .policy import SNAPSHOTS, STAGES, approval_routes, scope

ROOT = Path(__file__).resolve().parents[1]
TABLES = {
    "reps": "rep_id name territory ramp_pct",
    "accounts": "account_id name domain region employees potential_cents",
    "opportunities": "opportunity_id account_id rep_id created_date motion next_step",
    "quotes": "opportunity_id seats unit_cents discount_bps term_months services_cents payment_days custom_terms approved_routes",
    "snapshots": "snapshot_date opportunity_id stage close_date amount_cents",
    "crm_intake": "source_id domain account_id stage close_date amount next_step",
}


def generate(folder):
    rng = random.Random(20250930)
    rows = {table: [] for table in TABLES}
    names = ("Aster", "Bramble", "Cairn", "Dovetail", "Ember", "Fallow",
             "Garnet", "Harbor", "Indigo", "Juniper", "Kestrel", "Linden")
    industries = ("Logistics", "Health", "Energy", "Systems", "Materials", "Networks")
    for index, (region, segment, ramp) in enumerate((
        ("Americas", "Growth", 100), ("Americas", "Enterprise", 100),
        ("EMEA", "Growth", 75), ("EMEA", "Enterprise", 100),
    ), start=1):
        rows["reps"].append((f"R{index}", f"Rep {index}", f"{region}-{segment}", ramp))
    for index in range(72):
        rep = index % 4
        region = "Americas" if rep < 2 else "EMEA"
        employees = rng.randint(80, 999) if rep % 2 == 0 else rng.randint(1000, 8000)
        name = f"{names[index % 12]} {industries[index // 12]}"
        domain = name.lower().replace(" ", "-") + ".example"
        rows["accounts"].append((f"A{index+1:03}", name, domain, region, employees,
                                 employees * rng.randint(6000, 14000)))
    for index in range(144):
        account = index % 72
        rep = account % 4
        oid = f"O{index+1:03}"
        created = date(2025, 6, 1) + timedelta(days=rng.randint(0, 105))
        rows["opportunities"].append((oid, f"A{account+1:03}", f"R{rep+1}", created,
                                      "New" if index < 72 else "Expansion",
                                      "Confirm security review with buyer"))
        seats = rng.randint(30, 220) if rep % 2 == 0 else rng.randint(100, 500)
        discount = rng.choice((0, 500, 1000, 1500, 2500))
        term = rng.choice((12, 12, 24, 36))
        services = rng.choice((0, 200_000, 500_000))
        payment = rng.choice((30, 45, 60))
        custom = int(rng.randrange(5) == 0)
        amount = scope(seats, 24000, discount, term, services)["arr_cents"]
        stage_index = rng.randrange(4)
        planned_close = max(created, date(2025, 8, 10) + timedelta(days=rng.randrange(70)))
        outcome = rng.choices(("Closed Won", "Closed Lost", "Open"), (40, 35, 25))[0]
        slipped = index % 7 == 0
        routes = approval_routes(discount, term, payment, custom)
        approvals = routes if outcome == "Closed Won" or index % 3 else routes[:1]
        rows["quotes"].append((oid, seats, 24000, discount, term, services, payment,
                               custom, "|".join(approvals)))
        for step, snapshot in enumerate(SNAPSHOTS):
            if created > snapshot:
                continue
            close = planned_close + timedelta(days=28 if slipped and step else 0)
            if outcome != "Open" and close <= snapshot and (step or not slipped):
                stage = outcome
            else:
                stage = tuple(STAGES)[min(stage_index + step, 3)]
                if close < snapshot:
                    close = snapshot + timedelta(days=7)
            rows["snapshots"].append((snapshot, oid, stage, close, amount))

    first_domain = rows["accounts"][0][2]
    rows["crm_intake"] = [
        ("I001", first_domain.upper(), "A001", "Proposal", "2025-09-20", "24000", "Review quote"),
        ("I002", first_domain, "A002", "Negotiation", "2025-08-01", "30000", ""),
        ("I003", "new-prospect.example", "A999", "Verbal", "09/20/25", "TBD", ""),
        ("I004", "cairn-energy.example", "A027", "Discovery", "2025-09-25", "12000", "Book discovery"),
        ("I005", "linden-networks.example", "A072", "Closed Won", "2025-08-10", "-50", ""),
    ]
    folder.mkdir(exist_ok=True, parents=True)
    for table, header in TABLES.items():
        with (folder / f"{table}.csv").open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file, lineterminator="\n")
            writer.writerow(header.split())
            writer.writerows(rows[table])


def load(database, folder=ROOT / "data"):
    # Build off to the side so a failed import preserves the previous file.
    database.parent.mkdir(exist_ok=True, parents=True)
    from tempfile import TemporaryDirectory

    with TemporaryDirectory(dir=database.parent) as staging:
        candidate = Path(staging) / "lab.sqlite"
        with closing(sqlite3.connect(candidate)) as connection, connection:
            connection.executescript((ROOT / "sql/schema.sql").read_text(encoding="utf-8"))
            for table, header in TABLES.items():
                with (folder / f"{table}.csv").open(newline="", encoding="utf-8") as file:
                    reader = csv.reader(file)
                    columns = header.split()
                    if next(reader) != columns:
                        raise ValueError(f"Unexpected header in {table}")
                    placeholders = ", ".join("?" for _ in columns)
                    connection.executemany(f"INSERT INTO {table} VALUES ({placeholders})", reader)
        candidate.replace(database)
