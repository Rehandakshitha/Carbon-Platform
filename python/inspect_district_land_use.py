
from pathlib import Path
import pandas as pd

# 1. Project paths
ROOT = Path(__file__).resolve().parent.parent

INPUT = (
    ROOT / "data" / "processed"
    / "district_zone_soil_evidence_v0.csv"
)

OUTPUT = (
    ROOT / "data" / "processed"
    / "district_land_use_review_v0.csv"
)

# 2. Load existing GIS evidence
df = pd.read_csv(INPUT, keep_default_na=False)

required = [
    "district_name",
    "agro_eco_zone",
    "land_use",
    "overlap_area_km2",
    "review_flag"
]

missing = [c for c in required if c not in df.columns]

if missing:
    raise ValueError(f"Missing columns: {missing}")

# 3. Clean names and descriptions
df["district_name"] = (
    df["district_name"]
    .str.strip()
    .replace({"Moneragala": "Monaragala"})
)

df["land_use"] = (
    df["land_use"]
    .astype(str)
    .str.replace(r"\s+", " ", regex=True)
    .str.strip()
)

df["overlap_area_km2"] = pd.to_numeric(
    df["overlap_area_km2"],
    errors="raise"
)

# 4. Exclude unverified tiny overlaps
# Keep only records containing land-use descriptions
valid = df[
    (df["review_flag"] != "REVIEW_SMALL_OVERLAP")
    & (df["overlap_area_km2"] > 0)
    & (df["land_use"] != "")
].copy()

valid = valid.sort_values(
    ["district_name", "overlap_area_km2"],
    ascending=[True, False]
)

# 5. Save full review data
valid[[
    "district_name",
    "agro_eco_zone",
    "land_use",
    "overlap_area_km2"
]].to_csv(OUTPUT, index=False)

# 6. Print unique land-use descriptions
unique_uses = sorted(valid["land_use"].unique())

print("\n=== LAND-USE RESEARCH ===")
print("Districts represented:",
      valid["district_name"].nunique())
print("Usable district-zone records:", len(valid))
print("Unique land-use descriptions:", len(unique_uses))

print("\n=== LAND-USE DESCRIPTIONS ===")

for i, description in enumerate(unique_uses, start=1):
    print(f"{i}. {description}")

# 7. Show examples from selected districts
sample_districts = [
    "Colombo",
    "Kandy",
    "Nuwara Eliya",
    "Badulla",
    "Kurunegala",
    "Monaragala"
]

print("\n=== DISTRICT EXAMPLES ===")

for name in sample_districts:

    subset = valid[
        valid["district_name"] == name
    ].head(3)

    print(f"\n{name}:")

    for _, row in subset.iterrows():
        print(
            f"  Zone: {row['agro_eco_zone']}"
            f" | Land use: {row['land_use']}"
        )

print("\nSaved:", OUTPUT)
print("Original master CSV unchanged.")
print("Dominant tree crops not yet verified.")
