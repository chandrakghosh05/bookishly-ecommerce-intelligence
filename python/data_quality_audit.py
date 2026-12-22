
import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    PROJECT_DIR
    / "data"
    / "processed"
    / "bookishly_products_validated.csv"
)

OUTPUT_DIR = PROJECT_DIR / "reports" / "data_quality"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(INPUT_FILE)

# Convert numeric fields safely.
price_columns = [
    "price_min_gbp",
    "price_max_gbp",
    "compare_at_price_gbp"
]

for column in price_columns:
    df[column] = pd.to_numeric(df[column], errors="coerce")

# Parse observation dates.
parsed_dates = pd.to_datetime(
    df["observed_at"],
    errors="coerce"
)

# Build record-level exception flags.
checks = {
    "missing_product_name": df["product_name"].isna()
        | df["product_name"].astype(str).str.strip().eq(""),

    "missing_product_url": df["product_url"].isna()
        | df["product_url"].astype(str).str.strip().eq(""),

    "missing_source_collection_url": (
        df["source_collection_url"].isna()
    ),

    "missing_minimum_price": df["price_min_gbp"].isna(),

    "non_positive_minimum_price": (
        df["price_min_gbp"].notna()
        & (df["price_min_gbp"] <= 0)
    ),

    "maximum_below_minimum": (
        df["price_max_gbp"].notna()
        & df["price_min_gbp"].notna()
        & (
            df["price_max_gbp"]
            < df["price_min_gbp"]
        )
    ),

    "starting_price_with_maximum": (
        df["price_observation_type"].eq("starting_price")
        & df["price_max_gbp"].notna()
    ),

    "missing_subcategory": (
        df["subcategory"].isna()
    ),

    "missing_product_type": (
        df["product_type"].isna()
    ),

    "missing_category_memberships": (
        df["category_memberships"].isna()
    ),

    "unknown_availability": (
        df["availability_status"].eq("unknown")
    ),

    "missing_comparison_price": (
        df["compare_at_price_gbp"].isna()
    ),

    "invalid_observation_date": parsed_dates.isna(),

    "duplicate_product_url": (
        df["product_url"].duplicated(keep=False)
    )
}

# Create a record-level exception file.
exceptions = df[
    [
        "product_name",
        "top_level_category",
        "product_url"
    ]
].copy()

for check_name, condition in checks.items():
    exceptions[check_name] = condition

# Count actual data-quality violations separately
# from informational observations.

warning_checks = [
    "missing_product_name",
    "missing_product_url",
    "missing_source_collection_url",
    "missing_minimum_price",
    "non_positive_minimum_price",
    "maximum_below_minimum",
    "starting_price_with_maximum",
    "invalid_observation_date",
    "duplicate_product_url"
]

info_checks = [
    "missing_subcategory",
    "missing_product_type",
    "missing_category_memberships",
    "unknown_availability",
    "missing_comparison_price"
]

exceptions["warning_count"] = (
    exceptions[warning_checks].sum(axis=1)
)

exceptions["information_count"] = (
    exceptions[info_checks].sum(axis=1)
)

# Only records with actual warnings belong
# in the actionable exception report.
exceptions = exceptions[
    exceptions["warning_count"] > 0
]

exceptions.to_csv(
    OUTPUT_DIR / "record_level_exceptions.csv",
    index=False
)

# Export informational records using the original audit flags.
information_mask = pd.DataFrame(
    checks,
    index=df.index
)[info_checks].any(axis=1)

information_records = df.loc[
    information_mask
].copy()

information_records.to_csv(
    OUTPUT_DIR / "informational_data_gaps.csv",
    index=False
)

# Create a rule-level audit summary.
rules = []

for check_name, condition in checks.items():

    count = int(condition.sum())

    # Classify missing optional/incomplete fields as informational.
    if check_name in [
        "missing_subcategory",
        "missing_product_type",
        "missing_category_memberships",
        "unknown_availability",
        "missing_comparison_price"
    ]:
        severity = "INFO"

    elif count > 0:
        severity = "WARNING"

    else:
        severity = "PASS"

    rules.append({
        "check_name": check_name,
        "severity": severity,
        "affected_records": count,
        "percentage": round(
            count / len(df) * 100, 2
        )
    })

audit = pd.DataFrame(rules)

audit.to_csv(
    OUTPUT_DIR / "data_quality_audit_summary.csv",
    index=False
)

# Print results.
print("=" * 55)
print("BOOKISHLY DATA QUALITY AUDIT")
print("=" * 55)

print("\nTotal records:", len(df))
print("Total audit rules:", len(audit))
print(
    "Records with one or more flagged conditions:",
    len(exceptions)
)

print("\nAUDIT SUMMARY")
print("-" * 55)
print(audit.to_string(index=False))

print("\nFILES GENERATED")
print("-" * 55)
print(
    OUTPUT_DIR / "data_quality_audit_summary.csv"
)
print(
    OUTPUT_DIR / "record_level_exceptions.csv"
)

print("\nAUDIT COMPLETED")
