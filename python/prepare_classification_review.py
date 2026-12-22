
import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    PROJECT_DIR
    / "data"
    / "processed"
    / "bookishly_products_validated.csv"
)

OUTPUT_DIR = (
    PROJECT_DIR
    / "reports"
    / "classification"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(INPUT_FILE)

# Select products that need classification.
unclassified = df[
    df["subcategory"].isna()
    | df["product_type"].isna()
].copy()

# Take up to 15 products from each category.
sample = (
    unclassified
    .groupby("top_level_category", group_keys=False)
    .head(15)
)

review = sample[
    [
        "product_name",
        "top_level_category",
        "subcategory",
        "product_type",
        "product_url"
    ]
].copy()

review["proposed_subcategory"] = ""
review["proposed_product_type"] = ""
review["classification_confidence"] = ""
review["verification_status"] = "pending"

output_file = (
    OUTPUT_DIR / "product_classification_review.csv"
)

review.to_csv(output_file, index=False)

print("=" * 55)
print("BOOKISHLY PRODUCT CLASSIFICATION REVIEW")
print("=" * 55)

print("Unclassified products:", len(unclassified))
print("Review sample:", len(review))

print("\nCategory sample counts:")
print(
    sample["top_level_category"]
    .value_counts()
    .to_string()
)

print("\nReview file:", output_file)
