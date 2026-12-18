# Public data provenance

Snapshot retrieved **2026-12-18**. See project qa.json for raw-file hashes, byte sizes, retained row counts, exclusions and independent KPI values. No source provider has endorsed this portfolio. The repository does not redistribute the underlying raw files.

| Project | Provider / source | Rights and limitations |
|---|---|---|
| Retail | Daqing Chen (2012), [Online Retail II, UCI](https://doi.org/10.24432/C5CG6D). [Repository](https://archive.ics.uci.edu/dataset/502/online+retail+ii) | CC BY 4.0; actual anonymized UK online retailer, Dec 2009–Dec 2011. Transformed, with invalid/non-invoice/zero price lines excluded and customer identifiers removed. |
| Procurement | World Bank Group, [Corporate Procurement Contract Awards, DS00028](https://financesone.worldbank.org/d/DS00028), [API documentation](https://financesone.worldbank.org/api-explorer?id=DS00028) | CC BY 4.0. Large-value awards only; disclosure thresholds changed in FY2025. IDIQ values may not be disclosed; supplier registration location is not origin. |
| Finance | US SEC [EDGAR Company Facts API](https://www.sec.gov/search-filings/edgar-application-programming-interfaces), CIKs 104169, 27419, 56873. | Public filings. Data as filed; respect SEC fair access, identify yourself in automated requests. Fiscal-year ended January/February, consolidated USD facts, 10-K/10-K/A and latest filing at snapshot cutoff. |
| Energy | Sathishkumar V E, Changsun Shin, Yongyun Cho (2021), [Steel Industry Energy Consumption](https://doi.org/10.24432/C52G8C), [UCI](https://archive.ics.uci.edu/dataset/851/steel+industry+energy+consumption) | CC BY 4.0; measured 15-minute energy records from DAEWOO Steel, South Korea; 2018. Transformed end timestamps to interval starts. |
| Conversion | S. Moro, P. Rita, P. Cortez (2014), [Bank Marketing](https://doi.org/10.24432/C5K306), [UCI](https://archive.ics.uci.edu/dataset/222/bank+marketing) | CC BY 4.0. bank-additional-full.csv, 41,188 records, May 2008–Nov 2010. Demographic fields excluded; no unique customer identifier, no exact calendar dates. |
| Service | City of Boston, Analyze Boston, [311 Service Requests](https://data.boston.gov/dataset/311-service-requests), [2025 export](https://data.boston.gov/dataset/311-service-requests/resource/9d7c2214-4709-478a-a2e8-fb2020a5bb94); official [CKAN metadata](https://data.boston.gov/api/3/action/package_show?id=311-service-requests). | Open Data Commons PDDL, per official package metadata. Excludes street/address/coordinates, photos, and free text. Annual cohort closed as at 2025-12-31. Source snapshots may be revised. |

[Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/); [Open Data Commons PDDL](https://opendatacommons.org/licenses/pddl/1-0/).

Power BI source format references: [Semantic model projects](https://learn.microsoft.com/power-bi/developer/projects/projects-dataset), [Report projects / PBIR](https://learn.microsoft.com/power-bi/developer/projects/projects-report), [Microsoft PBIR JSON schemas](https://github.com/microsoft/json-schemas/tree/main/fabric/item/report).
