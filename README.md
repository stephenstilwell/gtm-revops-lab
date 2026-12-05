# GTM RevOps Lab

Run a quarter of Revenue Operations for Meridian Relay, a fictional B2B SaaS company that sells vendor compliance software. The lab is for GTM engineers who can already work with data or automation and want practice with the commercial decisions those systems support.

Start with a Salesforce operating model and finish with a quarter-close package that ties booked ARR to quota credit and commissions. The core labs run locally with Python and SQLite. The optional Salesforce practice uses a separate training org, synthetic records, and manual verification.

## Quick start

Requires Python 3.11 or 3.12. Run from the repository root. On Windows, substitute `py -3.12` for `python` if you use the Python launcher.

```console
python -m revops build
python -m unittest discover -s tests -v
python -m revops report --as-of 2025-09-15
python -m revops capstone
```

Build regenerates the CSV fixtures from a fixed seed and creates `build/lab.sqlite`. Make copies before editing generated CSVs. Command output uses integer USD cents. Start with the [company brief](docs/company.md) and refer to the [data dictionary](data/README.md) when tracing records.

## Learning path

Work through the build steps before opening the checks. Each lab includes a reference implementation or a Salesforce verification procedure.

| Lab | Deliverable | Passing check |
| --- | --- | --- |
| [01 CRM architecture and Salesforce administration](labs/01-crm.md) | Object map, stage gate, access matrix, and owner queue | Reproduce positive and negative tests as two user personas |
| [02 Sales data integrity and API ingestion](labs/02-integrity.md) | Quarantine decisions and a paginated export | Find 11 issues across four intake rows and retrieve three API records |
| [03 Commercial reporting](labs/03-reporting.md) | Territory report with metric definitions and tie-out | Reconcile $2,222,904 in booked ARR at quarter close |
| [04 Deal scoping and deal desk](labs/04-deal-desk.md) | Quote worksheet and approval queue | Quote $21,600 ARR and $48,200 TCV and verify approval boundaries |
| [05 Pipeline forecasting](labs/05-forecast.md) | Forecast call, variance, and slippage review | Explain why the August commit call was $1,205,652 below actuals |
| [06 Territories and quotas](labs/06-planning.md) | Territory map, quota allocation, and ramp sensitivity | Route all 72 accounts and allocate exactly $1.8M |
| [07 Sales compensation](labs/07-compensation.md) | Per-rep credit and payout ledger | Reconcile credit to Finance and verify a marginal accelerator |
| [08 Quarter close and agent review](labs/08-capstone.md) | Evidence-backed memo and reconciled operating package | Pass the capstone rubric and validate agent tool boundaries |

## Repository layout

- `data/` contains deterministic synthetic exports and their dictionary.
- `sql/` defines the warehouse grain and quarterly report.
- `revops/` contains the reference implementation and command-line workflows.
- `salesforce/` contains portable training-org setup, SOQL, and REST fixtures.
- `labs/` contains tutorials, exercises, and checks.
- `tests/` and `.github/workflows/` verify local behavior and fixture reproducibility on pushes and pull requests.

Read the [roadmap](ROADMAP.md) for incremental releases and [contribution guidelines](CONTRIBUTING.md) to add a scenario. The project is available under the [MIT License](LICENSE).
