# GTM RevOps Lab

Run Revenue Operations for Meridian Relay, a fictional B2B SaaS company that sells vendor compliance software. The lab is for GTM engineers who can already work with data or automation and want practice with the commercial decisions those systems support.

Start with a Salesforce operating model and a quarter-close package that ties booked ARR to quota credit and commissions. Then follow the same deals through billing, capacity planning, and renewals. The core labs run locally with Python and SQLite. The live implementation practicum requires hands-on work in a separate Salesforce training org.

## Quick start

Requires Python 3.11 or 3.12. Run from the repository root. On Windows, substitute `py -3.12` for `python` if you use the Python launcher.

```console
python -m revops build
python -m unittest discover -s tests -v
python -m revops report --as-of 2025-09-15
python -m revops bridge
python -m revops capstone
```

Build regenerates the CSV fixtures from a fixed seed and creates `build/lab.sqlite`. Make copies before editing generated CSVs. Command output uses integer USD cents. Start with the [company brief](docs/company.md) and refer to the [data dictionary](data/README.md) when tracing records.

## Learning path

Start with the beginner tasks, build an artifact, and then defend your decisions. The priority labs share a [Q3 operating packet](cases/quarter-close.md) and have separate reference solutions. Use the [competency assessment](assessments/README.md) to score a portfolio submission or mock interview.

| Lab | Deliverable | Passing check |
| --- | --- | --- |
| [01 CRM architecture and Salesforce administration](labs/01-crm.md) | Object map, stage gate, access matrix, and owner queue | Reproduce positive and negative tests as two user personas |
| [02 Data governance and API ingestion](labs/02-integrity.md) | Incident disposition, replay contract and export | Distinguish format, identity and approval failures and verify retry behavior |
| [03 Executive reporting](labs/03-reporting.md) | One-page briefing with SQL appendix | Reconcile a live report against frozen bookings and propose two decisions |
| [04 Deal scoping and deal desk](labs/04-deal-desk.md) | Quote worksheet and approval queue | Quote $21,600 ARR and $48,200 TCV and verify approval boundaries |
| [05 Pipeline forecasting](labs/05-forecast.md) | Dated management call and pipeline bridge | Tie balances and defend each override with buyer evidence |
| [06 Territories and quotas](labs/06-planning.md) | Territory map, quota allocation, and ramp sensitivity | Route all 72 accounts and allocate exactly $1.8M |
| [07 Sales compensation](labs/07-compensation.md) | Baseline ledger and adjustment packet | Correct a disputed split and preserve the approved statement history |
| [08 Quarter close and agent review](labs/08-capstone.md) | Evidence-backed memo and reconciled operating package | Pass the capstone rubric and validate agent tool boundaries |
| [09 Deal desk and quote-to-cash](labs/09-quote-to-cash.md) | Approved release and invoice exception plan | Reconcile booked ARR, TCV, billing and cash for four deals |
| [10 Territory and sales capacity](labs/10-capacity.md) | Base and downside model with transfer preview | Explain the target gap and protect late-stage pipeline on transfer |
| [11 Retention, renewals and expansion](labs/11-renewals.md) | Calendar, retention bridge and CS handoff | Tie a six-contract cohort and distinguish unsigned exposure from churn |
| [12 Live Salesforce practicum](salesforce/practicum.md) | Configured org, operating reports and repaired failures | Demonstrate repeat import, access, validation and Flow behavior with org evidence |
| [13 Agentic investigation](labs/13-investigation.md) | Evidence traces and reviewed recommendations | Complete two investigation rounds and reject unsupported drafts |

Use the [lifecycle case](cases/lifecycle.md) for labs 09–13 and score your evidence against the [advanced competency assessment](assessments/lifecycle.md).

## Repository layout

- `data/` contains deterministic synthetic exports and their dictionary.
- `sql/` defines the warehouse grain and quarterly report.
- `revops/` contains the reference implementation and command-line workflows.
- `salesforce/` contains portable training-org setup, SOQL, and REST fixtures.
- `labs/` contains tutorials, exercises, and checks.
- `tests/` and `.github/workflows/` verify local behavior and fixture reproducibility on pushes and pull requests.

Read the [curriculum review](docs/curriculum-review.md) and [roadmap](ROADMAP.md) for changes by release. The [contribution guidelines](CONTRIBUTING.md) describe how to add a scenario. The project is available under the [MIT License](LICENSE).
