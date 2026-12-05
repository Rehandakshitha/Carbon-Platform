
from pathlib import Path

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
    "district_master_v2_rainfall2024_provisional.csv"
)

NASA_FILE = (
    PROCESSED /
    "nasa_power_annual_2024_districts.csv"
)

OUTPUT_FILE = (
    DISTRICTS /
    "district_master_v3_climate2024_provisional.csv"
)

# ==========================================
# 2. LOAD DATASETS
# ==========================================

for path in [MASTER_FILE, NASA_FILE]:
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")

master = pd.read_csv(
    MASTER_FILE, keep_default_na=False
)

nasa = pd.read_csv(NASA_FILE)

print("=== INPUT DATA ===")
print("Master districts:", len(master))
print("NASA districts:", len(nasa))

# ==========================================
# 3. STANDARDIZE DISTRICT NAMES
# ==========================================

for df in [master, nasa]:

    df["district_name"] = (
        df["district_name"]
        .astype(str)
        .str.strip()
        .replace({"Moneragala": "Monaragala"})
    )

    if len(df) != 25:
        raise ValueError(
            "Expected exactly 25 districts."
        )

    if df["district_name"].duplicated().any():
        raise ValueError(
            "Duplicate district names detected."
        )

if set(master["district_name"]) != set(nasa["district_name"]):
    raise ValueError(
        "District names do not match."
    )

# ==========================================
# 4. VALIDATE NASA DATA
# ==========================================

required_columns = [
    "district_name",
    "year",
    "mean_temperature_c",
    "mean_daily_solar_kwh_m2",
    "latitude",
    "longitude",
    "months_available",
    "source",
    "method",
    "data_status"
]

missing = [
    col for col in required_columns
    if col not in nasa.columns
]

if missing:
    raise ValueError(
        f"Missing NASA columns: {missing}"
    )

numeric_columns = [
    "mean_temperature_c",
    "mean_daily_solar_kwh_m2",
    "latitude",
    "longitude",
    "year",
    "months_available"
]

for col in numeric_columns:
    nasa[col] = pd.to_numeric(
        nasa[col], errors="raise"
    )

if not np.isfinite(
    nasa[numeric_columns].to_numpy()
).all():
    raise ValueError("Invalid numeric NASA data.")

if not (nasa["year"] == 2024).all():
    raise ValueError("Unexpected data year.")

if not (nasa["months_available"] == 12).all():
    raise ValueError("Incomplete monthly data.")

if not nasa["mean_temperature_c"].between(
    -60, 60
).all():
    raise ValueError("Temperature outside valid range.")

if not nasa["mean_daily_solar_kwh_m2"].between(
    0, 20
).all():
    raise ValueError("Solar radiation outside valid range.")

if not nasa["latitude"].between(-90, 90).all():
    raise ValueError("Invalid latitude.")

if not nasa["longitude"].between(-180, 180).all():
    raise ValueError("Invalid longitude.")

# ==========================================
# 5. PREPARE NASA COLUMNS
# ==========================================

# Explicitly label these as single-point
# 2024 estimates rather than district averages.

nasa_data = nasa[required_columns].rename(columns={
    "year": "climate_2024_year",

    "mean_temperature_c":
        "temperature_2024_samplepoint_mean_c",

    "mean_daily_solar_kwh_m2":
        "solar_2024_samplepoint_mean_daily_kwh_m2",

    "latitude": "climate_2024_sample_lat",
    "longitude": "climate_2024_sample_lon",

    "months_available":
        "climate_2024_months_available",

    "source": "climate_2024_source",
    "method": "climate_2024_method",
    "data_status": "climate_2024_status"
})

# ==========================================
# 6. MERGE WITH DISTRICT MASTER
# ==========================================

updated = master.merge(
    nasa_data,
    on="district_name",
    how="left",
    validate="one_to_one",
    indicator=True
)

if not (updated["_merge"] == "both").all():
    raise ValueError(
        "Some districts are missing NASA records."
    )

updated = updated.drop(columns=["_merge"])

# Preserve original long-term climate columns.
# These will be populated after multi-year
# environmental data collection.

# ==========================================
# 7. SAVE THE NEW DATASET
# ==========================================

updated.to_csv(
    OUTPUT_FILE,
    index=False
)

# ==========================================
# 8. DISPLAY RESULTS
# ==========================================

print("\n=== UPDATED CLIMATE DATASET ===")

print("Districts:", len(updated))
print("Total columns:", len(updated.columns))
print("Data year: 2024")

print("\nSample climate values:")

print(
    updated[
        [
            "district_name",
            "rainfall_2024_annual_mm",
            "temperature_2024_samplepoint_mean_c",
            "solar_2024_samplepoint_mean_daily_kwh_m2"
        ]
    ].head(10).to_string(index=False)
)

print("\nSaved:", OUTPUT_FILE)

print("Previous master datasets unchanged.")
print("Climate results remain provisional.")
