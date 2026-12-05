
from pathlib import Path
import re

import pandas as pd

# =====================================
# 1. PROJECT PATHS
# =====================================

ROOT = Path(__file__).resolve().parent.parent
PROCESSED = ROOT / "data" / "processed"
DISTRICTS = ROOT / "data" / "districts"

INPUT_FILE = (
    PROCESSED / "district_land_use_review_v0.csv"
)

MASTER_FILE = (
    DISTRICTS / "district_master_v5_soil_provisional.csv"
)

OUTPUT_FILE = (
    PROCESSED / "district_tree_crop_candidates_v0.csv"
)

EVIDENCE_FILE = (
    PROCESSED / "district_tree_crop_evidence_v0.csv"
)

# =====================================
# 2. LOAD DATA
# =====================================

land_use = pd.read_csv(
    INPUT_FILE,
    keep_default_na=False
)

master = pd.read_csv(
    MASTER_FILE,
    keep_default_na=False
)

print("=== CROP IDENTIFICATION ===")

print("Land-use records:", len(land_use))
print("Districts:", len(master))

# =====================================
# 3. VALIDATE COLUMNS
# =====================================

required = [
    "district_name",
    "agro_eco_zone",
    "land_use",
    "overlap_area_km2"
]

missing = [
    col for col in required
    if col not in land_use.columns
]

if missing:
    raise ValueError(f"Missing columns: {missing}")

if "district_name" not in master.columns:
    raise ValueError("Master missing district_name")

# =====================================
# 4. STANDARDIZE DISTRICT NAMES
# =====================================

for df in [master, land_use]:

    df["district_name"] = (
        df["district_name"]
        .astype(str)
        .str.strip()
        .replace({"Moneragala": "Monaragala"})
    )

if len(master) != 25:
    raise ValueError("Expected 25 master districts")

if master["district_name"].duplicated().any():
    raise ValueError("Duplicate master districts")

if set(land_use["district_name"]) != set(
    master["district_name"]
):
    raise ValueError("District lists do not match")

land_use["overlap_area_km2"] = pd.to_numeric(
    land_use["overlap_area_km2"],
    errors="raise"
)

# =====================================
# 5. DEFINE EXPLICIT CROP KEYWORDS
# =====================================

# Only detect crops explicitly named in
# the original GIS descriptions.
#
# Tea and cinnamon are crop categories,
# not evidence of separate shade-tree species.

CROP_PATTERNS = {
    "Coconut": r"\bcoconut\b",
    "Rubber": r"\brubber\b",
    "Tea": r"\btea\b",
    "Cashew": r"\bcashew\b",
    "Cinnamon": r"\bcinnamon\b",
}

# =====================================
# 6. FIND CROP MENTIONS
# =====================================

evidence_rows = []

for _, row in land_use.iterrows():

    description = str(row["land_use"])

    for crop, pattern in CROP_PATTERNS.items():

        if re.search(
            pattern,
            description,
            flags=re.IGNORECASE
        ):

            evidence_rows.append({
                "district_name": row["district_name"],
                "agro_eco_zone": row["agro_eco_zone"],
                "candidate_crop": crop,
                "zone_overlap_area_km2":
                    row["overlap_area_km2"],
                "original_land_use": description,
                "source": "Sri Lanka NSDI agroecological layer",
                "status": "EXPLICIT_LAND_USE_MENTION"
            })

evidence = pd.DataFrame(
    evidence_rows,
    columns=[
        "district_name",
        "agro_eco_zone",
        "candidate_crop",
        "zone_overlap_area_km2",
        "original_land_use",
        "source",
        "status"
    ]
)

# =====================================
# 7. CREATE DISTRICT SUMMARY
# =====================================

summary_rows = []

for district_name in master["district_name"]:

    subset = evidence[
        evidence["district_name"] == district_name
    ]

    candidates = sorted(
        subset["candidate_crop"].unique().tolist()
    )

    summary_rows.append({
        "district_name": district_name,
        "candidate_tree_crops":
            "; ".join(candidates),
        "candidate_crop_count": len(candidates),
        "evidence_records": len(subset),
        "source": "Sri Lanka NSDI land-use attributes",
        "status": (
            "CANDIDATES_NOT_DOMINANCE_VERIFIED"
            if candidates
            else "NO_EXPLICIT_CROP_EVIDENCE"
        )
    })

summary = pd.DataFrame(summary_rows)

# =====================================
# 8. VALIDATE AND SAVE
# =====================================

if len(summary) != 25:
    raise ValueError("District summary incomplete")

if summary["district_name"].duplicated().any():
    raise ValueError("Duplicate district summary")

evidence.to_csv(
    EVIDENCE_FILE,
    index=False
)

summary.to_csv(
    OUTPUT_FILE,
    index=False
)

# =====================================
# 9. DISPLAY RESULTS
# =====================================

print("\n=== CANDIDATE CROP RESULTS ===")

print("Districts processed:", len(summary))
print("Explicit crop evidence records:", len(evidence))

print(
    "Districts without explicit crop evidence:",
    int((summary["candidate_crop_count"] == 0).sum())
)

print("\nDistrict crop candidates:")

print(
    summary[
        [
            "district_name",
            "candidate_tree_crops",
            "candidate_crop_count"
        ]
    ].to_string(index=False)
)

print("\n=== FILES SAVED ===")
print(OUTPUT_FILE)
print(EVIDENCE_FILE)

print("\nThese are candidate crops, not verified")
print("district-dominant crops.")
print("Original district master remains unchanged.")
