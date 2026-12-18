# Retailer Financial Benchmarking

**Independent real-data case study | 18 validated observations | Native PBIP draft; Desktop acceptance pending.**

**Source:** SEC EDGAR annual financial statements, Walmart, Target, Kroger. See the [source register](../SOURCES.md) for attribution and original data terms.

![Source-derived Python chart preview (not Power BI screenshot)](preview.png)

## Business question

**Audience:** CFO / strategy analyst. How do operating margin, revenue and cash generation compare across public retail peers?

## Evidence and recommended decision

For fiscal years ending Jan/Feb 2026, combined reported revenue was $965.585bn and operating income was $36.832bn (weighted margin 3.81%). Target 4.88%, Walmart 4.18%, Kroger 1.28% (individual operating margins). Investigate differences in operating models and one-off costs before treating the gap as inefficiency.

## Model and report

Fact table: `FactFinancials`. The following lookup tables filter the fact in one direction:

- DimDate[Date] (1) → FactFinancials[Date] (*)
- DimCompany[CompanyKey] (1) → FactFinancials[CompanyKey] (*)

The [editable project](report/Enterprise.pbip) contains an executive view, a drivers/exceptions view and a third decision page, with a total of 17 native visual containers, including two slicers and page headings. [M queries](power-query/) and [DAX measures](dax/measures.dax) are supplied for review and remediation.

## Initial snapshot reference KPIs

| Metric | Value |
|---|---:|
| FY ending 2026 revenue USD | 9.65585e+11 |
| FY ending 2026 operating income USD | 3.6832e+10 |
| FY ending 2026 operating margin | 0.038145 |
| FY ending 2026 operating cash flow USD | 5.5438e+10 |

Ratios are stored as decimal fractions in [qa.json](qa.json). For financial benchmarking, the four reference KPIs are explicitly for year ending 2026. Data freshness is historical/as downloaded, not a live operational feed.

## Limitations

FY ending year is not calendar year. Use comparable consolidated US-GAAP metrics, USD, annual duration and latest filing at cutoff. Walmart total Revenues includes membership/other income; Target and Kroger use their available revenue tag. See per-metric filing provenance generated locally. No internal budgets, forecast or investment recommendation.

## Independent reconciliation

4 original KPI values matched the independent SQLite computation; 2 source-grain/value checks passed. 42 executable DAX tests are prepared across full and filtered scenarios. [Expected results](acceptance/expected.csv) · [DAX query](acceptance/reconcile.dax) · [SQL evidence](acceptance/reconciliation.json). Desktop execution pending.

## Acceptance

1. Run the [Windows acceptance guide](../WINDOWS-ACCEPTANCE.md) to download and normalize source data, reconcile SQL values, and prepare a local PBIP copy.
2. Refresh, execute acceptance/reconcile.dax in DAX Query View, verify relationship cardinality and filter direction, check date sorting, and test the slicers/cross-filter behaviour.
3. For high-cardinality categorical charts, apply and label a meaningful Top N filter; examine legibility.
4. Capture Power BI Desktop screenshots, review accessibility and visual performance, and record the results before declaring the report complete.

This is an independently developed case study, not a project commissioned by the source organization.
