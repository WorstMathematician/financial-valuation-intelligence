# Validation and release notes

## Local release checks

- Offline pipeline executed end-to-end, including 10,000 seeded Monte Carlo draws and all added analyses.
- `python -m pytest -q` passed 19 tests (see `outputs/release_tests.txt`).
- API health, allowed tables, invalid tables, invalid query parameters, NPV/IRR endpoint and dashboard HTML response tested in process.
- SQLite integrity checked; uniqueness indexes on fiscal year, peer-year and scenario-year.
- Temporal test changes FY2026 outcome and verifies every forecast remains unchanged; portfolio constraints tested.
- SEC parser tested on artificial fixture with annual/quarterly forms and restatements across cutoff. Live SEC HTTP retrieval not verified; requires a real contact email and network access. The curated source data remain the reproducible default.
- The optional Streamlit application is supplied, not runtime-tested because Streamlit is not installed here. The default HTML dashboard uses the tested API; browser visual and interaction QA were attempted but Chromium navigation to localhost was blocked by the environment administrator (ERR_BLOCKED_BY_ADMINISTRATOR). No visual pass is claimed.
- Research notebook executed successfully using Jupyter nbconvert; executed copy included.
- CI workflow and Dockerfile supplied; hosted CI and Docker image build not run here. Dependency ranges are specified; `outputs/environment.txt` records the actual local versions. No promise of cross-platform identical floating-point bytes.
- No authenticated/public deployment, load test, financial audit or security review performed. API intended for localhost; add authentication, TLS, rate limiting, monitoring and deployment controls before public service.

## Important modeling decisions

- Retain original six-year proxy analysis unchanged for traceability; extended history is a separate dataset and analysis.
- Use an annual beta with explicit stress analysis, not a false precision market WACC. Terminal cash flow rebuilt using steady-state margins.
- Do not compare peer EV multiples without consistent debt/cash inputs. Use market-cap multiples, with dates and weaknesses disclosed.
- No invented project-level cash flows presented as actual. No claims of outperformance from five annual forecast observations.
