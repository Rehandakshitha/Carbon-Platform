
from pathlib import Path
import pandas as pd

# 1. Project paths
ROOT = Path(__file__).resolve().parent.parent
DISTRICT_DIR = ROOT / "data" / "districts"

MASTER_FILE = DISTRICT_DIR / "district_master_v0.csv"
ZONE_FILE = DISTRICT_DIR / "district_agrozone_summary_v0.csv"
COVERAGE_FILE = DISTRICT_DIR / "district_coverage_review_v0.csv"

OUTPUT_FILE = (
    DISTRICT_DIR / "district_master_v1_provisional.csv"
)

# 2. Check input files
for file in [MASTER_FILE, ZONE_FILE, COVERAGE_FILE]:
    if not file.exists():
        raise FileNotFoundError(f"Missing file: {file}")

# 3. Load datasets
master = pd.read_csv(MASTER_FILE, keep_default_na=False)
zones = pd.read_csv(ZONE_FILE, keep_default_na=False)
coverage = pd.read_csv(COVERAGE_FILE, keep_default_na=False)

print("=== INPUT DATA ===")
print("Master districts:", len(master))
print("Zone summary districts:", len(zones))
print("Coverage review districts:", len(coverage))

# 4. Check the required columns
required = [
    (
        master,
        ["district_name", "agroecological_zones"],
        "Master"
    ),
    (
        zones,
        [
            "district_name",
            "agroecological_zones",
            "zone_count",
            "small_overlaps_to_review"
        ],
        "Zone summary"
    ),
    (
        coverage,
        [
            "district_name",
            "coverage_union_pct",
            "uncovered_area_km2"
        ],
        "Coverage review"
    ),
]

for df, columns, label in required:
    missing = [c for c in columns if c not in df.columns]
    if missing:
        raise ValueError(f"{label} missing columns: {missing}")


# 5. Clean district names and check uniqueness
for df, label in [
    (master, "Master"),
    (zones, "Zone summary"),
    (coverage, "Coverage review")
]:
    # Clean district names and standardize spelling
    df["district_name"] = (
        df["district_name"]
        .astype(str)
        .str.strip()
        .replace({"Moneragala": "Monaragala"})
    )

    # Check for duplicate district names
    if df["district_name"].duplicated().any():
        raise ValueError(
            f"Duplicate districts found in {label}"
        )

    # Confirm that each dataset contains 25 districts
    if len(df) != 25:
        raise ValueError(
            f"{label}: expected 25 districts, found {len(df)}"
        )

# 6. Ensure district names match across all files
master_names = set(master["district_name"])

for df, label in [
    (zones, "Zone summary"),
    (coverage, "Coverage review")
]:
    names = set(df["district_name"])

    if names != master_names:
        raise ValueError(
            f"District names do not match in {label}.\n"
            f"Missing: {sorted(master_names - names)}\n"
            f"Extra: {sorted(names - master_names)}"
        )

# Do not replace already-populated master values
if master["agroecological_zones"].astype(str).str.strip().ne("").any():
    raise ValueError(
        "The master already contains agroecological values. "
        "Review them before replacing anything."
    )

# 7. Select and rename mapping fields
zone_fields = zones[
    [
        "district_name",
        "agroecological_zones",
        "zone_count",
        "small_overlaps_to_review"
    ]
].rename(columns={
    "agroecological_zones": "mapped_zones",
    "zone_count": "agro_zone_count",
    "small_overlaps_to_review": "small_overlap_count"
})

coverage_fields = coverage[
    [
        "district_name",
        "coverage_union_pct",
        "uncovered_area_km2"
    ]
].rename(columns={
    "coverage_union_pct": "agro_zone_coverage_pct",
    "uncovered_area_km2": "agro_zone_uncovered_km2"
})

# 8. Merge data with the original master
updated = master.merge(
    zone_fields,
    on="district_name",
    how="left",
    validate="one_to_one"
)

updated = updated.merge(
    coverage_fields,
    on="district_name",
    how="left",
    validate="one_to_one"
)

# 9. Validate numeric data
numeric_columns = [
    "agro_zone_count",
    "small_overlap_count",
    "agro_zone_coverage_pct",
    "agro_zone_uncovered_km2"
]

for col in numeric_columns:
    updated[col] = pd.to_numeric(
        updated[col], errors="raise"
    )

if updated[numeric_columns].isna().any().any():
    raise ValueError("Missing numeric mapping values.")

if not updated["agro_zone_coverage_pct"].between(0, 100).all():
    raise ValueError("Invalid coverage percentage.")

if (updated["agro_zone_uncovered_km2"] < 0).any():
    raise ValueError("Negative uncovered area detected.")

if (updated["agro_zone_count"] < 1).any():
    raise ValueError("Some districts have no mapped zones.")

if updated["mapped_zones"].astype(str).str.strip().eq("").any():
    raise ValueError("Some districts have blank zone codes.")

# 10. Populate the existing agroecological column
updated["agroecological_zones"] = updated.pop("mapped_zones")

# 11. Add a provisional review status
def get_mapping_status(row):
    pct = row["agro_zone_coverage_pct"]
    small = row["small_overlap_count"]

    if pct < 95:
        return "PRIORITY_COVERAGE_REVIEW"

    if pct < 99:
        return "COVERAGE_REVIEW"

    if small > 0:
        return "SMALL_OVERLAP_REVIEW"

    return "PROVISIONAL_AWAITING_SIGNOFF"


updated["agro_zone_mapping_status"] = updated.apply(
    get_mapping_status, axis=1
)

# 12. Record GIS source provenance
updated["agro_zone_source"] = (
    "Sri Lanka NSDI - SLNSDI/Farming/MapServer/4"
)

updated["district_boundary_source"] = (
    "Sri Lanka NSDI - Srilanka/Boundaries/MapServer/3"
)

updated["agro_zone_source_version"] = "NOT_PROVIDED"

# 13. Save the updated provisional dataset
updated.to_csv(OUTPUT_FILE, index=False)

# 14. Display verification results
print("\n=== UPDATED DISTRICT MASTER ===")

print("Districts:", len(updated))
print("Total columns:", len(updated.columns))

print(
    "Districts below 95% coverage:",
    int((updated["agro_zone_coverage_pct"] < 95).sum())
)

print(
    "Districts below 99% coverage:",
    int((updated["agro_zone_coverage_pct"] < 99).sum())
)

print(
    "Districts with small overlaps:",
    int((updated["small_overlap_count"] > 0).sum())
)

print("\nDistrict mapping review:")

print(
    updated[
        [
            "district_name",
            "agro_zone_count",
            "agro_zone_coverage_pct",
            "agro_zone_mapping_status"
        ]
    ].sort_values(
        "agro_zone_coverage_pct"
    ).head(12).to_string(index=False)
)

print("\nSaved:", OUTPUT_FILE)
print("Original district_master_v0.csv unchanged.")
print("All zone assignments remain provisional.")
