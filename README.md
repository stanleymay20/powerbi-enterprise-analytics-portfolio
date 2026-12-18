# Enterprise Power BI Analytics Portfolio | Stanley Osei-Wusu

Six independent business intelligence case studies using **actual public records**, not fictional employer data. Designed to demonstrate analytical judgment, source lineage, Power Query, semantic modelling, DAX, and business recommendations.

**Current milestone (18 December 2026):** Real public source files actually downloaded and processed; 1,418,300 retained fact rows/observations across six projects. Independently reconciled KPI references (Python + SQLite), source checksums, editable PBIP drafts, and original source-derived executive dashboard previews are included. The six PBIP drafts contain **18 report pages, 102 native visual containers, and 62 DAX measures**. A common original report theme and 186 prepared DAX acceptance cases are provided. Desktop refresh, visual rendering and DAX execution still require acceptance on Windows; the previews below are not screenshots of Power BI. None of these case studies represents employment by or commissioned work for the data providers.

[Deutschsprachiger Überblick](README.de.md) · [Data provenance](SOURCES.md) · [Desktop acceptance](WINDOWS-ACCEPTANCE.md)

## Projects

| Project | Real source | Validated fact rows | Decision |
|---|---|---:|---|
| [01 Retail Trading Intelligence](01-retail-performance/) | UCI Online Retail II | 1,061,163 | Revenue and negative-line exposure |
| [02 Procurement Concentration](02-supplier-risk/) | World Bank Group corporate awards | 4,798 | Supplier concentration and disclosure |
| [03 Retailer Financial Benchmarking](03-financial-benchmarking/) | SEC EDGAR 10-K, Walmart/Target/Kroger | 18 company-years | Profitability and cash flow |
| [04 Industrial Energy Intelligence](04-manufacturing-energy/) | DAEWOO Steel via UCI | 35,040 | Energy consumption and demand |
| [05 Campaign Conversion Intelligence](05-customer-conversion/) | Portuguese bank marketing via UCI | 41,188 | Conversion and contact effectiveness |
| [06 Public Service SLA and Backlog](06-service-reporting/) | City of Boston 311, 2025 | 276,093 | Closure performance and overdue backlog |

Each case-study README includes a dashboard preview and a decision-oriented interpretation. See [source register](SOURCES.md), [KPI references](qa-summary.json), [SQL reconciliation](reconciliation-summary.json), and [static report/ theme checks](static-report-validation.json). Generated data and raw source snapshots are excluded from GitHub to avoid rehosting large external datasets or location-level records. The commit contains scripts and actual aggregate findings.

## Featured case study: retail trading

[![Retail trading executive preview from real UCI transactions](01-retail-performance/preview.png)](01-retail-performance/)

*Original Python chart preview generated using actual public data. It is not a Power BI Desktop screenshot.*

## Open the projects on Windows

1. Download/clone this repository. Install Python 3.12 and current Power BI Desktop.
2. In PowerShell, from the repository folder:

```powershell
py -m pip install -r requirements.txt
# Identify yourself with an appropriate contact address for SEC fair access:
$env:PUBLIC_DATA_USER_AGENT = "Your Name your-email@example.com"
py scripts/refresh.py
py scripts/build_reports.py
py scripts/reconcile.py
py scripts/validate_reports.py
py scripts/prepare_windows.py
```

3. Open each local `.local-reports/<project>/Enterprise.pbip` in Power BI Desktop. Apply changes and refresh the semantic model. The local copies point to the downloaded, normalized CSVs; there are no database credentials in Git.
4. In DAX Query View, execute the prepared `acceptance/reconcile.dax` and compare against expected SQL-derived values; inspect all three report pages, slicers, interactions and theme, resolve any mismatch, check visual performance and capture authentic screenshots. See [Windows acceptance](WINDOWS-ACCEPTANCE.md) for all nine gates.
5. The generated DAX/M sources remain available as a fallback if your Desktop installation cannot open a draft. Do not mark the reports complete until Desktop acceptance passes. To commit reviewed Desktop improvements, copy only validated project definitions back, preserving the placeholder DataRoot and excluding caches/local paths.

For one project only, use the `--project <folder>` option for refresh, reconciliation and Windows preparation, as documented in the [acceptance guide](WINDOWS-ACCEPTANCE.md).

## Analytical integrity

- Raw sources can be revised upstream; the initial snapshot files were hashed, and a later refresh produces new hashes and reference KPIs. Do not expect mutable sources to reproduce byte-for-byte forever.
- Financial periods are labeled by calendar year of fiscal year-end, not calendar-year earnings. Retail data does not contain costs or inventory balances. Procurement amounts are not payment totals or supplier performance. Energy data lacks output or downtime. Campaign records lack unique customer IDs and exact dates. Boston metrics are for the 2025 **opened cohort**, not all prior-year backlog.
- Independent SQLite scalar aggregates matched all 32 initial Python KPI reference values, plus 19 fact grain/value invariants passed. 186 SQL-derived full and filtered DAX cases are prepared; they are not executed DAX results. Data transformation, theme, PBIR schema and structural checks do **not** substitute for running Power BI.
- Source data retains the original providers' terms. Original project code and analysis are published for portfolio review; data licensing is documented separately.

## Structure

Each project contains the business README, real-data reference KPIs, schema, Power Query M, DAX measures, preview, and editable PBIP source (report and semantic model). Scripts automate data acquisition, cleaning, modelling, preview generation and static validation.
