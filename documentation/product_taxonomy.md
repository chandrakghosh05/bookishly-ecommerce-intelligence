# Bookishly E-Commerce Intelligence — Product Taxonomy

## 1. Purpose

This document defines a consistent classification framework for the Bookishly public product catalogue.

The taxonomy is designed to support:
- Product assortment analysis
- Category and subcategory distribution
- Product-type analysis
- Product catalogue quality assessment
- Pricing analysis by product classification

**Data limitation:** This project uses publicly observable product catalogue information. Product classifications do not establish actual sales, demand, profitability, inventory levels, or customer behaviour.

## 2. Classification Structure

Each product should have three classification levels:

1. `top_level_category` — Original source collection classification.
2. `proposed_subcategory` — More specific product grouping.
3. `proposed_product_type` — Specific type of product.

The original source category must not be overwritten during classification.

## 3. Initial Taxonomy Dictionary

### Art
Approved subcategories:
- Literary Prints

Initial product types:
- Framed Book Page Print
- Illustrated Art Print
- Quote Art Print

### Books
Approved subcategories:
- Classic Literature
- Book Bundles

Initial product types:
- Classic Book
- Personalised Classic Book
- Book and Print Bundle

### Clothing
Approved subcategories:
- Literary Clothing
- Children's Literary Clothing

Initial product types:
- T-Shirt
- Sweatshirt
- Baby Grow
- Children's Sweatshirt

### Home
Approved subcategories:
- Bookish Accessories
- Bookish Drinkware

Initial product types:
- Tote Bag
- Mug

### Stationery
Approved subcategories:
- Literary Stationery
- Desk Accessories

Initial product types:
- Bookmark
- Notebook
- Postcard Set
- Desk Pad

**Important:** This is an initial dictionary based on the manually reviewed sample, not an exhaustive list. New subcategories and product types may be added when supported by product-page evidence.

## 4. Classification Rules

1. Use the product name and publicly visible product-page information.
2. Assign the most specific supported product type.
3. Do not infer materials, dimensions, intended users, or product features without evidence.
4. Keep source collection categories unchanged.
5. Use consistent spelling and capitalization.
6. Do not create unnecessary subcategories for minor naming differences.
7. If a product belongs to multiple collections, preserve the original category-membership information separately.
8. If evidence is insufficient, flag the record rather than guessing.

## 5. Confidence Levels

### High
The product name and available product-page evidence clearly support the classification.

### Medium
The classification is reasonable, but some product details or intended use remain unclear.

### Low
The classification is uncertain or based on incomplete evidence.

Low-confidence products should receive manual review before final classification.

## 6. Verification Status

Allowed values:

- `verified` — Classification checked against available product evidence.
- `needs_revision` — Existing classification requires correction.
- `insufficient_evidence` — Available information does not support a reliable classification.
- `pending` — Not yet reviewed.

## 7. Ambiguous Product Handling

When a product could fit multiple product types:

1. Prefer the product's primary function.
2. Review the product description and visible product information.
3. Avoid assigning multiple product types to a single product unless the product is genuinely a bundle.
4. Record uncertainty in the notes field where available.
5. Escalate unresolved cases for manual review.

## 8. Scope and Limitations

The taxonomy describes the observable product assortment at the time of data collection.

It must not be interpreted as evidence of:
- Actual product sales
- Customer preferences
- Product demand
- Inventory quantities
- Revenue or profitability
- Commercial performance

## 9. Version Control

- Version: 1.0
- Status: Initial taxonomy based on a 75-product manual review sample.
- Next review: After classification of the complete validated dataset.