# Customer Campaign Conversion Intelligence

**Independent real-data case study | 41,188 validated observations | Native PBIP draft; Desktop acceptance pending.**

**Source:** Portuguese bank marketing (UCI Bank Marketing, bank-additional-full.csv). See the [source register](../SOURCES.md) for attribution and original data terms.

![Source-derived Python chart preview (not Power BI screenshot)](preview.png)

## Business question

**Audience:** Campaign operations manager. Which channels and prior outcomes correlate with successful term-deposit subscriptions?

## Evidence and recommended decision

4,640 positive labels among 41,188 contact records (11.27%). Historical cellular conversion is approximately 14.7% vs telephone 5.2%. Compare within prior campaign outcome/contact bands; do not conclude that changing channels alone causes uplift.

## Model and report

Fact table: `FactCampaign`. The following lookup tables filter the fact in one direction:

- DimChannel[ChannelKey] (1) → FactCampaign[ChannelKey] (*)
- DimPriorOutcome[PriorOutcomeKey] (1) → FactCampaign[PriorOutcomeKey] (*)

The [editable project](report/Enterprise.pbip) contains an executive view and a drivers/exceptions view with a total of 8 native visual definitions, including a slicer. [M queries](power-query/) and [DAX measures](dax/measures.dax) are supplied for review and remediation.

## Initial snapshot reference KPIs

| Metric | Value |
|---|---:|
| Contact records | 41,188 |
| Term deposit subscriptions | 4,640 |
| Record conversion rate | 0.112654 |
| Avg reported campaign contacts | 2.56759 |
| Avg last call seconds | 258.285 |

Ratios are stored as decimal fractions in [qa.json](qa.json). For financial benchmarking, the four reference KPIs are explicitly for year ending 2026. Data freshness is historical/as downloaded, not a live operational feed.

## Limitations

Rows are campaign observations, not necessarily distinct customers. Month is pooled month-of-year across the sample, not a true time series. Last call duration is post-contact information, unsuitable for pre-contact scoring. Demographic inputs excluded; no revenue, margin, A/B experiment or causal conclusions.

## Acceptance

1. Run the root instructions to download and normalize source data and prepare a local PBIP copy.
2. Refresh, compare full-context measure values to qa.json, verify relationship cardinality and filter direction, check date sorting, and test the slicer/cross-filter behaviour.
3. For high-cardinality categorical charts, apply and label a meaningful Top N filter; examine legibility.
4. Capture Power BI Desktop screenshots, review accessibility and visual performance, and record the results before declaring the report complete.

This is an independently developed case study, not a project commissioned by the source organization.
