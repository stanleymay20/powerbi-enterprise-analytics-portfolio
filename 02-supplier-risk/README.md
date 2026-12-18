# Procurement Concentration Intelligence

**Independent real-data case study | 4,798 validated observations | Native PBIP draft; Desktop acceptance pending.**

**Source:** World Bank Group Corporate Procurement Contract Awards, DS00028. See the [source register](../SOURCES.md) for attribution and original data terms.

![Source-derived Python chart preview (not Power BI screenshot)](preview.png)

## Business question

**Audience:** Procurement leadership. Where is major award exposure concentrated and where is amount disclosure incomplete?

## Evidence and recommended decision

Reported award value is $2.77bn; top ten supplier name-country combinations account for 24.29% of disclosed amount. Review strategic categories and exposure, separately from undisclosed amounts.

## Model and report

Fact table: `FactAwards`. The following lookup tables filter the fact in one direction:

- DimDate[Date] (1) → FactAwards[Date] (*)
- DimSupplier[SupplierKey] (1) → FactAwards[SupplierKey] (*)
- DimCommodity[CommodityKey] (1) → FactAwards[CommodityKey] (*)
- DimInstitution[InstitutionKey] (1) → FactAwards[InstitutionKey] (*)

The [editable project](report/Enterprise.pbip) contains an executive view, a drivers/exceptions view and a third decision page, with a total of 17 native visual containers, including two slicers and page headings. [M queries](power-query/) and [DAX measures](dax/measures.dax) are supplied for review and remediation.

## Initial snapshot reference KPIs

| Metric | Value |
|---|---:|
| Reported award value USD | 2.77408e+09 |
| Award records | 4,798 |
| Value disclosed records | 4,299 |
| Suppliers (name-country combinations) | 3,131 |
| Top 10 supplier value share | 0.242869 |
| Supplier HHI (0-10000) | 142.759 |

Ratios are stored as decimal fractions in [qa.json](qa.json). For financial benchmarking, the four reference KPIs are explicitly for year ending 2026. Data freshness is historical/as downloaded, not a live operational feed.

## Limitations

The disclosed set covers major awards, not all procurement activity. 499 records have unknown award amount, one exact duplicate was removed. Selection numbers repeat, so row IDs are analytical surrogates. Threshold changed in FY2025; IDIQ amounts may be omitted. Not spend paid, OTIF, delivery or demonstrated supplier risk.

## Independent reconciliation

6 original KPI values matched the independent SQLite computation; 2 source-grain/value checks passed. 30 executable DAX tests are prepared across full and filtered scenarios. [Expected results](acceptance/expected.csv) · [DAX query](acceptance/reconcile.dax) · [SQL evidence](acceptance/reconciliation.json). Desktop execution pending.

## Acceptance

1. Run the [Windows acceptance guide](../WINDOWS-ACCEPTANCE.md) to download and normalize source data, reconcile SQL values, and prepare a local PBIP copy.
2. Refresh, execute acceptance/reconcile.dax in DAX Query View, verify relationship cardinality and filter direction, check date sorting, and test the slicers/cross-filter behaviour.
3. For high-cardinality categorical charts, apply and label a meaningful Top N filter; examine legibility.
4. Capture Power BI Desktop screenshots, review accessibility and visual performance, and record the results before declaring the report complete.

This is an independently developed case study, not a project commissioned by the source organization.
