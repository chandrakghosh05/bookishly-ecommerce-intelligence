# Bookishly — E-Commerce Commercial Intelligence

An independent data analytics case study exploring the public product catalogue, assortment structure, pricing presentation, and product classification of [Bookishly](https://www.bookishly.co.uk/), a UK retailer specialising in literary gifts and book-inspired products.

This project demonstrates a practical analytics workflow involving public-data collection, data validation, exploratory profiling, product taxonomy development, rule-based classification, and evidence-based review.

> **Project disclosure:** This is an independent portfolio case study based on publicly accessible catalogue information. It was not commissioned, sponsored, or endorsed by Bookishly. The analysis does not use private business, customer, or transaction data.

---

## 1. Project Overview

E-commerce product catalogues often contain inconsistent product naming conventions, incomplete classification fields, overlapping product types, and variations in how prices are presented.

This project examines how publicly available catalogue information can be transformed into a structured dataset suitable for assortment and catalogue analysis.

The work focuses on:

- Collecting and validating publicly observable product information.
- Establishing a consistent product-level dataset.
- Profiling catalogue composition and pricing presentation.
- Identifying gaps in the original product classification fields.
- Developing a hierarchical product taxonomy.
- Building a reproducible, rule-based product classification engine.
- Separating automated classification suggestions from manually and product-page-verified classifications.
- Documenting data limitations and classification uncertainty.

The project is designed to demonstrate a reproducible analytics workflow rather than make claims about Bookishly's actual commercial performance.

## 2. Business Objectives

The primary objectives are:

1. **Catalogue intelligence:** Understand the composition of the publicly visible product assortment.
2. **Data quality:** Identify missing information, duplicate records, inconsistent fields, and structural issues.
3. **Taxonomy development:** Create a consistent hierarchical classification framework.
4. **Classification automation:** Develop a Python-based title-rule engine to generate product classification suggestions.
5. **Evidence-based validation:** Compare automated suggestions against manually reviewed products and selected product-page evidence.
6. **Analytical readiness:** Produce structured outputs that can support subsequent catalogue analysis.

## 3. Dataset Overview

The validated catalogue snapshot contains **695 product records**.

| Dataset attribute | Validated result |
|---|---:|
| Total product records | 695 |
| Unique product URLs | 695 |
| Currency observed | GBP |
| Fixed-price listings | 529 |
| Starting-price listings ("From") | 166 |

### Product distribution by top-level category

| Category | Products |
|---|---:|
| Home | 207 |
| Stationery | 189 |
| Art | 156 |
| Books | 105 |
| Clothing | 38 |
| **Total** | **695** |

Each product is represented by a unique product URL, which is used as the primary key for joining classification and verification outputs to the validated source dataset.

### Pricing observations

The catalogue contains two different price presentation formats:

- **Fixed-price listings:** A specific listed price is observable.
- **Starting-price listings:** The listing displays a "From" price, representing the minimum displayed price rather than necessarily the price of every available variant.

Starting prices are therefore not treated as confirmed prices for all product variants. The dataset does not establish historical pricing, actual selling prices, discounts realised, or transaction values.

## 4. Data Sources and Scope

The analysis uses publicly accessible information from the Bookishly online storefront and product catalogue.

The dataset represents an observed catalogue snapshot dated **21 December 2026**.

The analysis is limited to information that could be observed from public catalogue listings and product pages.

### Information included

- Product names
- Top-level product categories
- Product URLs
- Publicly displayed GBP prices
- Available catalogue classification fields
- Product-page evidence used during selected classification reviews

### Information not available

The project does not contain:

- Customer records or personal customer information
- Orders or transaction histories
- Actual sales volumes
- Revenue or realised selling prices
- Product acquisition costs
- Gross profit or net profit
- Inventory levels or stock movement
- Customer behaviour or purchasing patterns

Consequently, the project does not make claims about actual product demand, sales performance, profitability, or customer preferences.

## 5. Data Quality and Preparation

The project uses a structured validation and profiling workflow before classification.

The validated dataset contains 695 records and 695 unique product URLs.

The preparation process includes:

- Required-column validation
- Missing-value assessment
- Duplicate-record and duplicate-URL checks
- Product URL integrity checks
- Category distribution profiling
- Price-field validation
- Review-to-source record matching
- Record-count reconciliation

The original source fields are retained separately from newly proposed classification fields to avoid overwriting the source information.

### Classification-field limitations

The original `subcategory` and `product_type` fields were populated for only a small portion of the catalogue. Their existing values were therefore insufficient to provide a consistent classification across all products.

The `notes` field was also not treated as a reliable product-description field because its contents primarily represented collection or source observations rather than detailed product attributes.

These limitations motivated the development of a separate product taxonomy and classification process.

## 6. Product Taxonomy Development

A hierarchical taxonomy was developed to organise products into:

1. Top-level category
2. Subcategory
3. Product type

The taxonomy was informed by publicly observable product naming and product-page evidence.

Examples of the classification structure include:

| Top-level category | Subcategory | Example product types |
|---|---|---|
| Art | Literary Prints | Framed Book Page Print, Illustrated Art Print, Quote Art Print |
| Books | Classic Literature | Classic Book, Personalised Classic Book |
| Books | Book Bundles | Book Bundle, Book and Print Bundle |
| Clothing | Literary Clothing | T-Shirt, Sweatshirt |
| Clothing | Children's Literary Clothing | Children's Sweatshirt, Baby Grow |
| Home | Bookish Accessories | Tote Bag |
| Home | Bookish Drinkware | Mug |
| Stationery | Literary Stationery | Bookmark, Notebook, Postcard Set |
| Stationery | Desk Accessories | Desk Pad |

The taxonomy is documented separately in:

`documentation/product_taxonomy.md`

The taxonomy is intended to provide consistent catalogue classification. It should not be interpreted as Bookishly's official internal product taxonomy.

Some entries in the taxonomy are draft extensions developed during this case study. They are provisional classification labels and should not be interpreted as fully approved taxonomy categories until supported by further product-level evidence.

## 7. Product Classification Engine

A Python-based rule engine was developed to generate product classification suggestions from product titles.

The engine uses category-specific regular-expression and keyword rules to identify potential product types and assign corresponding subcategories.

### Classification workflow

1. Load and validate the source dataset.
2. Load the manually reviewed classification sample.
3. Evaluate classification rules against the reviewed sample.
4. Apply the rules to products outside the manual review sample.
5. Generate classification suggestions and review priorities.
6. Incorporate selected product-page verification results.
7. Reconcile the final classification output against the validated source dataset.

### Classification evidence levels

The final output distinguishes between three important classification states:

| Status | Meaning |
|---|---|
| `verified` | Classification supported by manual review or product-page evidence |
| `title_rule_pending` | Classification generated by title-based rules but not independently verified |
| `requires_classification` | Available evidence is insufficient for a defensible classification |

This distinction is important: an automated title-based suggestion is not presented as a verified product classification.

### Current classification results

The latest classification output contains 695 records.

| Classification status | Records |
|---|---:|
| Verified | 81 |
| Title-rule pending | 613 |
| Requires classification | 1 |
| **Total** | **695** |

The 81 verified records consist of:

- 75 manually reviewed products.
- 6 additional products verified using product-page evidence.

The 613 title-rule records remain pending further review. Their classification labels are suggestions, not confirmed product attributes.

One additional product remains unresolved because the available evidence does not support assigning it confidently to the current taxonomy.

### Classification output files

The classification workflow generates:

- `reports/classification/classification_suggestions.csv`
- `reports/classification/product_page_verification.csv`
- `reports/classification/final_product_classification.csv`

The manually reviewed sample is maintained separately in:

- `reports/classification/product_classification_review.csv`

## 8. Iterative Rule Engine Improvement

The classification engine was refined through an iterative process of comparing automated predictions against manually reviewed classifications, examining mismatches, and improving category-specific rules.

The reported exact-match performance progressed across three development stages:

| Development stage | Exact-match rate |
|---|---:|
| Initial rule implementation | 75% |
| First refinement | 88% |
| Final refinement | 92% |

The development process involved:

- Reviewing mismatches between predicted and manually reviewed classifications.
- Refining category-specific matching patterns.
- Resolving overlapping product-title keywords and classification conditions.
- Improving the handling of product-title variations.
- Retaining manual-review requirements where title evidence was insufficient.

### Evaluation limitation

The final rule engine correctly matched both proposed classification fields against **69 of the 75 manually reviewed products**, producing an exact-match rate of **92%** on that sample.

The category-level results were:

| Category | Exact matches | Match rate |
|---|---:|---:|
| Art | 10 / 15 | 66.67% |
| Books | 15 / 15 | 100% |
| Clothing | 14 / 15 | 93.33% |
| Home | 15 / 15 | 100% |
| Stationery | 15 / 15 | 100% |
| **Overall** | **69 / 75** | **92.00%** |

**Important:** The same 75-product sample was used to refine and evaluate the rules. The 75% → 88% → 92% progression therefore represents in-sample development performance, not independent validation or a measure of expected accuracy across the entire catalogue.

A separate held-out sample would be required to evaluate generalisation.

## 9. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data preparation, validation, profiling and classification |
| Pandas | Data manipulation and analysis |
| Regular expressions | Product-title classification rules |
| CSV | Structured data storage and reporting |
| Git | Version control |
| GitHub | Project repository and documentation |

## 10. Project Structure

```text
Bookishly_Ecommerce_Intelligence/
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── reference/
│       └── source_register.csv
│
├── documentation/
│   └── product_taxonomy.md
│
├── python/
│   ├── validate_raw_data.py
│   ├── profile_data.py
│   ├── data_quality_audit.py
│   ├── prepare_classification_review.py
│   └── classify_products.py
│
├── reports/
│   ├── classification/
│   │   ├── product_classification_review.csv
│   │   ├── classification_suggestions.csv
│   │   ├── product_page_verification.csv
│   │   └── final_product_classification.csv
│   │
│   └── data_quality/
│
├── README.md
├── requirements.txt
└── .gitignore
```

Raw and processed datasets are excluded from version control where specified in `.gitignore`. The repository contains the project code, documentation, and selected analytical outputs rather than private or unnecessary source files.

## 11. Running the Project

### Requirements

- Python
- pip
- Git (optional, for repository cloning)

### Install dependencies

From the project root:

```powershell
pip install -r requirements.txt
```

### Run the data validation and profiling workflow

```powershell
py .\python\validate_raw_data.py
py .\python\profile_data.py
py .\python\data_quality_audit.py
```

### Prepare the manual classification review

```powershell
py .\python\prepare_classification_review.py
```

### Run the classification engine

```powershell
py .\python\classify_products.py
```

The classification engine validates its inputs, evaluates the rules against the manual review sample, generates suggestions, incorporates product-page verification records, and produces the reconciled final classification output.

Run commands from the project root directory.

## 12. Current Project Status

| Component | Status |
|---|---|
| Public catalogue dataset | Validated — 695 products |
| Product URL integrity | 695 unique URLs |
| Data quality workflow | Implemented |
| Catalogue profiling | Implemented |
| Product taxonomy | Documented |
| Manual classification sample | 75 products reviewed |
| Rule-based classifier | Implemented |
| Rule evaluation | 92% in-sample exact match |
| Product-page verification | 6 verified, 1 unresolved |
| Final classification reconciliation | Completed |
| Independent held-out evaluation | Not yet completed |
| Further classification review | Pending for 613 title-rule records |

## 13. Limitations and Future Development

The project has several important limitations:

1. **Public catalogue scope:** The analysis reflects publicly observable catalogue information, not the retailer's internal commercial records.
2. **Snapshot limitations:** Product information and prices may change after the collection date.
3. **Starting prices:** A displayed starting price does not necessarily represent every product variant.
4. **Taxonomy interpretation:** Some product classifications require judgement and may need additional evidence.
5. **Title-based classification:** Product titles do not always contain enough information to determine a product's exact type.
6. **Evaluation limitations:** The current 92% exact-match result is in-sample and does not establish independent predictive accuracy.

Potential future development includes:

- Reviewing the remaining title-rule suggestions.
- Expanding product-page verification coverage.
- Resolving taxonomy gaps using additional product evidence.
- Creating a separate held-out evaluation sample.
- Measuring category-specific classification performance on unseen records.
- Developing structured catalogue and pricing analysis using the verified fields.

## 14. Repository

GitHub repository:

[Bookishly E-Commerce Intelligence](https://github.com/chandrakghosh05/bookishly-ecommerce-intelligence)

---

**Disclaimer:** This project is an independent educational and portfolio case study based on publicly accessible information. It does not represent Bookishly's internal business performance, official product taxonomy, or actual commercial results.