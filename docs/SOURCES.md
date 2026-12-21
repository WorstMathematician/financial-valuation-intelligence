# Sources and data dictionary

## Provenance

| Source ID | Public source | Sections / fields |
|---|---|---|
| MSFT23 | https://www.microsoft.com/investor/reports/ar23/ | Consolidated income statements and cash flow statements: FY2021–FY2023 revenue, net cash from operations, additions to property and equipment |
| MSFT26 | https://www.sec.gov/Archives/edgar/data/789019/000119312526323660/msft-20260630.htm | Part II Item 8: FY2024–FY2026 revenue, operating cash flows, cash additions to property/equipment; Note 15: FY2026 year-end common shares 7,427 million; FY2026 SBC $12,405 million |
| MSFT26-TR | https://www.microsoft.com/investor/reports/ar26/index.html | Stock Performance: $100 reinvested in each benchmark at 6/30/2021, annual observations through 6/30/2026 |
| SEC-PRICE | https://www.sec.gov/Archives/edgar/data/831001/000191870426019048/form424b2.htm | Historical Information: June 30, 2026 MSFT close $373.02, cited by issuer from Bloomberg without independent verification |
| SEC-PRICE-CHECK | https://www.sec.gov/Archives/edgar/data/312070/000095010326009964/dp249431_424b2-9212ms.htm | Independent filing issuer corroborates same Bloomberg-reported price; not independent underlying price vendor |

Data snapshot assembled December 20, 2026 (Pacific time). Fiscal years end June 30. Sources are published financial filings and reported benchmark figures; inputs are manually transcribed numeric observations, not complete downloaded filing documents. Scenario assumptions are not sourced predictions.

## Dictionary

- `year`: fiscal year ending June 30; forecast years 2027–2031.
- `revenue_m`, `operating_cash_m`, `cash_capex_m`: reported USD millions; cash capex recorded as a positive cash outflow in this project.
- `fcf_m`: operating cash less cash capex, derived non-GAAP measure.
- `cfo_margin`, `capex_margin`, `fcf_margin`: respective flows divided by revenue; `capex_to_cfo`: cash capex / CFO.
- `*_yoy`: fractional growth versus prior fiscal year, missing for first observation.
- `MSFT`, `SP500`, `NASDAQ_Computer`: published normalized wealth, not stock prices; dividends already reinvested.
- `benchmark_price`: historical nominal per-share quote, not adjusted-close total-return data.
- `shares_m`: year-end common shares outstanding in millions, held fixed in scenario valuation.
- `sbc_margin_stress`: approximate reported FY2026 stock compensation / revenue, used as an additional economic-cost stress, not a forecast of dilution.
- `discount`, `terminal_growth`, `growth`, `cfo_margin`, `capex_margin`: judgmental assumptions; margin targets reached linearly in year five.
- `projected_irr`: conditional annual IRR on historical benchmark entry price and modeled distributable cash flows plus terminal exit; not actual shareholder returns.
- `realized_index_irr`: annualized reported reinvested wealth growth, with no interim withdrawals.

## Expanded snapshot (v2)

Additional source identifiers and exact sections:

| ID | URL | Fields |
|---|---|---|
| MSFT17 | https://www.microsoft.com/investor/reports/ar17/ | FY2015–17 consolidated income and cash flow statements |
| MSFT20 | https://www.microsoft.com/investor/reports/ar20/ | FY2018–20 consolidated income and cash flow statements; stock performance FY2015–20 |
| MSFT24 | https://www.microsoft.com/investor/reports/ar24/ | Stock performance FY2019–24; use 2020–21 growth to bridge segments |
| MSFT25 | https://www.microsoft.com/investor/reports/ar25/ | FY2023 operating income |
| MSFT26 | https://www.microsoft.com/investor/reports/ar26/ | FY2026 income, balance sheet, cash flow statements and notes: debt, tax, leases |
| GOOG25 | https://www.sec.gov/Archives/edgar/data/1652044/000165204426000018/goog-20251231.htm | 2023–25 consolidated revenue, operating income, CFO, gross purchases of PPE |
| AMZN25 | https://www.sec.gov/Archives/edgar/data/1018724/000101872426000004/amzn-20251231.htm | Same fields; gross purchases before asset-sale proceeds and incentives |
| CMC-MSFT | https://companiesmarketcap.com/microsoft/marketcap/ | Rounded 2025 calendar-end market cap |
| CMC-GOOG | https://companiesmarketcap.com/alphabet-google/marketcap/ | Rounded 2025 calendar-end market cap, Alphabet company-wide |
| CMC-AMZN | https://companiesmarketcap.com/amazon/marketcap/ | Rounded 2025 calendar-end market cap |

All added statement observations are manually transcribed public facts, not synthetic data. `history_extended.csv` uses 2017-vintage 2015–17 revenue, then 2020-vintage 2018–20 and original snapshot thereafter. Revenue recognition revisions create a comparability discontinuity; historical forecasts use these retrospective values, not contemporaneous filing vintages. Return segments are individually normalized to 100; only within-segment ratios are chained. FY2020 overlap is taken from the first segment, FY2021 from the FY2024 report, and FY2022–26 from FY2026. Rounding causes small differences from a long uninterrupted index series. No synthetic price path is created.

`enterprise_inputs.json` mixes reported anchor values and expressly assumed parameters. `depreciation_proxy_m` includes depreciation, amortization and other cash-flow adjustments, not pure D&A. Finance lease asset originations are added to cash capex to approximate total reinvestment; operating leases remain operating expenses and are excluded from debt. NWC is narrowly defined as receivables + inventory − accounts payable − short-term unearned revenue; excludes other operating balances. Debt includes reported fair value of conventional debt and carrying value of finance leases; book debt used for financing forecasts. All cash and short-term investments treated as nonoperating in valuation, without a minimum cash requirement. Long-term equity investments excluded conservatively; no separate stock-based compensation dilution model. Cost of debt, risk-free rate, ERP and long-run margins are analyst assumptions, not live market observations. Tax rate is reported consolidated effective tax proxy. Shares fixed at FY-end.

Market caps are third-party rounded equity market values dated December 31, 2025, not EV. Microsoft FY2025 fundamentals end 184 days earlier; Alphabet/Amazon calendar FY2025 statements became available after market date. Multiples are retrospective snapshots, not point-in-time signals. `GOOGL` denotes Alphabet consolidated company, not a class-specific equity capitalization. Peer median uses only two peers; implied values are illustrative and not robust. Cash FCF is gross cash capex definition (not Amazon's net capex FCF). Data provenance hashes cover curated input files; source web documents themselves are not embedded.
