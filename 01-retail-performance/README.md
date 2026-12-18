# Retail Trading Intelligence

**Independent real-data case study | 1,061,163 validated observations | Native PBIP draft; Desktop acceptance pending.**

**Source:** UK-based online retailer, UCI Online Retail II. See the [source register](../SOURCES.md) for attribution and original data terms.

![Source-derived Python chart preview (not Power BI screenshot)](preview.png)

## Business question

**Audience:** Retail commercial manager. Which countries, products and periods drive sales and negative invoice exposure?

## Evidence and recommended decision

Approximately £19.43m net invoiced value across the retained historical lines; £1.53m in negative line value, with 40,076 positive sales invoices. Investigate credit/negative-value concentration before making assortment or returns-policy decisions.

## Model and report

Fact table: `FactSales`. The following lookup tables filter the fact in one direction:

- DimDate[Date] (1) → FactSales[Date] (*)
- DimProduct[ProductKey] (1) → FactSales[ProductKey] (*)
- DimCountry[CountryKey] (1) → FactSales[CountryKey] (*)

The [editable project](report/Enterprise.pbip) contains an executive view and a drivers/exceptions view with a total of 8 native visual definitions, including a slicer. [M queries](power-query/) and [DAX measures](dax/measures.dax) are supplied for review and remediation.

## Initial snapshot reference KPIs

| Metric | Value |
|---|---:|
| Net invoiced value GBP | 1.94349e+07 |
| Positive sales GBP | 2.09615e+07 |
| Negative line value GBP | 1.52704e+06 |
| Sales invoices | 40,076 |
| Net units | 1.09293e+07 |
| Credit or negative lines | 19,494 |

Ratios are stored as decimal fractions in [qa.json](qa.json). For financial benchmarking, the four reference KPIs are explicitly for year ending 2026. Data freshness is historical/as downloaded, not a live operational feed.

## Limitations

Invoice lines are not profit; the source has no COGS, inventory availability, store-level data or sales targets. Duplicate invoice lines can be legitimate. December 2011 is partial (through 9 December). Negative lines are a credit/adjustment proxy, not a verified physical-return rate.

## Acceptance

1. Run the root instructions to download and normalize source data and prepare a local PBIP copy.
2. Refresh, compare full-context measure values to qa.json, verify relationship cardinality and filter direction, check date sorting, and test the slicer/cross-filter behaviour.
3. For high-cardinality categorical charts, apply and label a meaningful Top N filter; examine legibility.
4. Capture Power BI Desktop screenshots, review accessibility and visual performance, and record the results before declaring the report complete.

This is an independently developed case study, not a project commissioned by the source organization.
