# Public Service SLA and Backlog Intelligence

**Independent real-data case study | 276,093 validated observations | Native PBIP draft; Desktop acceptance pending.**

**Source:** City of Boston 311 service requests, 2025 export. See the [source register](../SOURCES.md) for attribution and original data terms.

![Source-derived Python chart preview (not Power BI screenshot)](preview.png)

## Business question

**Audience:** Public service performance manager. Which departments and categories have the largest overdue 2025 cohort backlog, and where should triage focus?

## Evidence and recommended decision

276,093 requests opened in 2025; 74,320 remained without a recorded closure at year-end, including 66,053 overdue open requests with a usable target. Among closed-by-cutoff requests with a target, 89.17% closed by target. Review the high-volume department queues and target coverage before service redesign.

## Model and report

Fact table: `FactRequests`. The following lookup tables filter the fact in one direction:

- DimDate[Date] (1) → FactRequests[Date] (*)
- DimDepartment[DepartmentKey] (1) → FactRequests[DepartmentKey] (*)
- DimReason[ReasonKey] (1) → FactRequests[ReasonKey] (*)
- DimNeighborhood[NeighborhoodKey] (1) → FactRequests[NeighborhoodKey] (*)

The [editable project](report/Enterprise.pbip) contains an executive view, a drivers/exceptions view and a third decision page, with a total of 17 native visual containers, including two slicers and page headings. [M queries](power-query/) and [DAX measures](dax/measures.dax) are supplied for review and remediation.

## Initial snapshot reference KPIs

| Metric | Value |
|---|---:|
| Requests opened in 2025 | 276,093 |
| Closed by 2025 year end | 201,773 |
| Backlog at 2025 year end | 74,320 |
| Closed cases with target | 183,639 |
| On-time closure rate (closed with target) | 0.891662 |
| Elapsed median resolution hours | 6.11443 |
| Overdue open at year end | 66,053 |

Ratios are stored as decimal fractions in [qa.json](qa.json). For financial benchmarking, the four reference KPIs are explicitly for year ending 2026. Data freshness is historical/as downloaded, not a live operational feed.

## Limitations

Opened cohort only; does not include 2024 and earlier openings. Cutoff 2026-01-01 at midnight (source local timestamps). On-time rate excludes cases without target and open cases; overdue open shown separately. Elapsed hours not business-hours SLA. Closed date is recorded administrative closure, not proof of satisfaction. No addresses, photos or free text retained.

## Independent reconciliation

7 original KPI values matched the independent SQLite computation; 5 source-grain/value checks passed. 33 executable DAX tests are prepared across full and filtered scenarios. [Expected results](acceptance/expected.csv) · [DAX query](acceptance/reconcile.dax) · [SQL evidence](acceptance/reconciliation.json). Desktop execution pending.

## Acceptance

1. Run the [Windows acceptance guide](../WINDOWS-ACCEPTANCE.md) to download and normalize source data, reconcile SQL values, and prepare a local PBIP copy.
2. Refresh, execute acceptance/reconcile.dax in DAX Query View, verify relationship cardinality and filter direction, check date sorting, and test the slicers/cross-filter behaviour.
3. For high-cardinality categorical charts, apply and label a meaningful Top N filter; examine legibility.
4. Capture Power BI Desktop screenshots, review accessibility and visual performance, and record the results before declaring the report complete.

This is an independently developed case study, not a project commissioned by the source organization.
