
from pathlib import Path
import pandas as pd
import numpy as np

# ==========================================
# 1. PROJECT PATHS
# ==========================================

ROOT = Path(__file__).resolve().parent.parent
DISTRICTS = ROOT / "data" / "districts"
PROCESSED = ROOT / "data" / "processed"

MASTER_FILE = (
    DISTRICTS /
    "district_master_v7_climatology_provisional.csv"
)

PREVIOUS_FILE = (
    DISTRICTS /
    "district_master_v6_crop_evidence_provisional.csv"
)

MONTHLY_FILE = (
    PROCESSED /
    "nasa_climate_monthly_1991_2020_districts.csv"
)

YEARLY_FILE = (
    PROCESSED /
    "nasa_climate_yearly_1991_2020_districts.csv"
)

REPORT_FILE = (
    DISTRICTS / "day4_quality_review_v0.csv"
)

SUMMARY_FILE = (
    DISTRICTS / "day4_quality_summary_v0.txt"
)

# ==========================================
# 2. LOAD DATASETS
# ==========================================

for path in [
    MASTER_FILE, PREVIOUS_FILE,
    MONTHLY_FILE, YEARLY_FILE
]:
    if not path.is_file():
        raise FileNotFoundError(path)

master = pd.read_csv(
    MASTER_FILE, keep_default_na=False
)
previous = pd.read_csv(
    PREVIOUS_FILE, keep_default_na=False
)
monthly = pd.read_csv(MONTHLY_FILE)
yearly = pd.read_csv(YEARLY_FILE)

print("=== DAY 4 FINAL QUALITY CHECK ===")

print("Master rows:", len(master))
print("Master columns:", len(master.columns))
print("Historical monthly records:", len(monthly))
print("Historical yearly records:", len(yearly))

# ==========================================
# 3. VERIFY DISTRICT INTEGRITY
# ==========================================

for df in [master, previous, monthly, yearly]:
    df["district_name"] = (
        df["district_name"]
        .astype(str)
        .str.strip()
        .replace({"Moneragala": "Monaragala"})
    )

if len(master) != 25 or len(previous) != 25:
    raise ValueError("Expected 25 districts")

if master["district_name"].duplicated().any():
    raise ValueError("Duplicate master districts")

if set(master["district_name"]) != set(
    previous["district_name"]
):
    raise ValueError("District names changed from v6")

if len(monthly) != 300 or len(yearly) != 750:
    raise ValueError("Historical record count mismatch")

if set(monthly["district_name"]) != set(
    master["district_name"]
):
    raise ValueError("Monthly district mismatch")

if set(yearly["district_name"]) != set(
    master["district_name"]
):
    raise ValueError("Yearly district mismatch")

# Ensure v6 columns were not lost
missing_old_columns = (
    set(previous.columns) - set(master.columns)
)

if missing_old_columns:
    raise ValueError(
        f"Previous columns missing: {missing_old_columns}"
    )

# ==========================================
# 4. CHECK REQUIRED ENVIRONMENTAL VALUES
# ==========================================

numeric_columns = [
    "agro_zone_coverage_pct",
    "rainfall_2024_annual_mm",
    "temperature_2024_samplepoint_mean_c",
    "solar_2024_samplepoint_mean_daily_kwh_m2",
    "sampled_mean_elevation_m",
    "nasa_1991_2020_point_mean_temperature_c",
    "nasa_1991_2020_point_mean_daily_solar_kwh_m2",
    "nasa_1991_2020_point_mean_annual_precipitation_mm"
]

for col in numeric_columns:

    if col not in master.columns:
        raise ValueError(f"Missing column: {col}")

    master[col] = pd.to_numeric(
        master[col], errors="raise"
    )

if not np.isfinite(
    master[numeric_columns].to_numpy()
).all():
    raise ValueError(
        "Missing or non-finite environmental values"
    )

if not master["agro_zone_coverage_pct"].between(
    0, 100
).all():
    raise ValueError("Invalid GIS coverage")

for col in [
    "rainfall_2024_annual_mm",
    "solar_2024_samplepoint_mean_daily_kwh_m2",
    "nasa_1991_2020_point_mean_daily_solar_kwh_m2",
    "nasa_1991_2020_point_mean_annual_precipitation_mm"
]:
    if (master[col] < 0).any():
        raise ValueError(f"Negative value in {col}")

# ==========================================
# 5. VERIFY HISTORICAL DATA COMPLETENESS
# ==========================================

monthly["month"] = pd.to_numeric(
    monthly["month"], errors="raise"
)

yearly["year"] = pd.to_numeric(
    yearly["year"], errors="raise"
)

if monthly.duplicated(
    ["district_name", "month"]
).any():
    raise ValueError("Duplicate monthly records")

if yearly.duplicated(
    ["district_name", "year"]
).any():
    raise ValueError("Duplicate yearly records")

if not (
    monthly.groupby("district_name")["month"].nunique()
    == 12
).all():
    raise ValueError("Missing climatology months")

if not (
    yearly.groupby("district_name")["year"].nunique()
    == 30
).all():
    raise ValueError("Missing historical years")

if not yearly["year"].between(1991, 2020).all():
    raise ValueError("Unexpected historical year")

# ==========================================
# 6. VERIFY CLIMATE SUMMARY CALCULATIONS
# ==========================================

yearly_numeric = [
    "days",
    "mean_temperature_c",
    "mean_daily_solar_kwh_m2",
    "annual_rainfall_mm"
]

for col in yearly_numeric:
    yearly[col] = pd.to_numeric(
        yearly[col], errors="raise"
    )

if not np.isfinite(
    yearly[yearly_numeric].to_numpy()
).all():
    raise ValueError("Invalid yearly climate records")

master_lookup = master.set_index("district_name")

for name, group in yearly.groupby("district_name"):

    days = group["days"].to_numpy()

    mean_temp = np.average(
        group["mean_temperature_c"],
        weights=days
    )

    mean_solar = np.average(
        group["mean_daily_solar_kwh_m2"],
        weights=days
    )

    mean_rain = group["annual_rainfall_mm"].mean()

    expected = [
        mean_temp,
        mean_solar,
        mean_rain
    ]

    actual = [
        master_lookup.loc[
            name,
            "nasa_1991_2020_point_mean_temperature_c"
        ],
        master_lookup.loc[
            name,
            "nasa_1991_2020_point_mean_daily_solar_kwh_m2"
        ],
        master_lookup.loc[
            name,
            "nasa_1991_2020_point_mean_annual_precipitation_mm"
        ]
    ]

    if not np.allclose(
        expected, actual, atol=0.05, rtol=0
    ):
        raise ValueError(
            f"Historical climate calculation mismatch: {name}"
        )

# ==========================================
# 7. CREATE DISTRICT REVIEW FLAGS
# ==========================================

required_flags = [
    "agro_zone_mapping_status",
    "nsdi_soil_status",
    "crop_evidence_review_status"
]

for col in required_flags:
    if col not in master.columns:
        raise ValueError(f"Missing review field: {col}")

review_rows = []

for _, row in master.iterrows():

    flags = []

    if row["agro_zone_coverage_pct"] < 95:
        flags.append("PRIORITY_GIS_COVERAGE")

    elif row["agro_zone_coverage_pct"] < 99:
        flags.append("GIS_COVERAGE_REVIEW")

    if row["agro_zone_mapping_status"] == (
        "SMALL_OVERLAP_REVIEW"
    ):
        flags.append("SMALL_ZONE_OVERLAP")

    if row["crop_evidence_review_status"] == (
        "REVIEW_GIS_CENSUS_DIFFERENCE"
    ):
        flags.append("CROP_SOURCE_DIFFERENCE")

    if row["crop_evidence_review_status"] == (
        "PARTIAL_2014_CENSUS_REPORTING"
    ):
        flags.append("PARTIAL_HISTORICAL_CROP_DATA")

    if row["nsdi_soil_status"] == (
        "MISSING_SOIL_DESCRIPTION"
    ):
        flags.append("MISSING_SOIL_DESCRIPTION")

    review_rows.append({
        "district_name": row["district_name"],
        "gis_coverage_pct":
            row["agro_zone_coverage_pct"],
        "gis_status":
            row["agro_zone_mapping_status"],
        "soil_status":
            row["nsdi_soil_status"],
        "crop_status":
            row["crop_evidence_review_status"],
        "qa_review_flags": "; ".join(flags),
        "qa_status": (
            "REVIEW_REQUIRED"
            if flags
            else "PROVISIONAL_PENDING_SIGNOFF"
        )
    })

review = pd.DataFrame(review_rows)

# ==========================================
# 8. SAVE QUALITY REVIEW
# ==========================================

review.to_csv(REPORT_FILE, index=False)

priority_count = int(
    (master["agro_zone_coverage_pct"] < 95).sum()
)

low_coverage_count = int(
    (master["agro_zone_coverage_pct"] < 99).sum()
)

review_count = int(
    (review["qa_status"] == "REVIEW_REQUIRED").sum()
)

# Core fields intentionally not populated yet
generic_fields = [
    "annual_rainfall_mm",
    "monthly_rainfall",
    "mean_temperature_c",
    "elevation_m",
    "solar_radiation",
    "soil_classes",
    "dominant_tree_crops"
]

pending_fields = []

for col in generic_fields:

    if col in master.columns:

        blanks = (
            master[col]
            .astype(str)
            .str.strip()
            .eq("")
            .sum()
        )

        if blanks > 0:
            pending_fields.append(
                f"{col}: {blanks} blank records"
            )

# ==========================================
# 9. CREATE TEXT SUMMARY
# ==========================================

summary_lines = [
    "CARBON PLATFORM - DAY 4 DATA QUALITY REVIEW",
    "===========================================",
    "",
    f"District records: {len(master)}",
    f"Dataset columns: {len(master.columns)}",
    f"Historical monthly summaries: {len(monthly)}",
    f"Historical yearly records: {len(yearly)}",
    "",
    f"Districts below 95% GIS coverage: {priority_count}",
    f"Districts below 99% GIS coverage: {low_coverage_count}",
    f"Districts with QA review flags: {review_count}",
    "",
    "GENERIC MASTER FIELDS STILL NEEDING REVIEW:",
    *pending_fields,
    "",
    "IMPORTANT LIMITATIONS:",
    "- GIS zone coverage is not complete everywhere.",
    "- NASA climate values are single-point estimates.",
    "- 2024 rainfall is a single-year CHIRPS estimate.",
    "- 1991-2020 NASA precipitation is a different",
    "  source and spatial method from 2024 CHIRPS.",
    "- Elevation is based on nine samples per district.",
    "- Soil descriptions come from agroecological zones.",
    "- Crop areas are historical 2014 census figures.",
    "- Current dominant tree crops are not verified.",
    "- Missing values must not be guessed.",
    "",
    "STATUS: PROVISIONAL DATASET FOR MENTOR REVIEW"
]

SUMMARY_FILE.write_text(
    "\n".join(summary_lines),
    encoding="utf-8"
)

# ==========================================
# 10. DISPLAY RESULTS
# ==========================================

print("\n=== FINAL QUALITY RESULTS ===")

print("Districts checked:", len(master))
print("Columns preserved:", len(master.columns))
print("Historical climate calculations: PASSED")

print("Priority GIS reviews:", priority_count)
print("Below 99% GIS coverage:", low_coverage_count)
print("Districts with QA review flags:", review_count)

print("\nDistrict quality status:")

print(
    review[
        ["district_name", "qa_status", "qa_review_flags"]
    ].to_string(index=False)
)

print("\n=== FILES SAVED ===")
print(REPORT_FILE)
print(SUMMARY_FILE)

print("\nOriginal district master unchanged.")
print("Day 4 dataset remains provisional.")
