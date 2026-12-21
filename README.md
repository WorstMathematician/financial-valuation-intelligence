# Financial Valuation Intelligence

**A reproducible applied-finance and data-science research platform** | v2.0.0 | December 2026 snapshot

Study how cloud infrastructure investment changes free cash flow, valuation and capital allocation. Microsoft is the primary case; Alphabet and Amazon provide consolidated company comparables. This is an educational research project, not investment advice, a live trading system, or an estimate of an identified AI project's actual IRR.

## Quick start

Python 3.11+; run from the repository root. The offline build needs no credentials or external data requests.

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python src/build.py
python -m pytest -q
python -m uvicorn api:app --app-dir src --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000 for the built-in browser dashboard and http://127.0.0.1:8000/docs for OpenAPI documentation. API and dashboard are local-only by default; there is no authentication. Optional Streamlit UI: `pip install -r requirements-dashboard.txt` then `streamlit run dashboard/streamlit_app.py`. Docker: `docker build -t valuation-lab .` then `docker run --rm -p 127.0.0.1:8000:8000 valuation-lab`.

## Research results

- Microsoft cash FCF fell from $71.611B in FY2025 to $66.987B in FY2026 despite CFO growth. Lease-originated assets are separate from cash capex.
- Original cash-flow proxy DCF: $97.03 / $249.24 / $485.73 per share under bear/base/bull assumptions; benchmark $373.02 on June 30, 2026. These are conditional, not target prices.
- Expanded FCFF valuation: $143.40 / $627.16 / $2,300.73 at scenario WACCs of 7.57% / 5.57% / 4.57%; the very low estimated annual beta (0.328) is unstable and drives extreme terminal sensitivity. At fixed 8%, 10%, 12% WACC, base FCFF yields $309.51 / $214.15 / $161.49. Do not privilege the raw CAPM outputs.
- Five held-out annual forecasts: naive MAE $7.277B; ridge $10.771B; random forest $10.995B. The small sample favors simplicity; no claim of predictive edge.
- Eleven annual total-return observations across MSFT and two overlapping equity indices; six annual walk-forward allocations. Portfolio results exclude fees and taxes and are not investable index quotes.

![Historical cash flows](outputs/history_extended.png)
![Enterprise DCF](outputs/enterprise_dcf.png)
![Forecast comparison](outputs/ml_backtest.png)

## Architecture

```mermaid
flowchart LR
  A[Public annual reports] --> B[Curated CSV and JSON]
  X[SEC Company Facts] --> Y[Optional dated cache and provenance]
  B --> C[Validated offline build]
  C --> D[DCF and capital budgeting]
  C --> E[Time-series and ML backtests]
  C --> F[Peer and portfolio analysis]
  D --> G[CSV PNG SQLite]
  E --> G
  F --> G
  G --> H[Read-only FastAPI and dashboards]
  G --> I[Research notebook and report]
```

| Module | Responsibility |
|---|---|
| `src/model.py`, `src/run.py` | Original NPV, IRR, reverse DCF, scenario DCF, Monte Carlo |
| `src/enterprise.py` | CAPM, WACC, FCFF/FCFE, lease financing and terminal bridge |
| `src/analytics.py` | Lagged features, five forecast models, peers, constrained optimization |
| `src/sec_etl.py` | SEC Company Facts extraction with filing cutoff, accession and raw hash |
| `src/build.py` | Offline reproducible pipeline, figures, manifest and SQLite |
| `src/api.py`, `dashboard/` | Validated local API, browser dashboard and optional Streamlit |
| `tests/` | Mathematical, data, no-lookahead, optimization and API tests |
| `docs/` | Research report, source dictionary, methodology and deployment notes |

## Optional live ingestion

Set `SEC_USER_AGENT` to your actual organization/name and contact email, then run `python src/sec_etl.py --as-of 2026-12-20`. It writes raw Company Facts JSON, long-form facts and hash manifests under `data/sec_cache/`. The extractor chooses the latest eligible annual fact per metric and period as of the cutoff. It does not automatically reconcile taxonomy changes, custom tags or missing facts, nor replace the curated benchmark. Inspect and reconcile its output before promoting any new snapshot. SEC access requirements: https://www.sec.gov/search-filings/edgar-application-programming-interfaces. Live retrieval was not exercised in the release environment; fixture tests cover normalization and revision cutoff.

## Documentation

- [Research paper](docs/RESEARCH_REPORT.md)
- [Original case study](docs/CASE_STUDY.md)
- [Source provenance and dictionary](docs/SOURCES.md)
- [Release verification and limitations](docs/VALIDATION.md)
- [Feature inventory](FEATURES.md)
- [Research notebook](research.ipynb)

The curated snapshot is retrospective and not a point-in-time fundamentals database. The FY2026 filing became public after the June 30 benchmark price; comparisons are retrospective, not an executable June 30 trading rule. The models do not establish causation or claim a verified real-project IRR. No GitHub push or public deployment is included in this release. See VALIDATION.md for the browser QA restriction and other environment-dependent checks.
