
from pathlib import Path
import pandas as pd

# =====================================
# 1. PROJECT PATHS
# =====================================

ROOT = Path(__file__).resolve().parent.parent

DISTRICTS = ROOT / "data" / "districts"
PROCESSED = ROOT / "data" / "processed"

MASTER_FILE = (
    DISTRICTS /
    "district_master_v5_soil_provisional.csv"
)

CROP_FILE = (
    PROCESSED /
    "district_crop_comparison_review_v0.csv"
)

OUTPUT_FILE = (
    DISTRICTS /
    "district_master_v6_crop_evidence_provisional.csv"
)

# =====================================
# 2. LOAD DATASETS
# =====================================

for file in [MASTER_FILE, CROP_FILE]:
    if not file.exists():
        raise FileNotFoundError(f"Missing file: {file}")

master = pd.read_csv(
    MASTER_FILE, keep_default_na=False
)

crops = pd.read_csv(
    CROP_FILE, keep_default_na=False
)

print("=== INPUT DATA ===")
print("Master districts:", len(master))
print("Crop comparison districts:", len(crops))

# =====================================
# 3. STANDARDIZE DISTRICT NAMES
# =====================================

for df in [master, crops]:

    df["district_name"] = (
        df["district_name"]
        .astype(str)
        .str.strip()
        .replace({"Moneragala": "Monaragala"})
    )

    if len(df) != 25:
        raise ValueError("Expected 25 districts")

    if df["district_name"].duplicated().any():
        raise ValueError("Duplicate district detected")

if set(master["district_name"]) != set(
    crops["district_name"]
):
    raise ValueError("District names do not match")

# =====================================
# 4. VALIDATE CROP DATA
# =====================================

required = [
    "district_name",
    "tea_2014_ha",
    "rubber_2014_ha",
    "coconut_2014_ha",
    "largest_reported_crop_of_three_2014",
    "reported_crop_count",
    "comparison_status",
    "candidate_tree_crops",
    "candidate_crop_count",
    "largest_crop_mentioned_in_gis",
    "source_year",
    "source",
    "source_url",
    "dominance_verified"
]

missing = [
    col for col in required
    if col not in crops.columns
]

if missing:
    raise ValueError(f"Missing columns: {missing}")

area_columns = [
    "tea_2014_ha",
    "rubber_2014_ha",
    "coconut_2014_ha"
]

for col in area_columns:
    crops[col] = pd.to_numeric(
        crops[col], errors="raise"
    )

# Missing crop figures must remain missing,
# rather than being converted to zero.
if (crops[area_columns] < 0).any().any():
    raise ValueError("Negative crop extent")

crops["source_year"] = pd.to_numeric(
    crops["source_year"], errors="raise"
)

if not (crops["source_year"] == 2014).all():
    raise ValueError("Unexpected census year")

crops["reported_crop_count"] = pd.to_numeric(
    crops["reported_crop_count"], errors="raise"
)

actual_counts = crops[area_columns].notna().sum(axis=1)

if not (
    actual_counts == crops["reported_crop_count"]
).all():
    raise ValueError("Incorrect reported crop counts")

# Check historical comparison values
crop_names = {
    "tea_2014_ha": "Tea",
    "rubber_2014_ha": "Rubber",
    "coconut_2014_ha": "Coconut"
}

calculated_largest = (
    crops[area_columns]
    .idxmax(axis=1)
    .map(crop_names)
)

if not (
    calculated_largest
    == crops["largest_reported_crop_of_three_2014"]
).all():
    raise ValueError("Largest crop comparison mismatch")

# Convert GIS comparison results to booleans
gis_match = (
    crops["largest_crop_mentioned_in_gis"]
    .astype(str)
    .str.strip()
    .str.lower()
    .map({"true": True, "false": False})
)

if gis_match.isna().any():
    raise ValueError("Invalid GIS comparison flags")

crops["largest_crop_mentioned_in_gis"] = gis_match

# Confirm source does not claim crop dominance
if not (
    crops["dominance_verified"]
    .astype(str)
    .str.lower()
    .eq("false")
).all():
    raise ValueError(
        "Historical comparison incorrectly "
        "marked as verified dominance"
    )

# =====================================
# 5. RENAME CROP COLUMNS
# =====================================

crop_data = crops[
    [
        "district_name",
        "tea_2014_ha",
        "rubber_2014_ha",
        "coconut_2014_ha",
        "largest_reported_crop_of_three_2014",
        "reported_crop_count",
        "comparison_status",
        "candidate_tree_crops",
        "candidate_crop_count",
        "largest_crop_mentioned_in_gis",
        "source_year",
        "source",
        "source_url"
    ]
].rename(columns={
    "tea_2014_ha": "census_2014_tea_ha",
    "rubber_2014_ha": "census_2014_rubber_ha",
    "coconut_2014_ha": "census_2014_coconut_ha",

    "largest_reported_crop_of_three_2014":
        "census_2014_largest_of_three",

    "reported_crop_count":
        "census_2014_reported_crop_count",

    "comparison_status":
        "census_2014_comparison_status",

    "candidate_tree_crops":
        "gis_candidate_tree_crops",

    "candidate_crop_count":
        "gis_candidate_crop_count",

    "largest_crop_mentioned_in_gis":
        "gis_census_leader_match",

    "source_year": "census_crop_reference_year",
    "source": "census_crop_source",
    "source_url": "census_crop_source_url"
})

# =====================================
# 6. MERGE INTO DISTRICT MASTER
# =====================================

updated = master.merge(
    crop_data,
    on="district_name",
    how="left",
    validate="one_to_one",
    indicator=True
)

if not (updated["_merge"] == "both").all():
    raise ValueError("Some districts have no crop data")

updated.drop(columns=["_merge"], inplace=True)

# =====================================
# 7. ASSIGN REVIEW STATUS
# =====================================

def review_status(row):

    if not row["gis_census_leader_match"]:
        return "REVIEW_GIS_CENSUS_DIFFERENCE"

    if row["census_2014_reported_crop_count"] < 3:
        return "PARTIAL_2014_CENSUS_REPORTING"

    return "HISTORICAL_COMPARISON_ONLY"


updated["crop_evidence_review_status"] = (
    updated.apply(review_status, axis=1)
)

# Do not overwrite dominant_tree_crops.
# That field requires broader and more
# recent district crop evidence.

# =====================================
# 8. SAVE NEW MASTER
# =====================================

if len(updated) != 25:
    raise ValueError("Updated district count incorrect")

updated.to_csv(
    OUTPUT_FILE,
    index=False
)

# =====================================
# 9. PRINT RESULTS
# =====================================

print("\n=== UPDATED CROP EVIDENCE MASTER ===")

print("Districts:", len(updated))
print("Total columns:", len(updated.columns))

print(
    "GIS/census differences:",
    int((~updated["gis_census_leader_match"]).sum())
)

print(
    "Partial census reporting:",
    int(
        (
            updated["census_2014_reported_crop_count"] < 3
        ).sum()
    )
)

print("\nDistrict crop comparison:")

print(
    updated[
        [
            "district_name",
            "census_2014_largest_of_three",
            "crop_evidence_review_status"
        ]
    ].to_string(index=False)
)

print("\nSaved:", OUTPUT_FILE)
print("Previous master files unchanged.")
print("Dominant tree crops not yet verified.")
