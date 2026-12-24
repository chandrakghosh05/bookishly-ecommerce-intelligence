
from pathlib import Path

import pandas as pd


# ============================================================
# BOOKISHLY E-COMMERCE CLASSIFICATION ENGINE
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "bookishly_products_validated.csv"
)

REVIEW_FILE = (
    PROJECT_ROOT
    / "reports"
    / "classification"
    / "product_classification_review.csv"
)

OUTPUT_DIR = PROJECT_ROOT / "reports" / "classification"
SUGGESTION_FILE = (
    OUTPUT_DIR / "classification_suggestions.csv"
)

VERIFICATION_FILE = (
    OUTPUT_DIR / "product_page_verification.csv"
)

FINAL_CLASSIFICATION_FILE = (
    OUTPUT_DIR / "final_product_classification.csv"
)


REQUIRED_SOURCE_COLUMNS = [
    "product_name",
    "top_level_category",
    "product_url",
]

REQUIRED_REVIEW_COLUMNS = [
    "product_url",
    "proposed_subcategory",
    "proposed_product_type",
    "classification_confidence",
    "verification_status",
]


def load_and_validate_inputs():

    print("=" * 65)
    print("BOOKISHLY PRODUCT CLASSIFICATION ENGINE")
    print("=" * 65)

    # Check input files
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Validated dataset not found: {INPUT_FILE}"
        )

    if not REVIEW_FILE.exists():
        raise FileNotFoundError(
            f"Manual review file not found: {REVIEW_FILE}"
        )

    # Load datasets
    products = pd.read_csv(INPUT_FILE)
    reviewed = pd.read_csv(REVIEW_FILE)

    print(f"\nValidated products loaded: {len(products)}")
    print(f"Manually reviewed products loaded: {len(reviewed)}")

    # Validate required columns
    missing_source = [
        col for col in REQUIRED_SOURCE_COLUMNS
        if col not in products.columns
    ]

    missing_review = [
        col for col in REQUIRED_REVIEW_COLUMNS
        if col not in reviewed.columns
    ]

    if missing_source:
        raise ValueError(
            f"Missing source columns: {missing_source}"
        )

    if missing_review:
        raise ValueError(
            f"Missing review columns: {missing_review}"
        )

    # Validate records
    if products["product_url"].isna().any():
        raise ValueError("Missing product URLs in source dataset.")

    if products["product_url"].duplicated().any():
        raise ValueError("Duplicate product URLs in source dataset.")

    if reviewed["product_url"].isna().any():
        raise ValueError("Missing product URLs in review dataset.")

    if reviewed["product_url"].duplicated().any():
        raise ValueError("Duplicate product URLs in review dataset.")

    # Check reviewed URLs against source dataset
    unmatched_urls = set(reviewed["product_url"]) - set(
        products["product_url"]
    )

    if unmatched_urls:
        raise ValueError(
            f"{len(unmatched_urls)} reviewed URLs do not match "
            "the validated dataset."
        )

    if len(products) != 695:
        raise ValueError(
            f"Expected 695 validated products, found {len(products)}."
        )

    if len(reviewed) != 75:
        raise ValueError(
            f"Expected 75 reviewed products, found {len(reviewed)}."
        )

    print("\nINPUT VALIDATION")
    print("-" * 65)
    print("Source columns: PASS")
    print("Review columns: PASS")
    print("Product URL integrity: PASS")
    print("Review-to-source matching: PASS")
    print("Expected record counts: PASS")

    # Identify unreviewed products
    reviewed_urls = set(reviewed["product_url"])

    unreviewed = products[
        ~products["product_url"].isin(reviewed_urls)
    ].copy()

    print("\nCLASSIFICATION SCOPE")
    print("-" * 65)
    print(f"Existing reviewed products: {len(reviewed)}")
    print(f"Remaining unreviewed products: {len(unreviewed)}")
    print(f"Total catalogue products: {len(products)}")

    return products, reviewed, unreviewed


def load_and_validate_verification(products, reviewed):

    if not VERIFICATION_FILE.exists():
        raise FileNotFoundError(
            f"Product-page verification file not found: "
            f"{VERIFICATION_FILE}"
        )

    verification = pd.read_csv(VERIFICATION_FILE)

    required_columns = [
        "product_name",
        "top_level_category",
        "product_url",
        "verified_subcategory",
        "verified_product_type",
        "verification_confidence",
        "verification_status",
        "evidence_basis",
    ]

    missing_columns = [
        col for col in required_columns
        if col not in verification.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing verification columns: {missing_columns}"
        )

    if verification["product_url"].isna().any():
        raise ValueError("Missing URLs in verification file.")

    if verification["product_url"].duplicated().any():
        raise ValueError("Duplicate URLs in verification file.")

    source_urls = set(products["product_url"])
    review_urls = set(reviewed["product_url"])
    verification_urls = set(verification["product_url"])

    if not verification_urls.issubset(source_urls):
        raise ValueError(
            "Verification file contains URLs absent from source."
        )

    if verification_urls & review_urls:
        raise ValueError(
            "Verification records overlap with manual review."
        )

    allowed_statuses = {
        "verified",
        "requires_classification",
    }

    invalid_statuses = (
        set(verification["verification_status"].dropna())
        - allowed_statuses
    )

    if invalid_statuses:
        raise ValueError(
            f"Invalid verification statuses: {invalid_statuses}"
        )

    verified = verification[
        verification["verification_status"] == "verified"
    ]

    unresolved = verification[
        verification["verification_status"]
        == "requires_classification"
    ]

    if verified[
        [
            "verified_subcategory",
            "verified_product_type",
            "verification_confidence",
            "evidence_basis",
        ]
    ].isna().any().any():
        raise ValueError(
            "Verified records must have complete classification "
            "and evidence fields."
        )

    if unresolved[
        [
            "verified_subcategory",
            "verified_product_type",
        ]
    ].notna().any().any():
        raise ValueError(
            "Unresolved records must not contain verified labels."
        )

    print("\nPRODUCT-PAGE VERIFICATION VALIDATION")
    print("-" * 65)
    print(f"Verification records: {len(verification)}")
    print(f"Page-verified products: {len(verified)}")
    print(f"Unresolved products: {len(unresolved)}")
    print("URL integrity: PASS")
    print("Manual-review separation: PASS")
    print("Classification completeness: PASS")

    return verification


import re


# ============================================================
# CATEGORY-SPECIFIC CLASSIFICATION RULES
# ============================================================

CLASSIFICATION_RULES = {

    "Art": [
        {
            "pattern": r"\bframed\b.*\b(book page|print|art)\b|\b(book page|print|art)\b.*\bframed\b",
            "subcategory": "Literary Prints",
            "product_type": "Framed Book Page Print",
            "confidence": "High",
        },
        {
            "pattern": r"\btarot\b",
            "subcategory": "Literary Prints",
            "product_type": "Tarot Art Print",
            "confidence": "High",
        },
        {
            "pattern": r"\bposter\b",
            "subcategory": "Literary Prints",
            "product_type": "Poster Print",
            "confidence": "High",
        },
        {
            "pattern": r"\bwall art\b",
            "subcategory": "Literary Prints",
            "product_type": "Wall Art Print",
            "confidence": "Medium",
        },
        {
            "pattern": r"\billustrat(?:ed|ion)\b",
            "subcategory": "Literary Prints",
            "product_type": "Illustrated Art Print",
            "confidence": "High",
        },
        {
            "pattern": r"\bbook page\b",
            "subcategory": "Literary Prints",
            "product_type": "Book Page Print",
            "confidence": "High",
        },
        {
            "pattern": r"\bquote\b.*\bprint\b|\bprint\b.*\bquote\b",
            "subcategory": "Literary Prints",
            "product_type": "Quote Art Print",
            "confidence": "High",
        },
        {
            "pattern": r"\bquote\b.*\bart\b|\bart\b.*\bquote\b",
            "subcategory": "Literary Prints",
            "product_type": "Quote Art Print",
            "confidence": "High",
        },
        {
            "pattern": r"\bart print\b|\bliterary print\b",
            "subcategory": "Literary Prints",
            "product_type": "Illustrated Art Print",
            "confidence": "Medium",
        },
        {
            "pattern": r"\bprint\b",
            "subcategory": "Literary Prints",
            "product_type": "Illustrated Art Print",
            "confidence": "Low",
        },
    ],

    "Books": [
        {
            "pattern": r"\bsubscription\b",
            "subcategory": "Book Subscriptions",
            "product_type": "Book Subscription",
            "confidence": "High",
        },
        {
            "pattern": r"\bclub\b.*\bpast boxes\b",
            "subcategory": "Book Subscriptions",
            "product_type": "Book Subscription",
            "confidence": "Medium",
        },
        {
            "pattern": r"\bblind date\b.*\bbook\b|\bbook\b.*\bblind date\b",
            "subcategory": "Book Bundles",
            "product_type": "Blind Date with a Book",
            "confidence": "High",
        },
        {
            "pattern": r"\bbook\b.*\bprint\b.*\bbundle\b|\bbundle\b.*\bbook\b.*\bprint\b",
            "subcategory": "Book Bundles",
            "product_type": "Book and Print Bundle",
            "confidence": "High",
        },
        {
            "pattern": r"\bbook bundle\b|\bbook set\b|\bbook collection\b|\bcollection\b",
            "subcategory": "Book Bundles",
            "product_type": "Book Bundle",
            "confidence": "High",
        },
        {
            "pattern": r"\bpack of \w+.*\bbooks?\b",
            "subcategory": "Book Bundles",
            "product_type": "Book Bundle",
            "confidence": "High",
        },
        {
            "pattern": r"\bmini library\b",
            "subcategory": "Classic Literature",
            "product_type": "Mini Library",
            "confidence": "High",
        },
        {
            "pattern": r"\breader'?s journal\b|\breading journal\b",
            "subcategory": "Reading Journals",
            "product_type": "Reader's Journal",
            "confidence": "High",
        },
        {
            "pattern": r"\bpoetry\b|\bpoems\b|\bpoem\b",
            "subcategory": "Classic Literature",
            "product_type": "Poetry Book",
            "confidence": "Medium",
        },
        {
            "pattern": r"\bpersonalised\b|\bpersonalized\b",
            "subcategory": "Classic Literature",
            "product_type": "Personalised Classic Book",
            "confidence": "Medium",
        },
        {
            "pattern": (
                r"\bclassic\b.*\bbooks?\b|\bbookishly edition\b|"
                r"\bcover edition\b|"
                r"\bbeautiful editions?\b|"
                r"\bexclusive (?:watercolour )?bookishly (?:cover|edition)\b"
            ),
            "subcategory": "Classic Literature",
            "product_type": "Classic Book",
            "confidence": "High",
        },
    ],

    "Clothing": [
        {
            "pattern": r"\bbaby grow\b|\bbabygrow\b|\bbaby-gro\b",
            "subcategory": "Children's Literary Clothing",
            "product_type": "Baby Grow",
            "confidence": "High",
        },
        {
            "pattern": r"\bchildren'?s\b.*\bsweatshirt\b|\bkids\b.*\bsweatshirt\b",
            "subcategory": "Children's Literary Clothing",
            "product_type": "Children's Sweatshirt",
            "confidence": "High",
        },
        {
            "pattern": r"\bchristmas jumper\b.*\bsweatshirt\b|\bsweatshirt\b.*\bchristmas jumper\b",
            "subcategory": "Literary Clothing",
            "product_type": "Sweatshirt",
            "confidence": "High",
        },
        {
            "pattern": r"\bchristmas jumper\b|\bchristmas sweater\b",
            "subcategory": "Literary Clothing",
            "product_type": "Christmas Jumper",
            "confidence": "High",
        },
        {
            "pattern": r"\bsweatshirt\b",
            "subcategory": "Literary Clothing",
            "product_type": "Sweatshirt",
            "confidence": "High",
        },
        {
            "pattern": r"\bt[\s-]?shirt\b|\btee\b",
            "subcategory": "Literary Clothing",
            "product_type": "T-Shirt",
            "confidence": "High",
        },
    ],

    "Home": [
        {
            "pattern": r"\bmug\b|\bcoffee cup\b",
            "subcategory": "Bookish Drinkware",
            "product_type": "Mug",
            "confidence": "High",
        },
        {
            "pattern": r"\bpersonalised\b.*\bbook bag\b|\bpersonalized\b.*\bbook bag\b",
            "subcategory": "Bookish Accessories",
            "product_type": "Personalised Book Bag",
            "confidence": "High",
        },
        {
            "pattern": r"\btote bag\b|\btote\b",
            "subcategory": "Bookish Accessories",
            "product_type": "Tote Bag",
            "confidence": "High",
        },
        {
            "pattern": r"\bcandle\b",
            "subcategory": "Home Fragrance and Decor",
            "product_type": "Candle",
            "confidence": "High",
        },
        {
            "pattern": r"\bcushion cover\b|\bcushion\b",
            "subcategory": "Home Fragrance and Decor",
            "product_type": "Cushion Cover",
            "confidence": "Medium",
        },
        {
            "pattern": r"\bpatch\b",
            "subcategory": "Bookish Accessories",
            "product_type": "Patch",
            "confidence": "High",
        },
        {
            "pattern": r"\btea towel\b",
            "subcategory": "Home Fragrance and Decor",
            "product_type": "Tea Towel",
            "confidence": "High",
        },
    ],

    "Stationery": [
        {
            "pattern": r"\bmagnetic bookmark\b",
            "subcategory": "Literary Stationery",
            "product_type": "Magnetic Bookmark",
            "confidence": "High",
        },
        {
            "pattern": (
                r"\bbookmark\b.*\bbundle\b|\bbookmark bundle\b|"
                r"\b(?:pack|set) of \w+.*\bbookmarks?\b"
            ),
            "subcategory": "Literary Stationery",
            "product_type": "Bookmark Bundle",
            "confidence": "High",
        },
        {
            "pattern": r"\bbookmarks?\b",
            "subcategory": "Literary Stationery",
            "product_type": "Bookmark",
            "confidence": "High",
        },
        {
            "pattern": (
                r"\bstickers?\b.*\bbundle\b|\bsticker bundle\b|"
                r"\bset of \w+.*\bstickers?\b"
            ),
            "subcategory": "Literary Stationery",
            "product_type": "Sticker Bundle",
            "confidence": "High",
        },
        {
            "pattern": r"\bstickers?\b",
            "subcategory": "Literary Stationery",
            "product_type": "Sticker",
            "confidence": "High",
        },
        {
            "pattern": (
                r"\bpostcards?\b.*\bset\b|\bpostcard set\b|"
                r"\bset\b.*\bpostcards?\b|"
                r"\b(?:pack|set) of \w+.*\bpostcards?\b"
            ),
            "subcategory": "Literary Stationery",
            "product_type": "Postcard Set",
            "confidence": "High",
        },
        {
            "pattern": r"\bpostcard holder\b",
            "subcategory": "Desk Accessories",
            "product_type": "Postcard Holder",
            "confidence": "High",
        },
        {
            "pattern": r"\bpostcards?\b",
            "subcategory": "Literary Stationery",
            "product_type": "Postcard",
            "confidence": "Medium",
        },
        {
            "pattern": r"\bgreeting cards?\b|\bcards?\b",
            "subcategory": "Greeting Cards and Postcards",
            "product_type": "Greeting Card",
            "confidence": "Medium",
        },
        {
            "pattern": r"\bnotebook\b",
            "subcategory": "Literary Stationery",
            "product_type": "Notebook",
            "confidence": "High",
        },
        {
            "pattern": r"\bpen pot\b|\bpen holder\b",
            "subcategory": "Desk Accessories",
            "product_type": "Pen Pot",
            "confidence": "High",
        },
        {
            "pattern": r"\bdesk pad\b",
            "subcategory": "Desk Accessories",
            "product_type": "Desk Pad",
            "confidence": "High",
        },
        {
            "pattern": r"\blist pad\b|\bnotepad\b",
            "subcategory": "Desk Accessories",
            "product_type": "List Pad",
            "confidence": "High",
        },
        {
            "pattern": r"\bcalendar\b",
            "subcategory": "Desk Accessories",
            "product_type": "Calendar",
            "confidence": "High",
        },
        {
            "pattern": r"\btemporary tattoos?\b",
            "subcategory": "Literary Stationery",
            "product_type": "Temporary Tattoos",
            "confidence": "High",
        },
        {
            "pattern": r"\bpad\b",
            "subcategory": "Desk Accessories",
            "product_type": "Pad",
            "confidence": "Low",
        },
    ],
}


def classify_product_title(product_name, category):

    if pd.isna(product_name) or pd.isna(category):
        return None

    title = str(product_name).lower()

    category_rules = CLASSIFICATION_RULES.get(category, [])

    for rule in category_rules:

        if re.search(rule["pattern"], title, flags=re.IGNORECASE):

            return {
                "proposed_subcategory": rule["subcategory"],
                "proposed_product_type": rule["product_type"],
                "classification_confidence": rule["confidence"],
                "classification_method": "rule_based_title",
            }

    return {
        "proposed_subcategory": None,
        "proposed_product_type": None,
        "classification_confidence": "Low",
        "classification_method": "manual_review_required",
    }


# ============================================================
# TEST RULES AGAINST THE 75 MANUALLY REVIEWED PRODUCTS
# ============================================================

def evaluate_rules_against_manual_review(reviewed):

    results = []

    for _, row in reviewed.iterrows():

        prediction = classify_product_title(
            row["product_name"],
            row["top_level_category"],
        )

        if prediction is None:
            continue

        actual_subcategory = row["proposed_subcategory"]
        actual_product_type = row["proposed_product_type"]

        predicted_subcategory = prediction["proposed_subcategory"]
        predicted_product_type = prediction["proposed_product_type"]

        exact_match = (
            predicted_subcategory == actual_subcategory
            and predicted_product_type == actual_product_type
        )

        results.append({
            "product_name": row["product_name"],
            "top_level_category": row["top_level_category"],
            "actual_subcategory": actual_subcategory,
            "actual_product_type": actual_product_type,
            "predicted_subcategory": predicted_subcategory,
            "predicted_product_type": predicted_product_type,
            "predicted_confidence": prediction["classification_confidence"],
            "exact_match": exact_match,
        })

    evaluation = pd.DataFrame(results)

    total = len(evaluation)
    matched = int(evaluation["exact_match"].sum())
    unmatched = total - matched

    print("\nRULE ENGINE EVALUATION")
    print("-" * 65)
    print(f"Reviewed products tested: {total}")
    print(f"Exact classification matches: {matched}")
    print(f"Classification mismatches: {unmatched}")

    if total:
        print(
            f"Exact-match rate: {matched / total * 100:.2f}%"
        )

    print("\nMATCHES BY CATEGORY")
    print("-" * 65)

    print(
        evaluation.groupby("top_level_category")["exact_match"]
        .agg(["count", "sum", "mean"])
        .to_string()
    )

    print("\nUNMATCHED PRODUCTS")
    print("-" * 65)

    mismatches = evaluation[~evaluation["exact_match"]]

    if mismatches.empty:
        print("No mismatches.")
    else:
        print(
            mismatches[
                [
                    "product_name",
                    "actual_product_type",
                    "predicted_product_type",
                ]
            ].to_string(index=False)
        )

    return evaluation



def build_suggestion_report(products, reviewed):

    reviewed_urls = set(reviewed["product_url"])
    unreviewed = products[
        ~products["product_url"].isin(reviewed_urls)
    ].copy()

    suggestions = []

    for _, row in unreviewed.iterrows():
        prediction = classify_product_title(
            row["product_name"],
            row["top_level_category"],
        )

        if prediction is None:
            prediction = {
                "proposed_subcategory": None,
                "proposed_product_type": None,
                "classification_confidence": "Low",
                "classification_method": "manual_review_required",
            }

        product_type = prediction["proposed_product_type"]
        confidence = prediction["classification_confidence"]

        if product_type is None:
            verification_status = "insufficient_evidence"
            review_priority = "Manual investigation"
            evidence_basis = "No matching title rule"
        else:
            verification_status = "pending"
            evidence_basis = "Product title only; product-page verification pending"

            if confidence == "Low":
                review_priority = "High"
            elif confidence == "Medium":
                review_priority = "Medium"
            else:
                review_priority = "Normal"

        suggestions.append({
            "product_name": row["product_name"],
            "top_level_category": row["top_level_category"],
            "existing_subcategory": row.get("subcategory"),
            "existing_product_type": row.get("product_type"),
            "product_url": row["product_url"],
            "proposed_subcategory": prediction["proposed_subcategory"],
            "proposed_product_type": product_type,
            "classification_confidence": confidence,
            "verification_status": verification_status,
            "review_priority": review_priority,
            "evidence_basis": evidence_basis,
            "classification_method": prediction["classification_method"],
        })

    report = pd.DataFrame(suggestions)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    report.to_csv(SUGGESTION_FILE, index=False)

    print("\nSUGGESTION REPORT")
    print("-" * 65)
    print(f"Unreviewed products: {len(report)}")
    print(
        "Products with title-based suggestions: "
        f"{report['proposed_product_type'].notna().sum()}"
    )
    print(
        "Products requiring manual classification: "
        f"{report['proposed_product_type'].isna().sum()}"
    )

    print("\nReview priority distribution:")
    print(report["review_priority"].value_counts().to_string())

    print(f"\nSaved suggestions: {SUGGESTION_FILE}")

    return report


def build_final_classification(products, reviewed, suggestions, verification):

    # --------------------------------------------------------
    # Prepare manual-review records
    # --------------------------------------------------------

    manual = reviewed[
        [
            "product_url",
            "proposed_subcategory",
            "proposed_product_type",
            "classification_confidence",
            "verification_status",
        ]
    ].copy()

    manual = manual.rename(columns={
        "proposed_subcategory": "final_subcategory",
        "proposed_product_type": "final_product_type",
        "classification_confidence": "final_confidence",
    })

    manual["final_status"] = "verified"
    manual["evidence_source"] = "manual_review"
    manual["final_evidence_basis"] = "Original manual product review"

    # --------------------------------------------------------
    # Prepare title-based suggestions
    # --------------------------------------------------------

    title = suggestions[
        [
            "product_url",
            "proposed_subcategory",
            "proposed_product_type",
            "classification_confidence",
            "verification_status",
            "evidence_basis",
        ]
    ].copy()

    title = title.rename(columns={
        "proposed_subcategory": "final_subcategory",
        "proposed_product_type": "final_product_type",
        "classification_confidence": "final_confidence",
        "verification_status": "final_status",
        "evidence_basis": "final_evidence_basis",
    })

    title["evidence_source"] = "title_rule"

    title.loc[
        title["final_status"] == "pending",
        "final_status"
    ] = "title_rule_pending"

    title.loc[
        title["final_status"] == "insufficient_evidence",
        "final_status"
    ] = "requires_classification"

    # --------------------------------------------------------
    # Apply product-page verification overrides
    # --------------------------------------------------------

    page_verified = verification[
        [
            "product_url",
            "verified_subcategory",
            "verified_product_type",
            "verification_confidence",
            "verification_status",
            "evidence_basis",
        ]
    ].copy()

    page_verified = page_verified.rename(columns={
        "verified_subcategory": "final_subcategory",
        "verified_product_type": "final_product_type",
        "verification_confidence": "final_confidence",
        "verification_status": "final_status",
        "evidence_basis": "final_evidence_basis",
    })

    page_verified["evidence_source"] = "product_page"

    # --------------------------------------------------------
    # Consolidate all classification sources
    # --------------------------------------------------------

    final = pd.concat(
        [manual, title],
        ignore_index=True,
    )

    # Remove title-only entries for URLs with page verification.
    page_urls = set(page_verified["product_url"])

    final = final[
        ~final["product_url"].isin(page_urls)
    ].copy()

    final = pd.concat(
        [final, page_verified],
        ignore_index=True,
    )

    # --------------------------------------------------------
    # Attach original catalogue information
    # --------------------------------------------------------

    final = products.merge(
        final,
        on="product_url",
        how="left",
        validate="one_to_one",
    )

    if len(final) != len(products):
        raise ValueError(
            "Final classification row count does not match source."
        )

    if final["product_url"].duplicated().any():
        raise ValueError(
            "Duplicate URLs found in final classification."
        )

    if final["final_status"].isna().any():
        raise ValueError(
            "Some source products have no final classification status."
        )

    # --------------------------------------------------------
    # Validate classification coverage
    # --------------------------------------------------------

    expected_statuses = {
        "verified",
        "title_rule_pending",
        "requires_classification",
    }

    actual_statuses = set(final["final_status"].unique())

    if not actual_statuses.issubset(expected_statuses):
        raise ValueError(
            f"Unexpected final statuses: {actual_statuses}"
        )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    final.to_csv(
        FINAL_CLASSIFICATION_FILE,
        index=False,
    )

    print("\nFINAL CLASSIFICATION OUTPUT")
    print("=" * 65)
    print(f"Total products: {len(final)}")

    print("\nFinal status distribution:")
    print(final["final_status"].value_counts().to_string())

    print("\nEvidence source distribution:")
    print(final["evidence_source"].value_counts().to_string())

    print(f"\nSaved final classification: {FINAL_CLASSIFICATION_FILE}")

    return final


if __name__ == "__main__":

    products, reviewed, unreviewed = load_and_validate_inputs()

    # Evaluate title rules against the original manual sample.
    evaluation = evaluate_rules_against_manual_review(reviewed)

    # Generate the original title-based suggestions.
    suggestions = build_suggestion_report(products, reviewed)

    # Load and validate independent product-page verification.
    verification = load_and_validate_verification(
        products,
        reviewed,
    )

    # Build the consolidated 695-product classification file.
    final_classification = build_final_classification(
        products,
        reviewed,
        suggestions,
        verification,
    )