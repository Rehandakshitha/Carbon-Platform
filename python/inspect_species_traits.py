
import pandas as pd

# Load the Day 5 species trait library
df = pd.read_csv(
    "data/species_traits/species_trait_library_v8_evidence_review.csv",
    dtype=str,
    keep_default_na=False
)

print("=== SCIENTIFIC TRAIT FIELDS ===")
print("Total species/categories:", len(df))

# Find columns related to scientific traits
keywords = (
    "density",
    "carbon_fraction",
    "root_shoot",
    "growth_model",
    "scientific_name"
)

columns = [
    col for col in df.columns
    if any(word in col.lower() for word in keywords)
]

for col in columns:
    values = df[col].astype(str).str.strip()

    # Count actual non-empty values
    non_empty = values[values != ""]

    example = (
        non_empty.iloc[0][:100]
        if len(non_empty) > 0
        else "No value"
    )

    print(f"\nColumn: {col}")
    print(f"Non-empty records: {len(non_empty)}/10")
    print(f"Example: {example}")
