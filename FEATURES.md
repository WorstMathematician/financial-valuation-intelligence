# Feature inventory

| Feature | Implementation | Verification |
|---|---|---|
| Historical financial ETL | Curated 12 fiscal years, three issuers; optional SEC API | Snapshot checks, fixture tests; live access not tested |
| Cash-flow mathematics | NPV, conventional IRR, terminal and reverse DCF | Unit tests and original release pipeline |
| Capital budgeting | NPV, IRR, annuity break-even, interactive calculator | Unit and API tests |
| DCF risk | Bear/base/bull, SBC stress, sensitivity, 10k Monte Carlo | Executed; judgmental draws |
| Capital structure | CAPM, WACC, FCFF, FCFE, finance leases, cash/debt bridge | Executed and identity tests |
| Rate stress | Fixed-rate sensitivity holding base cash flows fixed | Executed CSV |
| Financial forecasting | Naive, trend, drivers, ridge, random forest | Expanding-window predictions and no-future-leakage test |
| Relative valuation | Revenue, EBIT, capex, FCF margins, price/sales and price/FCF | Executed; rounded market caps, period lag disclosed |
| Portfolio | Long-only min-variance and max-Sharpe, target frontier, walk-forward | Executed and constraint tests |
| Persistence | SQLite, CSV, source hash manifest | Integrity test |
| Serving | FastAPI read-only endpoints, interactive HTML | API integration tests; browser QA attempted, localhost navigation blocked |
| Streamlit | Optional standalone frontend | Syntax checked; optional dependency not installed in release environment |
| Packaging | Requirements, Dockerfile, CI, executed notebook | Local pipeline verified; remote CI/Docker build not executed |
| Research documentation | Case study and expanded paper | Reconciled to generated output |
