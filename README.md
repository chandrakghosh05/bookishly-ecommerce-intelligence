# Bookishly — E-Commerce Commercial Intelligence

## Project Overview

An independent public-data analytics case study examining the publicly observable product catalogue of Bookishly, a UK-based online literary gifts retailer.

The project explores product assortment, catalogue structure, listed pricing, product classification and data quality.

This is an independent portfolio research project. It is not commissioned, sponsored or endorsed by Bookishly.

## Business Objective

Develop a reproducible analytical workflow to:

- Assess public product catalogue quality.
- Examine product assortment across five source collection categories.
- Standardise product classifications.
- Analyse listed price distributions and price observations.
- Identify catalogue information gaps.
- Produce structured analytical outputs for commercial intelligence reporting.

## Data Sources

Data was collected from publicly accessible Bookishly storefront pages, product listings, sitemaps and publicly available agent discovery documentation.

A source register is maintained at:

`data/reference/source_register.csv`

Collection snapshot: 21 December 2026.

## Dataset Overview

The current validated dataset contains:

| Metric | Value |
|---|---:|
| Raw records | 695 |
| Validated records | 695 |
| Unique product URLs | 695 |
| Currency | GBP |
| Fixed-price observations | 529 |
| Starting-price observations | 166 |

### Product Distribution

| Source category | Product records |
|---|---:|
| Home | 207 |
| Stationery | 189 |
| Art | 156 |
| Books | 105 |
| Clothing | 38 |
| **Total** | **695** |

The category distribution reflects the collected product catalogue snapshot and collection methodology. It should not be interpreted as a measure of sales, demand or commercial importance.

## Pricing Methodology

- Prices were captured using the UK storefront market.
- No INR exchange-rate conversion was applied.
- Products displaying a starting price ("From") retain their observed minimum price.
- Maximum prices are left blank where the public listing does not provide sufficient information.
- Product availability is not inferred from collection presence.

## Technology Stack

- Python
- Pandas
- Git
- GitHub
- PowerShell

## Project Structure

```text
Bookishly_Ecommerce_Intelligence/
├── data/
│   └── reference/
├── documentation/
│   └── product_taxonomy.md
├── python/
│   ├── validate_raw_data.py
│   ├── profile_data.py
│   ├── data_quality_audit.py
│   └── prepare_classification_review.py
├── reports/
│   ├── classification/
│   └── data_quality/
├── sql/
├── power_bi/
├── README.md
└── .gitignore
```

## Data Quality and Classification

The project includes:

- Raw-data validation.
- Missing-value profiling.
- Duplicate URL checks.
- Price consistency checks.
- Product classification review.
- Documented classification confidence and verification status.

An initial manual classification sample of 75 products was reviewed across the five source categories.

The taxonomy is documented in `documentation/product_taxonomy.md`.

## Data Limitations

This study uses publicly observable product catalogue information only.

It does not contain verified access to:

- Customer records.
- Orders or transactions.
- Actual sales or revenue.
- Product costs or margins.
- Inventory quantities.
- Customer purchasing behaviour.

Consequently, the project does not claim to measure actual sales performance, demand, profitability or customer intelligence.

## Project Status

**Completed:**
- Project setup.
- Public catalogue data collection.
- Dataset validation.
- Initial data profiling.
- Data quality audit.
- Initial 75-product manual classification review.
- Initial taxonomy documentation.

**In progress:**
- Full-catalogue product classification.
- Classification consistency validation.
- SQL-based analytical modelling.
- Power BI reporting.
- Final commercial intelligence report.

## Disclaimer

Bookishly is referenced solely as the subject of an independent public-data portfolio case study. All observations are based on publicly accessible information collected at the stated snapshot date. The project does not represent internal Bookishly business information or an official business relationship.