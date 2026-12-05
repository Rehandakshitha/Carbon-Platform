
from pathlib import Path
import re

import geopandas as gpd
import pandas as pd

# ======================================
# 1. PROJECT PATHS
# ======================================

ROOT = Path(__file__).resolve().parent.parent

GIS = ROOT / "data" / "raw" / "gis"
DISTRICTS = ROOT / "data" / "districts"
PROCESSED = ROOT / "data" / "processed"

PROCESSED.mkdir(parents=True, exist_ok=True)

ZONE_FILE = GIS / "agroecological_zones.geojson"

OVERLAP_FILE = (
    DISTRICTS / "district_zone_overlaps_v0.csv"
)

MASTER_FILE = (
    DISTRICTS /
    "district_master_v4_elevation_provisional.csv"
)

EVIDENCE_FILE = (
    PROCESSED / "district_zone_soil_evidence_v0.csv"
)

SOIL_FILE = (
    PROCESSED / "district_soil_summary_v0.csv"
)

MASTER_OUTPUT = (
    DISTRICTS /
    "district_master_v5_soil_provisional.csv"
)

# ======================================
# 2. VALIDATE INPUT FILES
# ======================================

for file in [ZONE_FILE, OVERLAP_FILE, MASTER_FILE]:
    if not file.exists():
        raise FileNotFoundError(f"Missing file: {file}")

# ======================================
# 3. LOAD DATA
# ======================================

zones = gpd.read_file(ZONE_FILE)
overlaps = pd.read_csv(OVERLAP_FILE)
master = pd.read_csv(
    MASTER_FILE,
    keep_default_na=False
)

print("=== INPUT DATA ===")
print("Agroecological features:", len(zones))
print("District-zone overlaps:", len(overlaps))
print("Master districts:", len(master))

# ======================================
# 4. CHECK REQUIRED COLUMNS
# ======================================

zone_columns = [
    "agro_eco_zone",
    "major_soil",
    "land_use"
]

overlap_columns = [
    "district_name",
    "agro_eco_zone",
    "overlap_area_km2",
    "review_flag"
]

for column in zone_columns:
    if column not in zones.columns:
        raise ValueError(
            f"Missing GIS column: {column}"
        )

for column in overlap_columns:
    if column not in overlaps.columns:
        raise ValueError(
            f"Missing overlap column: {column}"
        )

if "agro_zone_coverage_pct" not in master.columns:
    raise ValueError(
        "Master is missing agro_zone_coverage_pct"
    )

# ======================================
# 5. CLEAN AND STANDARDIZE DATA
# ======================================

def clean_text(value):
    if pd.isna(value):
        return ""
    return re.sub(r"\s+", " ", str(value)).strip()


for df in [overlaps, master]:
    df["district_name"] = (
        df["district_name"]
        .astype(str)
        .str.strip()
        .replace({"Moneragala": "Monaragala"})
    )

for df in [zones, overlaps]:
    df["agro_eco_zone"] = (
        df["agro_eco_zone"]
        .astype(str)
        .str.strip()
    )

zones["major_soil"] = zones[
    "major_soil"
].apply(clean_text)

zones["land_use"] = zones[
    "land_use"
].apply(clean_text)

overlaps["overlap_area_km2"] = pd.to_numeric(
    overlaps["overlap_area_km2"],
    errors="raise"
)

# Check for invalid negative overlap areas
if (overlaps["overlap_area_km2"] < 0).any():
    raise ValueError("Negative overlap area detected")

# Check overlaps rounded to zero
zero_overlaps = overlaps[
    overlaps["overlap_area_km2"] == 0
]

if not zero_overlaps.empty:
    print("\n=== VERY SMALL OVERLAPS ===")
    print("Overlaps rounded to zero:", len(zero_overlaps))

    print(
        zero_overlaps[
            [
                "district_name",
                "agro_eco_zone",
                "overlap_area_km2",
                "review_flag"
            ]
        ].to_string(index=False)
    )

    # Only allow rounded-zero overlaps already
    # identified as needing manual review.
    if (
        zero_overlaps["review_flag"]
        != "REVIEW_SMALL_OVERLAP"
    ).any():
        raise ValueError(
            "Unflagged zero-area overlap detected."
        )


if zones["agro_eco_zone"].duplicated().any():
    raise ValueError(
        "Duplicate zone codes. Review GIS attributes."
    )

if len(master) != 25:
    raise ValueError("Expected 25 master districts")

if master["district_name"].duplicated().any():
    raise ValueError("Duplicate master districts")

if set(overlaps["district_name"]) != set(
    master["district_name"]
):
    raise ValueError(
        "Overlap district names do not match master"
    )

# ======================================
# 6. COMBINE OVERLAPS WITH SOIL DATA
# ======================================

zone_attributes = zones[
    ["agro_eco_zone", "major_soil", "land_use"]
].copy()

evidence = overlaps.merge(
    zone_attributes,
    on="agro_eco_zone",
    how="left",
    validate="many_to_one",
    indicator=True
)

if not (evidence["_merge"] == "both").all():
    raise ValueError(
        "Some zone codes could not be matched"
    )

evidence = evidence.drop(columns=["_merge"])

# Preserve all original overlaps for auditing,
# including tiny overlaps needing review.
evidence.to_csv(
    EVIDENCE_FILE,
    index=False
)

# ======================================
# 7. SUMMARIZE SOIL BY DISTRICT
# ======================================

def unique_descriptions(values):
    # Retain distinct descriptions in area order
    return "; ".join(
        dict.fromkeys(
            value for value in values if value
        )
    )


summary_rows = []

for district_name, group in evidence.groupby(
    "district_name"
):

    group = group.sort_values(
        "overlap_area_km2",
        ascending=False
    )

    # Exclude very small, unverified overlaps
    # from the summary, but retain them
    # in the separate evidence file.
    candidates = group[
        group["review_flag"] != "REVIEW_SMALL_OVERLAP"
    ].copy()

    soil_rows = candidates[
        candidates["major_soil"] != ""
    ]

    if not soil_rows.empty:
        main_row = soil_rows.iloc[0]
        largest_zone = main_row["agro_eco_zone"]
        primary_soil = main_row["major_soil"]
    else:
        largest_zone = ""
        primary_soil = ""

    soil_descriptions = unique_descriptions(
        soil_rows["major_soil"]
    )

    land_use_descriptions = unique_descriptions(
        candidates["land_use"]
    )

    summary_rows.append({
        "district_name": district_name,

        "nsdi_largest_soil_zone":
            largest_zone,

        "nsdi_primary_soil_description":
            primary_soil,

        "nsdi_soil_descriptions_provisional":
            soil_descriptions,

        "nsdi_land_use_descriptions_provisional":
            land_use_descriptions,

        "nsdi_soil_contributing_zone_count":
            soil_rows["agro_eco_zone"].nunique(),

        "nsdi_small_overlaps_excluded":
            int(len(group) - len(candidates))
    })

soil_summary = pd.DataFrame(summary_rows)

# ======================================
# 8. ASSIGN QUALITY FLAGS
# ======================================

soil_summary = soil_summary.merge(
    master[
        ["district_name", "agro_zone_coverage_pct"]
    ],
    on="district_name",
    validate="one_to_one"
)

soil_summary["agro_zone_coverage_pct"] = (
    pd.to_numeric(
        soil_summary["agro_zone_coverage_pct"],
        errors="raise"
    )
)


def soil_status(row):

    if not row["nsdi_soil_descriptions_provisional"]:
        return "MISSING_SOIL_DESCRIPTION"

    if row["agro_zone_coverage_pct"] < 95:
        return "PROVISIONAL_LOW_ZONE_COVERAGE"

    return "PROVISIONAL_ZONE_LEVEL_SOIL"


soil_summary["nsdi_soil_status"] = (
    soil_summary.apply(soil_status, axis=1)
)

soil_summary["nsdi_soil_source"] = (
    "Sri Lanka NSDI SLNSDI/Farming/MapServer/4"
)

soil_summary["nsdi_soil_source_version"] = (
    "NOT_PROVIDED"
)

soil_summary.to_csv(
    SOIL_FILE,
    index=False
)

# ======================================
# 9. UPDATE MASTER WITHOUT OVERWRITING
# ======================================

new_columns = [
    c for c in soil_summary.columns
    if c not in [
        "district_name",
        "agro_zone_coverage_pct"
    ]
]

if set(new_columns) & set(master.columns):
    raise ValueError(
        "Soil output columns already exist in master"
    )

updated = master.merge(
    soil_summary[
        ["district_name"] + new_columns
    ],
    on="district_name",
    how="left",
    validate="one_to_one"
)

if len(updated) != 25:
    raise ValueError("District count changed")

# The original soil_classes column stays
# unchanged until soil classifications
# receive further validation.

updated.to_csv(
    MASTER_OUTPUT,
    index=False
)

# ======================================
# 10. DISPLAY RESULTS
# ======================================

print("\n=== SOIL COLLECTION RESULTS ===")

print("Districts processed:", len(soil_summary))

print(
    "Districts missing soil descriptions:",
    int(
        (
            soil_summary["nsdi_soil_status"]
            == "MISSING_SOIL_DESCRIPTION"
        ).sum()
    )
)

print(
    "Districts needing priority coverage review:",
    int(
        (
            soil_summary["nsdi_soil_status"]
            == "PROVISIONAL_LOW_ZONE_COVERAGE"
        ).sum()
    )
)

print("\nSample soil results:")

print(
    soil_summary[
        [
            "district_name",
            "nsdi_largest_soil_zone",
            "nsdi_primary_soil_description",
            "nsdi_soil_status"
        ]
    ].head(10).to_string(index=False)
)

print("\n=== FILES SAVED ===")
print(EVIDENCE_FILE)
print(SOIL_FILE)
print(MASTER_OUTPUT)

print("\nDistrict master columns:", len(updated.columns))
print("Previous master CSV files unchanged.")
print("Soil classifications remain provisional.")
