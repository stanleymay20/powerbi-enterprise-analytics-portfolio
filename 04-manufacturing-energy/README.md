# Industrial Energy Intelligence

**Independent real-data case study | 35,040 validated observations | Native PBIP draft; Desktop acceptance pending.**

**Source:** DAEWOO Steel Co. Ltd, Gwangyang, South Korea; UCI Steel Industry Energy Consumption. See the [source register](../SOURCES.md) for attribution and original data terms.

![Source-derived Python chart preview (not Power BI screenshot)](preview.png)

## Business question

**Audience:** Plant energy manager. Which time intervals and load patterns should be investigated for demand management and low power factor?

## Evidence and recommended decision

959,636.71 kWh observed across 35,040 intervals; max interval-average demand 628.72 kW. 19,207 intervals show reported lagging power factor below the analyst threshold of 90%. Examine repeat demand peaks and validate the equipment process before an engineering intervention.

## Model and report

Fact table: `FactEnergy`. The following lookup tables filter the fact in one direction:

- DimDate[Date] (1) → FactEnergy[Date] (*)
- DimLoad[LoadKey] (1) → FactEnergy[LoadKey] (*)

The [editable project](report/Enterprise.pbip) contains an executive view and a drivers/exceptions view with a total of 8 native visual definitions, including a slicer. [M queries](power-query/) and [DAX measures](dax/measures.dax) are supplied for review and remediation.

## Initial snapshot reference KPIs

| Metric | Value |
|---|---:|
| Energy kWh | 959,637 |
| Peak interval-average demand kW | 628.72 |
| Mean interval-average demand kW | 109.548 |
| Intervals with lagging PF below 90% | 19,207 |

Ratios are stored as decimal fractions in [qa.json](qa.json). For financial benchmarking, the four reference KPIs are explicitly for year ending 2026. Data freshness is historical/as downloaded, not a live operational feed.

## Limitations

Average demand derived as 4 × 15-minute energy, not instantaneous peak. Original timestamps represent end-of-interval; assigned to interval start. No OEE, product throughput, electricity tariff or verified emissions calculation; no claim of realized savings.

## Acceptance

1. Run the root instructions to download and normalize source data and prepare a local PBIP copy.
2. Refresh, compare full-context measure values to qa.json, verify relationship cardinality and filter direction, check date sorting, and test the slicer/cross-filter behaviour.
3. For high-cardinality categorical charts, apply and label a meaningful Top N filter; examine legibility.
4. Capture Power BI Desktop screenshots, review accessibility and visual performance, and record the results before declaring the report complete.

This is an independently developed case study, not a project commissioned by the source organization.
