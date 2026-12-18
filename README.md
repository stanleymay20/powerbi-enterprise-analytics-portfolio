# Power BI Enterprise Analytics Portfolio | Stanley Osei-Wusu

Six business intelligence case studies designed for a professional portfolio. Each focuses on a concrete management decision, not just charts. All datasets are fictional and generated deterministically; they do not represent any real employer or customer.

## Projects

| Project | Decision focus | Status |
|---|---|---|
| [01 Retail Performance](01-retail-performance/) | Revenue, margins, store and category performance | Source starter |
| [02 Supplier Risk](02-supplier-risk/) | Procurement commitments, OTIF and supplier interventions | Source starter |
| [03 Financial Planning](03-financial-planning/) | Operating profit and favorable budget variance | Source starter |
| [04 Manufacturing OEE](04-manufacturing-oee/) | Capacity loss, OEE and quality | Source starter |
| [05 Customer Revenue](05-customer-revenue/) | MRR, churn and cohort retention | Source starter |
| [06 Service Reporting](06-service-reporting/) | SLA performance, service backlog, refresh and management reporting | Source starter |

## Reproduce the datasets

Requires Python 3.10+ and the standard library only.

```bash
python scripts/generate_data.py
python scripts/validate_data.py
```

Generated CSVs are intentionally excluded from Git; use the script to recreate them locally. Each folder includes Power Query M scripts, DAX measures, business/report requirements, and independent reference KPIs. Source checks are automated in CI. A green data check is not a Power BI report acceptance test.

## Build in Power BI Desktop (Windows)
Follow the individual README files. Save reports as Power BI Project (.pbip) files for reviewable report and semantic model source. Capture real screenshots and document a performance check before updating each status.

## Quality gates
- Clear fact grain, conformed date dimension, one-to-many relationships and filter direction.
- Typed Power Query ingestion, explicit null handling and repeatable data generation.
- DAX measures with explicit denominators, cutoff and aggregation definitions.
- Reconcile native Power BI results with independent data reference values.
- Validate slicers, drill-through, accessibility, refresh and performance in Desktop.
- Add a short case study summarizing findings, decision recommendations, assumptions and limitations.
- No existing company data, unverified compliance claims, or fictional results represented as real customer achievements.

## Learning sequence
Start with 06 (service reporting) and 01 (retail), then 03 finance, 02 supplier, 04 manufacturing and 05 customer. Validate each project before starting feature expansion.

## Status
Source data contracts have been checked locally. Native reports, DAX evaluation and screenshots remain pending.
