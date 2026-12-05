"""Replay a Salesforce query and build a read-only agent review packet."""

import json
from pathlib import PurePosixPath
from urllib.parse import urlsplit

from .data import ROOT
from .operations import audit, forecast, movements
from .policy import AS_OF, SNAPSHOTS


def query_records(fetch, first_path):
    """Read all Salesforce query pages using a caller-supplied GET transport."""
    visited = set()
    path = first_path
    while True:
        parsed = urlsplit(path)
        if parsed.scheme or parsed.netloc or not parsed.path.startswith("/services/data/"):
            raise ValueError("Expected a relative Salesforce API path")
        if path in visited:
            raise ValueError("Repeated query cursor")
        visited.add(path)
        page = fetch(path)
        if type(page["done"]) is not bool or not isinstance(page["records"], list):
            raise ValueError("Invalid query response")
        yield from page["records"]
        if page["done"]:
            return
        path = page["nextRecordsUrl"]


def replay():
    paths = {
        "/services/data/v60.0/query?q=SELECT+Id%2C+Name+FROM+Account": "accounts-page-1.json",
        "/services/data/v60.0/query/01gLAB-2": "accounts-page-2.json",
    }

    def fetch(path):
        file = ROOT / "salesforce/fixtures" / PurePosixPath(paths[path]).name
        return json.loads(file.read_text(encoding="utf-8"))

    records = list(query_records(fetch, next(iter(paths))))
    return [{"id": row["Id"], "name": row["Name"]} for row in records]


def review_tool(db, name, as_of):
    """A model or learner may select a tool from this fixed read-only interface."""
    if as_of not in SNAPSHOTS:
        raise ValueError("Use one of the supported snapshot dates")
    if name == "forecast":
        return forecast(db, as_of)
    if name == "intake_audit" and as_of == AS_OF:
        return audit(db)
    if name == "slippage" and as_of > AS_OF:
        return movements(db, AS_OF, as_of)
    raise ValueError("Unsupported tool or date for this evidence source")


def review_packet(db):
    calls = (("forecast", SNAPSHOTS[1]), ("intake_audit", AS_OF), ("slippage", SNAPSHOTS[1]))
    return [{"evidence_id": f"E{index}", "tool": name, "as_of": as_of.isoformat(),
             "result": review_tool(db, name, as_of)}
            for index, (name, as_of) in enumerate(calls, 1)]
