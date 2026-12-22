
import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    PROJECT_DIR
    / "data"
    / "processed"
    / "bookishly_products_validated.csv"
)

REPORT_DIR = PROJECT_DIR / "reports" / "data_quality"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(INPUT_FILE)

print("=" * 55)
print("BOOKISHLY - DATA PROFILING REPORT")
print("=" * 55)

# 1. Dataset overview
print("\n1. DATASET OVERVIEW")
print("-" * 40)
print("Rows:", df.shape[0])
print("Columns:", df.shape[1])

print("\nColumn names and data types:")
print(df.dtypes)

# 2. Missing-value assessment
print("\n2. MISSING VALUE ANALYSIS")
print("-" * 40)

missing = pd.DataFrame({
    "missing_count": df.isna().sum(),
    "missing_percentage": (
        df.isna().mean() * 100
    ).round(2)
})

print(missing.to_string())

missing.to_csv(
    REPORT_DIR / "missing_value_profile.csv"
)

# 3. Duplicate assessment
print("\n3. DUPLICATE ANALYSIS")
print("-" * 40)

print(
    "Duplicate complete rows:",
    df.duplicated().sum()
)

print(
    "Duplicate product URLs:",
    df["product_url"].duplicated().sum()
)

print(
    "Duplicate product names:",
    df["product_name"].duplicated().sum()
)

# 4. Category distribution
print("\n4. CATEGORY DISTRIBUTION")
print("-" * 40)

category_profile = (
    df["top_level_category"]
    .value_counts()
    .rename_axis("category")
    .reset_index(name="product_count")
)

category_profile["percentage"] = (
    category_profile["product_count"]
    / len(df) * 100
).round(2)

print(category_profile.to_string(index=False))

category_profile.to_csv(
    REPORT_DIR / "category_distribution.csv",
    index=False
)

# 5. Currency validation
print("\n5. CURRENCY VALIDATION")
print("-" * 40)

print(df["currency"].value_counts(dropna=False))

# 6. Price analysis
print("\n6. PRICE QUALITY")
print("-" * 40)

for column in ["price_min_gbp", "price_max_gbp"]:
    df[column] = pd.to_numeric(
        df[column], errors="coerce"
    )

print(
    "Missing minimum prices:",
    df["price_min_gbp"].isna().sum()
)

print(
    "Missing maximum prices:",
    df["price_max_gbp"].isna().sum()
)

print(
    "Zero or negative minimum prices:",
    (df["price_min_gbp"] <= 0).sum()
)

print(
    "Maximum below minimum:",
    (
        df["price_max_gbp"].notna()
        & df["price_min_gbp"].notna()
        & (
            df["price_max_gbp"]
            < df["price_min_gbp"]
        )
    ).sum()
)

print("\nMinimum price statistics:")
print(df["price_min_gbp"].describe())

# 7. Price observation types
print("\n7. PRICE OBSERVATION TYPES")
print("-" * 40)

print(
    df["price_observation_type"]
    .value_counts(dropna=False)
)

# 8. Availability
print("\n8. AVAILABILITY DISTRIBUTION")
print("-" * 40)

print(
    df["availability_status"]
    .value_counts(dropna=False)
)

# 9. Starting price validation
print("\n9. STARTING PRICE VALIDATION")
print("-" * 40)

starting_price_rows = df[
    df["price_observation_type"]
    == "starting_price"
]

print(
    "Starting-price records:",
    len(starting_price_rows)
)

print(
    "Starting-price records with maximum populated:",
    starting_price_rows["price_max_gbp"]
    .notna().sum()
)

# 10. Save complete profiling report
profile = pd.DataFrame({
    "metric": [
        "total_records",
        "total_columns",
        "duplicate_rows",
        "duplicate_product_urls",
        "duplicate_product_names",
        "starting_price_products",
        "sold_out_products",
        "unique_categories",
        "unique_currencies"
    ],
    "value": [
        len(df),
        df.shape[1],
        df.duplicated().sum(),
        df["product_url"].duplicated().sum(),
        df["product_name"].duplicated().sum(),
        len(starting_price_rows),
        (df["availability_status"] == "sold_out").sum(),
        df["top_level_category"].nunique(),
        df["currency"].nunique()
    ]
})

profile.to_csv(
    REPORT_DIR / "dataset_profile_summary.csv",
    index=False
)

print("\n" + "=" * 55)
print("PROFILING COMPLETED")
print("Reports saved to:", REPORT_DIR)
print("=" * 55)
