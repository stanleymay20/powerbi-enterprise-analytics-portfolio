# Power BI Desktop acceptance — release checklist

The portfolio's PBIR JSON and custom theme were checked against public Microsoft schemas, and real-data KPIs independently reconciled using Python and SQLite. **These checks do not prove DAX calculation, refresh, visual rendering, or performance in Power BI.** Complete the following acceptance on a Windows machine before using the reports as finished work samples.

## Start with one project

For the EDEKA-style retail/BI use case, start with Service Reporting (06), then Retail (01). Download or clone the repository. Open PowerShell in its top-level directory. Install Python 3.12 and current Power BI Desktop from their official sources. The commands below run the portfolio's scripts and generate data from original providers; no API key or private business dataset is required.

```powershell
py -m pip install -r requirements.txt
py scripts/refresh.py --project 06-service-reporting
py scripts/reconcile.py --project 06-service-reporting
py scripts/prepare_windows.py --project 06-service-reporting
```

Open `.local-reports/06-service-reporting/Enterprise.pbip` in Desktop. The script creates a local copy with the actual data folder in the Power Query parameter. It does not change the tracked PBIP source or overwrite an existing local project. If Desktop prompts to enable/upgrade PBIR or model format, review its prompt and save changes locally. If the project will not open, use the project's M files and DAX definitions to recreate the model, following its README.

For other projects substitute the folder name. If refreshing finance, set an SEC fair-access user agent with your own appropriate contact information first.

## Acceptance gates per project

| Gate | Test | Evidence |
|---|---|---|
| A1 | Open PBIP in current Power BI Desktop; no file/format errors. | Desktop version and open status. |
| A2 | Refresh all queries; zero load errors; compare fact rows and dimension keys to refreshed QA output. | Refresh screenshot and fact row count. |
| A3 | Inspect Model view: one-to-many dimension relationships, active single-direction filtering, marked date table where appropriate, sorted month labels. | Model screenshot. |
| A4 | Open DAX Query View. If the prepared query tab is not visible, paste `acceptance/reconcile.dax`, run it, and check every Status is PASS. | Export results and confirm no FAIL. |
| A5 | Test three report pages. Click each slicer, check chart interactions and verify card outputs against expected filtered rows. Clear all filters afterward. | Before/after screenshots. |
| A6 | Confirm custom theme loaded; otherwise import the project's `theme.json` using View → Themes → Browse for themes. Check title, KPI formatting, contrast, readable category labels, chronological order and ranked SKUs. | Screenshot each full page; no clipping or mislabeled units. |
| A7 | Run Performance Analyzer during refresh of the visuals; capture visual query timings. Record observed timings, hardware and report size. | Performance Analyzer export, no invented timing claims. |
| A8 | Recheck actual source limitations. All outputs are independent case studies from public data, never client-delivered projects. | Readme notes and case-study summary. |
| A9 | Save the validated project and commit only reviewed PBIP definitions, M, DAX, genuine screenshots and QA evidence. Remove private local paths, local caches, downloaded raw data and personal identifiers. | Git diff and commit. |

If any check fails, capture the complete error or the mismatched row in DAX Query View. Do not silently relax the threshold. Compare field types and filter context; correct the computation or report and repeat. If a data provider updates the source, regenerate the normalized files and the acceptance cases against the new snapshot and update source hashes.

## Test coverage at initial snapshot

| Project | Scenarios | DAX cases |
|---|---|---:|
| Retail | All, UK, January 2011 | 30 |
| Procurement | All, consulting, 2024 | 30 |
| Financial benchmarking | All, Walmart, Target | 42 |
| Manufacturing energy | All, light load, weekend | 27 |
| Customer conversion | All, cellular, previously successful | 24 |
| Service reporting | All, June 2025 opening cohort, PWD | 33 |
| **Total** | **18** | **186 (pending actual DAX execution)** |

Project `acceptance/expected.csv` contains SQL-derived expected numbers, numeric tolerances and pending desktop status. The executable DAX query includes actual, expected, tolerance and PASS/FAIL columns. SQL reconciliation evidence is in project `acceptance/reconciliation.json`.

**Special checks:** Retail SKU ranking should show only ranks 1–10 (ties included, blank outside rank); check card totals and the partial December 2011. Finance FY26 measures must respect any incompatible year filter; the explicitly labeled 2026 vs 2025 margin delta is a fixed-period comparison. Service monthly backlog is as of the selected date and only includes the 2025 opening cohort. Confirm the graph reaches the verified year-end value.

References: [Power BI DAX Query View](https://learn.microsoft.com/power-bi/transform-model/dax-query-view); [Report themes](https://learn.microsoft.com/power-bi/create-reports/report-themes-create-custom); [PBIR report format](https://learn.microsoft.com/power-bi/developer/projects/projects-report).
