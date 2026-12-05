
from pathlib import Path
import numpy as np
import pandas as pd

# =====================================
# 1. PROJECT PATHS
# =====================================

ROOT = Path(__file__).resolve().parent.parent

DISTRICTS = ROOT / "data" / "districts"
PROCESSED = ROOT / "data" / "processed"

MASTER_FILE = (
    DISTRICTS /
    "district_master_v3_climate2024_provisional.csv"
)

ELEVATION_FILE = (
    PROCESSED /
    "district_elevation_summary_v0.csv"
)

OUTPUT_FILE = (
    DISTRICTS /
    "district_master_v4_elevation_provisional.csv"
)

# =====================================
# 2. LOAD DATASETS
# =====================================

master = pd.read_csv(
    MASTER_FILE, keep_default_na=False
)

elevation = pd.read_csv(ELEVATION_FILE)

print("=== INPUT DATA ===")
print("Master districts:", len(master))
print("Elevation districts:", len(elevation))

# =====================================
# 3. STANDARDIZE DISTRICT NAMES
# =====================================

for df in [master, elevation]:

    df["district_name"] = (
        df["district_name"]
        .astype(str)
        .str.strip()
        .replace({"Moneragala": "Monaragala"})
    )

    if len(df) != 25:
        raise ValueError("Expected 25 districts")

    if df["district_name"].duplicated().any():
        raise ValueError("Duplicate district names")

if set(master["district_name"]) != set(
    elevation["district_name"]
):
    raise ValueError(
        "District names do not match"
    )

# =====================================
# 4. VALIDATE ELEVATION
# =====================================

required = [
    "district_name",
    "sampled_min_elevation_m",
    "sampled_max_elevation_m",
    "sampled_mean_elevation_m",
    "elevation_sample_count",
    "source",
    "status"
]

missing = [
    c for c in required
    if c not in elevation.columns
]

if missing:
    raise ValueError(
        f"Missing columns: {missing}"
    )

numeric = [
    "sampled_min_elevation_m",
    "sampled_max_elevation_m",
    "sampled_mean_elevation_m",
    "elevation_sample_count"
]

for col in numeric:
    elevation[col] = pd.to_numeric(
        elevation[col], errors="raise"
    )

if not np.isfinite(
    elevation[numeric].to_numpy()
).all():
    raise ValueError("Invalid elevation values")

# Verify sampled elevation ranges
if not (
    elevation["sampled_min_elevation_m"]
    <= elevation["sampled_mean_elevation_m"]
).all():
    raise ValueError("Invalid minimum elevation")

if not (
    elevation["sampled_mean_elevation_m"]
    <= elevation["sampled_max_elevation_m"]
).all():
    raise ValueError("Invalid maximum elevation")

if not (
    elevation["elevation_sample_count"] == 9
).all():
    raise ValueError(
        "Expected 9 samples per district"
    )

# =====================================
# 5. PREPARE ELEVATION DATA
# =====================================

elevation_data = elevation[required].rename(
    columns={
        "source": "elevation_source",
        "status": "elevation_status"
    }
)

elevation_data["elevation_sampling_method"] = (
    "9_geographically_distributed_sample_points"
)

# =====================================
# 6. MERGE WITH DISTRICT MASTER
# =====================================

updated = master.merge(
    elevation_data,
    on="district_name",
    how="left",
    validate="one_to_one",
    indicator=True
)

if not (updated["_merge"] == "both").all():
    raise ValueError(
        "Some districts lack elevation data"
    )

updated.drop(
    columns=["_merge"], inplace=True
)

# Original elevation_m column is preserved.
# Sample-based values are kept separately.

# =====================================
# 7. SAVE UPDATED DATASET
# =====================================

updated.to_csv(
    OUTPUT_FILE, index=False
)

# =====================================
# 8. DISPLAY RESULTS
# =====================================

print("\n=== UPDATED DISTRICT MASTER ===")

print("Districts:", len(updated))
print("Total columns:", len(updated.columns))

print("\nSample elevation values:")

print(
    updated[
        [
            "district_name",
            "sampled_min_elevation_m",
            "sampled_max_elevation_m",
            "sampled_mean_elevation_m"
        ]
    ].head(10).to_string(index=False)
)

print("\nSaved:", OUTPUT_FILE)

print("Previous master files unchanged.")
print("Elevation values remain provisional.")
