
from pathlib import Path
import json

import numpy as np
import pandas as pd

# ==========================================
# 1. PROJECT PATHS
# ==========================================

ROOT = Path(__file__).resolve().parent.parent

DISTRICTS = ROOT / "data" / "districts"
PROCESSED = ROOT / "data" / "processed"

MASTER_FILE = (
    DISTRICTS /
    "district_master_v6_crop_evidence_provisional.csv"
)

CLIMATE_FILE = (
    PROCESSED /
    "nasa_climate_summary_1991_2020_districts.csv"
)

MONTHLY_FILE = (
    PROCESSED /
    "nasa_climate_monthly_1991_2020_districts.csv"
)

YEARLY_FILE = (
    PROCESSED /
    "nasa_climate_yearly_1991_2020_districts.csv"
)

OUTPUT_FILE = (
    DISTRICTS /
    "district_master_v7_climatology_provisional.csv"
)

# ==========================================
# 2. CHECK AND LOAD FILES
# ==========================================

for file in [
    MASTER_FILE,
    CLIMATE_FILE,
    MONTHLY_FILE,
    YEARLY_FILE
]:
    if not file.exists():
        raise FileNotFoundError(f"Missing file: {file}")

master = pd.read_csv(
    MASTER_FILE, keep_default_na=False
)

climate = pd.read_csv(CLIMATE_FILE)
monthly = pd.read_csv(MONTHLY_FILE)
yearly = pd.read_csv(YEARLY_FILE)

print("=== INPUT DATA ===")
print("Master districts:", len(master))
print("Climate summary districts:", len(climate))
print("Monthly climate records:", len(monthly))
print("Yearly climate records:", len(yearly))

# ==========================================
# 3. STANDARDIZE DISTRICT NAMES
# ==========================================

for df in [master, climate, monthly, yearly]:
    df["district_name"] = (
        df["district_name"]
        .astype(str)
        .str.strip()
        .replace({"Moneragala": "Monaragala"})
    )

if len(master) != 25 or len(climate) != 25:
    raise ValueError("Expected 25 districts")

if len(monthly) != 300:
    raise ValueError("Expected 300 monthly records")

if len(yearly) != 750:
    raise ValueError("Expected 750 yearly records")

if master["district_name"].duplicated().any():
    raise ValueError("Duplicate master districts")

if climate["district_name"].duplicated().any():
    raise ValueError("Duplicate climate districts")

names = set(master["district_name"])

for df in [climate, monthly, yearly]:
    if set(df["district_name"]) != names:
        raise ValueError("District name mismatch")

# ==========================================
# 4. VALIDATE CLIMATE DATA
# ==========================================

required = [
    "district_name",
    "reference_period",
    "climate_mean_temperature_c",
    "climate_mean_daily_solar_kwh_m2",
    "climate_mean_annual_rainfall_mm",
    "years_available",
    "latitude",
    "longitude",
    "source",
    "source_url",
    "method",
    "status"
]

missing = [c for c in required if c not in climate.columns]

if missing:
    raise ValueError(f"Missing columns: {missing}")

numeric_columns = [
    "climate_mean_temperature_c",
    "climate_mean_daily_solar_kwh_m2",
    "climate_mean_annual_rainfall_mm",
    "years_available",
    "latitude",
    "longitude"
]

for col in numeric_columns:
    climate[col] = pd.to_numeric(
        climate[col], errors="raise"
    )

if not np.isfinite(
    climate[numeric_columns].to_numpy()
).all():
    raise ValueError("Invalid climate values")

if not (
    climate["reference_period"] == "1991-2020"
).all():
    raise ValueError("Incorrect reference period")

if not (climate["years_available"] == 30).all():
    raise ValueError("Incomplete historical climate data")

if (
    climate["climate_mean_annual_rainfall_mm"] < 0
).any():
    raise ValueError("Negative annual precipitation")

if (
    climate["climate_mean_daily_solar_kwh_m2"] < 0
).any():
    raise ValueError("Negative solar radiation")

if not climate["latitude"].between(-90, 90).all():
    raise ValueError("Invalid latitude")

if not climate["longitude"].between(-180, 180).all():
    raise ValueError("Invalid longitude")

# ==========================================
# 5. VALIDATE MONTHLY AND YEARLY RECORDS
# ==========================================

if monthly.duplicated(
    ["district_name", "month"]
).any():
    raise ValueError("Duplicate monthly climate records")

if yearly.duplicated(
    ["district_name", "year"]
).any():
    raise ValueError("Duplicate yearly climate records")

monthly["month"] = pd.to_numeric(
    monthly["month"], errors="raise"
)

yearly["year"] = pd.to_numeric(
    yearly["year"], errors="raise"
)

if not monthly["month"].between(1, 12).all():
    raise ValueError("Invalid month values")

if not yearly["year"].between(1991, 2020).all():
    raise ValueError("Invalid historical years")

if not (
    monthly.groupby("district_name")["month"].nunique()
    == 12
).all():
    raise ValueError("Incomplete monthly patterns")

if not (
    yearly.groupby("district_name")["year"].nunique()
    == 30
).all():
    raise ValueError("Incomplete yearly records")

if not (
    monthly["years_available"] == 30
).all():
    raise ValueError("Incomplete monthly climatology")

# ==========================================
# 6. VALIDATE RAINFALL CONSISTENCY
# ==========================================

# The sum of the 12 long-term mean monthly
# rainfall totals should equal the
# 30-year mean annual rainfall.

monthly["mean_monthly_rainfall_mm"] = (
    pd.to_numeric(
        monthly["mean_monthly_rainfall_mm"],
        errors="raise"
    )
)

monthly_sums = (
    monthly.groupby("district_name")[
        "mean_monthly_rainfall_mm"
    ].sum()
)

climate_lookup = climate.set_index("district_name")

for name in names:
    monthly_total = monthly_sums.loc[name]

    annual_total = climate_lookup.loc[
        name, "climate_mean_annual_rainfall_mm"
    ]

    if not np.isclose(
        monthly_total,
        annual_total,
        atol=0.05,
        rtol=0
    ):
        raise ValueError(
            f"Rainfall inconsistency: {name}"
        )

# ==========================================
# 7. CHECK POINT COORDINATES
# ==========================================

# Ensure the historical request used
# the same sampling point as the 2024 data.

coordinate_columns = [
    "climate_2024_sample_lat",
    "climate_2024_sample_lon"
]

if all(c in master.columns for c in coordinate_columns):

    old_coordinates = master.set_index("district_name")

    for name in names:

        old_lat = float(
            old_coordinates.loc[
                name, "climate_2024_sample_lat"
            ]
        )

        old_lon = float(
            old_coordinates.loc[
                name, "climate_2024_sample_lon"
            ]
        )

        new_lat = float(
            climate_lookup.loc[name, "latitude"]
        )

        new_lon = float(
            climate_lookup.loc[name, "longitude"]
        )

        if (
            abs(old_lat - new_lat) > 0.00001
            or abs(old_lon - new_lon) > 0.00001
        ):
            raise ValueError(
                f"Climate sample point mismatch: {name}"
            )

# ==========================================
# 8. CREATE MONTHLY RAINFALL PATTERNS
# ==========================================

monthly_patterns = []

for name, group in monthly.groupby("district_name"):

    group = group.sort_values("month")

    pattern = {
        f"{int(row['month']):02d}": round(
            float(row["mean_monthly_rainfall_mm"]), 3
        )
        for _, row in group.iterrows()
    }

    monthly_patterns.append({
        "district_name": name,
        "nasa_1991_2020_monthly_precipitation_json":
            json.dumps(pattern)
    })

pattern_df = pd.DataFrame(monthly_patterns)

# ==========================================
# 9. PREPARE CLIMATE COLUMNS
# ==========================================

rename_columns = {
    "reference_period":
        "nasa_1991_2020_reference_period",

    "climate_mean_temperature_c":
        "nasa_1991_2020_point_mean_temperature_c",

    "climate_mean_daily_solar_kwh_m2":
        "nasa_1991_2020_point_mean_daily_solar_kwh_m2",

    "climate_mean_annual_rainfall_mm":
        "nasa_1991_2020_point_mean_annual_precipitation_mm",

    "years_available":
        "nasa_1991_2020_years_available",

    "latitude":
        "nasa_1991_2020_sample_latitude",

    "longitude":
        "nasa_1991_2020_sample_longitude",

    "source": "nasa_1991_2020_source",
    "source_url": "nasa_1991_2020_source_url",
    "method": "nasa_1991_2020_method",
    "status": "nasa_1991_2020_status"
}

climate_data = climate[required].rename(
    columns=rename_columns
)

climate_data = climate_data.merge(
    pattern_df,
    on="district_name",
    how="left",
    validate="one_to_one"
)

# Avoid accidentally replacing master columns
new_columns = (
    set(climate_data.columns)
    - {"district_name"}
)

if new_columns.intersection(master.columns):
    raise ValueError(
        "Climatology columns already exist in master"
    )

# ==========================================
# 10. MERGE DATA INTO MASTER
# ==========================================

updated = master.merge(
    climate_data,
    on="district_name",
    how="left",
    validate="one_to_one",
    indicator=True
)

if not (updated["_merge"] == "both").all():
    raise ValueError("Missing climate records after merge")

updated.drop(columns=["_merge"], inplace=True)

if len(updated) != 25:
    raise ValueError("Incorrect district count")

# Keep original generic environmental
# fields unchanged. These NASA measurements
# represent single-point estimates.

# ==========================================
# 11. SAVE DISTRICT MASTER v7
# ==========================================

updated.to_csv(
    OUTPUT_FILE,
    index=False
)

# ==========================================
# 12. PRINT RESULTS
# ==========================================

print("\n=== UPDATED DISTRICT MASTER v7 ===")

print("Districts:", len(updated))
print("Total columns:", len(updated.columns))
print("Reference period: 1991-2020")

print("\nSample climate results:")

print(
    updated[
        [
            "district_name",
            "nasa_1991_2020_point_mean_temperature_c",
            "nasa_1991_2020_point_mean_daily_solar_kwh_m2",
            "nasa_1991_2020_point_mean_annual_precipitation_mm"
        ]
    ].head(10).to_string(index=False)
)

print("\nSaved:", OUTPUT_FILE)

print("Previous district master files unchanged.")
print("Long-term results are provisional point estimates.")
