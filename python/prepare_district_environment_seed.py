
from pathlib import Path
import json
import math
import pandas as pd

# ==========================================
# 1. PROJECT PATHS
# ==========================================

ROOT = Path(__file__).resolve().parent.parent

DISTRICT_DIR = ROOT / "data" / "districts"
PROCESSED = ROOT / "data" / "processed"

INPUT = (
    DISTRICT_DIR /
    "district_master_v7_climatology_provisional.csv"
)

QA_INPUT = (
    DISTRICT_DIR / "day4_quality_review_v0.csv"
)

OUTPUT = (
    PROCESSED / "day6_district_environment_seed_v0.csv"
)

# ==========================================
# 2. LOAD DAY 4 DATA
# ==========================================

master = pd.read_csv(INPUT, keep_default_na=False)
qa = pd.read_csv(QA_INPUT, keep_default_na=False)

print("=== DAY 6: ENVIRONMENT SEED PREPARATION ===")
print("Master records:", len(master))
print("QA review records:", len(qa))

if len(master) != 25 or len(qa) != 25:
    raise ValueError("Expected 25 districts in both files")

for df in [master, qa]:
    df["district_name"] = (
        df["district_name"]
        .astype(str)
        .str.strip()
        .replace({"Moneragala": "Monaragala"})
    )

    if df["district_name"].duplicated().any():
        raise ValueError("Duplicate district names")

# ==========================================
# 3. MAP CSV FIELDS TO DATABASE FIELDS
# ==========================================

field_map = {
    "agro_zone_coverage_pct":
        "agrozone_coverage_pct",

    "rainfall_2024_annual_mm":
        "rainfall_2024_chirps_mm",

    "nasa_1991_2020_point_mean_temperature_c":
        "climate_1991_2020_nasa_point_temp_c",

    "nasa_1991_2020_point_mean_daily_solar_kwh_m2":
        "climate_1991_2020_nasa_point_solar_kwh_m2_day",

    "nasa_1991_2020_point_mean_annual_precipitation_mm":
        "climate_1991_2020_nasa_point_rain_mm",

    "rainfall_2024_monthly_json":
        "monthly_rainfall_2024_json",

    "nasa_1991_2020_monthly_precipitation_json":
        "monthly_nasa_rainfall_1991_2020_json"
}

missing = [
    col for col in field_map
    if col not in master.columns
]

if missing:
    print("\nAvailable CSV columns:")
    print(master.columns.tolist())
    raise ValueError(f"Missing source fields: {missing}")

required_qa = [
    "district_name", "qa_status", "qa_review_flags"
]

if not set(required_qa).issubset(qa.columns):
    raise ValueError("Missing QA review columns")

if set(master["district_name"]) != set(
    qa["district_name"]
):
    raise ValueError("District names differ between files")

# ==========================================
# 4. VALIDATE NUMERIC ENVIRONMENTAL DATA
# ==========================================

numeric_sources = list(field_map.keys())[:5]

for col in numeric_sources:
    master[col] = pd.to_numeric(
        master[col], errors="raise"
    )

    if not master[col].map(math.isfinite).all():
        raise ValueError(f"Invalid numeric data: {col}")

if not master["agro_zone_coverage_pct"].between(
    0, 100
).all():
    raise ValueError("Invalid agrozone coverage")

for col in [
    "rainfall_2024_annual_mm",
    "nasa_1991_2020_point_mean_daily_solar_kwh_m2",
    "nasa_1991_2020_point_mean_annual_precipitation_mm"
]:
    if (master[col] < 0).any():
        raise ValueError(f"Negative environmental value: {col}")

# ==========================================
# 5. VALIDATE MONTHLY JSON
# ==========================================

json_sources = list(field_map.keys())[5:]

for col in json_sources:

    for _, row in master.iterrows():

        try:
            data = json.loads(row[col])
        except (ValueError, TypeError) as error:
            raise ValueError(
                f"Invalid JSON: {row['district_name']} / {col}"
            ) from error

        if not isinstance(data, (dict, list)):
            raise ValueError(
                f"Unexpected monthly JSON format: {col}"
            )

        if len(data) != 12:
            raise ValueError(
                f"Expected 12 months: "
                f"{row['district_name']} / {col}"
            )

# ==========================================
# 6. PREPARE PROFILE ROWS
# ==========================================

qa_lookup = qa.set_index("district_name")
records = []

for _, row in master.iterrows():

    district = row["district_name"]
    qa_row = qa_lookup.loc[district]

    record = {
        "district_name": district,
        "profile_version":
            "day4_v7_1991_2020_provisional"
    }

    for source_col, target_col in field_map.items():
        record[target_col] = row[source_col]

    # Preserve information about how the
    # measurements were collected.
    sources = {
        "rainfall_2024": {
            "source": "CHIRPS v3",
            "period": "2024",
            "method": "district_raster_cell_summary",
            "input_file":
                "rainfall_annual_2024_districts.csv"
        },
        "historical_climate": {
            "source": "NASA POWER",
            "period": "1991-2020",
            "method": "single_representative_point",
            "input_file":
                "nasa_climate_summary_1991_2020_districts.csv"
        },
        "agroecological_zones": {
            "source": "Sri Lanka NSDI",
            "method": "GIS_polygon_overlap",
            "input_file":
                "district_zone_overlaps_v0.csv"
        },
        "master_version": "v7",
        "approval": "pending"
    }

    other = {
        "day4_qa_status": str(
            qa_row["qa_status"]
        ),
        "day4_qa_flags": str(
            qa_row["qa_review_flags"]
        ),
        "climate_spatial_limitation":
            "NASA values represent one point per district",
        "gis_coverage_limitation":
            "Some district polygons have uncovered areas",
        "model_use": "provisional_only"
    }

    record["source_references"] = json.dumps(
        sources, ensure_ascii=False
    )

    record["other_environment_attributes"] = (
        json.dumps(other, ensure_ascii=False)
    )

    # All records remain provisional,
    # including districts without extra QA flags.
    record["review_status"] = "provisional"

    records.append(record)

# ==========================================
# 7. FINAL VALIDATION
# ==========================================

seed = pd.DataFrame(records)

if len(seed) != 25:
    raise ValueError("Incorrect seed record count")

if seed["district_name"].duplicated().any():
    raise ValueError("Duplicate seed districts")

if seed["source_references"].eq("").any():
    raise ValueError("Missing source references")

if OUTPUT.exists():
    raise FileExistsError(
        f"Output already exists: {OUTPUT}"
    )

# ==========================================
# 8. SAVE DATA
# ==========================================

seed.to_csv(OUTPUT, index=False)

print("\n=== ENVIRONMENT SEED RESULTS ===")

print("Records prepared:", len(seed))
print("Columns:", len(seed.columns))
print("Review status: provisional")

print("\nSample values:")
print(
    seed[
        [
            "district_name",
            "rainfall_2024_chirps_mm",
            "climate_1991_2020_nasa_point_temp_c"
        ]
    ].head(5).to_string(index=False)
)

print("\nSaved:", OUTPUT)
print("PostgreSQL database unchanged.")
print("Ready for database import.")
