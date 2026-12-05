
from pathlib import Path
import json

import numpy as np
import pandas as pd

# 1. Project paths
ROOT = Path(__file__).resolve().parent.parent
DISTRICTS = ROOT / "data" / "districts"
PROCESSED = ROOT / "data" / "processed"

MASTER_FILE = (
    DISTRICTS / "district_master_v1_provisional.csv"
)

RAINFALL_FILE = (
    PROCESSED / "rainfall_annual_2024_districts.csv"
)

OUTPUT_FILE = (
    DISTRICTS / "district_master_v2_rainfall2024_provisional.csv"
)

# 2. Load datasets
master = pd.read_csv(MASTER_FILE, keep_default_na=False)
rainfall = pd.read_csv(RAINFALL_FILE)

print("=== INPUT DATA ===")
print("Master districts:", len(master))
print("Rainfall districts:", len(rainfall))

# 3. Standardize district names
for df in [master, rainfall]:
    df["district_name"] = (
        df["district_name"]
        .astype(str)
        .str.strip()
        .replace({"Moneragala": "Monaragala"})
    )

# 4. Check uniqueness and district counts
for df, name in [
    (master, "Master"),
    (rainfall, "Rainfall")
]:
    if len(df) != 25:
        raise ValueError(
            f"{name}: Expected 25 districts, found {len(df)}"
        )

    if df["district_name"].duplicated().any():
        raise ValueError(f"{name} contains duplicates")

if set(master["district_name"]) != set(rainfall["district_name"]):
    raise ValueError(
        "District names do not match between datasets."
    )

# 5. Validate rainfall columns
month_cols = [
    f"month_{m:02d}_mm"
    for m in range(1, 13)
]

required = [
    "annual_rainfall_mm",
    "months_available",
    "year",
    "source",
    "method"
] + month_cols

missing = [c for c in required if c not in rainfall.columns]

if missing:
    raise ValueError(f"Missing rainfall columns: {missing}")

# 6. Check numeric rainfall values
for col in month_cols + ["annual_rainfall_mm"]:
    rainfall[col] = pd.to_numeric(
        rainfall[col], errors="raise"
    )

values = rainfall[month_cols + ["annual_rainfall_mm"]]

if not np.isfinite(values.to_numpy()).all():
    raise ValueError("Invalid or missing rainfall values")

if (values < 0).any().any():
    raise ValueError("Negative rainfall detected")

if not (rainfall["months_available"] == 12).all():
    raise ValueError("Some districts lack 12 months")

if not (rainfall["year"] == 2024).all():
    raise ValueError("Unexpected rainfall year")

# Confirm annual values match sum of months
monthly_totals = rainfall[month_cols].sum(axis=1)

difference = (
    monthly_totals - rainfall["annual_rainfall_mm"]
).abs()

if (difference > 0.02).any():
    raise ValueError(
        "Annual rainfall does not match monthly totals"
    )

# 7. Create structured monthly rainfall values
def monthly_pattern(row):
    return json.dumps({
        f"{m:02d}": round(
            float(row[f"month_{m:02d}_mm"]), 4
        )
        for m in range(1, 13)
    })

rainfall["rainfall_2024_monthly_json"] = (
    rainfall.apply(monthly_pattern, axis=1)
)

# 8. Prepare rainfall columns for merging
rainfall_data = rainfall[
    [
        "district_name",
        "annual_rainfall_mm",
        "rainfall_2024_monthly_json",
        "source",
        "method"
    ]
].rename(columns={
    "annual_rainfall_mm": "rainfall_2024_annual_mm",
    "source": "rainfall_2024_source",
    "method": "rainfall_2024_method"
})

# 9. Merge rainfall with the district master
updated = master.merge(
    rainfall_data,
    on="district_name",
    how="left",
    validate="one_to_one"
)

if updated["rainfall_2024_annual_mm"].isna().any():
    raise ValueError("Missing rainfall after merge")

# 10. Add provenance and quality status
updated["rainfall_2024_year"] = 2024
updated["rainfall_2024_status"] = (
    "PROVISIONAL_SINGLE_YEAR_GRID_ESTIMATE"
)

# 11. Save updated dataset
updated.to_csv(OUTPUT_FILE, index=False)

# 12. Display results
print("\n=== UPDATED MASTER DATASET ===")
print("Districts:", len(updated))
print("Total columns:", len(updated.columns))
print("Rainfall year: 2024")

print("\nSample rainfall data:")

print(
    updated[
        ["district_name", "rainfall_2024_annual_mm"]
    ].head(10).to_string(index=False)
)

print("\nSaved:", OUTPUT_FILE)
print("Original master datasets unchanged.")
print("Long-term mean annual rainfall is still pending.")
