
import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    PROJECT_DIR / "data" / "raw" / "bookishly_products.csv"
)

OUTPUT_FILE = (
    PROJECT_DIR / "data" / "processed" / "bookishly_products_validated.csv"
)

df = pd.read_csv(INPUT_FILE)

# Preserve the original category.
df["source_category"] = df["top_level_category"]

# Standardize the category for analysis.
df["top_level_category"] = (
    df["top_level_category"]
    .replace({"Books & Reading": "Books"})
)

# Identify starting-price products.
is_starting_price = (
    df["listed_price_text"]
    .str.contains(r"\bFrom\b", case=False, na=False)
)

# A starting price is not a confirmed maximum price.
df.loc[is_starting_price, "price_max_gbp"] = pd.NA

df["price_observation_type"] = "fixed"
df.loc[is_starting_price, "price_observation_type"] = (
    "starting_price"
)

# Preserve unknown availability.
df["availability_status"] = "unknown"

# Mark only records explicitly showing Sold out.
is_sold_out = (
    df["listed_price_text"]
    .str.contains("Sold out", case=False, na=False)
)

df.loc[is_sold_out, "availability_status"] = "sold_out"

# Save the validated working dataset.
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUTPUT_FILE, index=False)

print("BOOKISHLY DATA VALIDATION")
print("=" * 40)
print("Total records:", len(df))
print("Categories:")
print(df["top_level_category"].value_counts())
print("Starting-price products:", is_starting_price.sum())
print("Sold-out records:", is_sold_out.sum())
print("Duplicate URLs:", df["product_url"].duplicated().sum())
print("Output:", OUTPUT_FILE)
