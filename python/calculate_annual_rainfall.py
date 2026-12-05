
from pathlib import Path
import calendar

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio

from rasterio.mask import mask
from shapely.geometry import mapping

# ==========================================
# 1. PROJECT PATHS
# ==========================================

ROOT = Path(__file__).resolve().parent.parent

GIS = ROOT / "data" / "raw" / "gis"
RAINFALL = ROOT / "data" / "raw" / "rainfall"
OUTPUT = ROOT / "data" / "processed"

OUTPUT.mkdir(parents=True, exist_ok=True)

DISTRICT_FILE = GIS / "district_boundaries.geojson"

MONTHLY_OUTPUT = (
    OUTPUT / "rainfall_monthly_2024_districts.csv"
)

ANNUAL_OUTPUT = (
    OUTPUT / "rainfall_annual_2024_districts.csv"
)

YEAR = 2024

SOURCE = "CHIRPS v3 Final"
METHOD = "unweighted_mean_of_intersecting_raster_cells"

# ==========================================
# 2. CHECK ALL 12 MONTHLY FILES
# ==========================================

print("=== CHECKING RAINFALL FILES ===")

files = []

for month in range(1, 13):

    filename = f"chirps-v3.0.{YEAR}.{month:02d}.tif"
    filepath = RAINFALL / filename

    if not filepath.is_file():
        print(f"MISSING: {filename}")
    else:
        print(f"FOUND: {filename}")
        files.append((month, filepath))

if len(files) != 12:
    raise FileNotFoundError(
        f"Only {len(files)}/12 rainfall files found. "
        "Download the missing files before continuing."
    )

if not DISTRICT_FILE.is_file():
    raise FileNotFoundError(DISTRICT_FILE)

print("\nAll 12 rainfall files found.")

# ==========================================
# 3. LOAD DISTRICT BOUNDARIES
# ==========================================

districts = gpd.read_file(DISTRICT_FILE)

districts["geometry"] = (
    districts.geometry.make_valid()
)

districts["district_name"] = (
    districts["district_name"]
    .astype(str)
    .str.strip()
    .replace({"Moneragala": "Monaragala"})
)

if len(districts) != 25:
    raise ValueError(
        f"Expected 25 districts, found {len(districts)}"
    )

if districts["district_name"].duplicated().any():
    raise ValueError("Duplicate district names found.")

if districts.crs is None:
    raise ValueError("District CRS is missing.")

# ==========================================
# 4. EXTRACT MONTHLY RAINFALL
# ==========================================

monthly_results = []
reference_grid = None

print("\n=== PROCESSING MONTHLY RAINFALL ===")

for month, filepath in files:

    month_name = calendar.month_name[month]

    print(f"\nProcessing {month_name} {YEAR}...")

    with rasterio.open(filepath) as src:

        if src.crs is None:
            raise ValueError(
                f"Raster CRS missing: {filepath.name}"
            )

        if src.count != 1:
            raise ValueError(
                f"Expected one raster band: {filepath.name}"
            )

        # All months should use the same raster grid.
        current_grid = (
            str(src.crs),
            src.width,
            src.height,
            tuple(src.transform)
        )

        if reference_grid is None:
            reference_grid = current_grid

        elif current_grid != reference_grid:
            raise ValueError(
                f"Raster grid mismatch: {filepath.name}"
            )

        district_shapes = districts.to_crs(src.crs)

        for _, district in district_shapes.iterrows():

            name = district["district_name"]

            clipped, _ = mask(
                src,
                [mapping(district.geometry)],
                crop=True,
                filled=False,
                all_touched=False
            )

            # Preserve the raster's geographic mask.
            # Remove missing, non-finite, and negative values.
            values = clipped[0].compressed()

            values = values[
                np.isfinite(values) & (values >= 0)
            ]

            if len(values) == 0:
                raise ValueError(
                    f"No valid rainfall cells for "
                    f"{name}, month {month}"
                )

            mean_rainfall = float(
                np.mean(values, dtype=np.float64)
            )

            monthly_results.append({
                "district_name": name,
                "year": YEAR,
                "month": month,
                "month_name": month_name,
                "rainfall_mm": round(mean_rainfall, 4),
                "valid_pixel_count": len(values),
                "unit": "mm/month",
                "source": SOURCE,
                "source_file": filepath.name,
                "method": METHOD
            })

    print(f"Completed: {month_name}")

# ==========================================
# 5. VALIDATE MONTHLY DATA
# ==========================================

monthly_df = pd.DataFrame(monthly_results)

expected_rows = 25 * 12

if len(monthly_df) != expected_rows:
    raise ValueError(
        f"Expected {expected_rows} monthly rows, "
        f"found {len(monthly_df)}"
    )

if monthly_df.duplicated(
    ["district_name", "year", "month"]
).any():
    raise ValueError("Duplicate district-month records.")

counts = monthly_df.groupby(
    "district_name"
)["month"].nunique()

if not (counts == 12).all():
    raise ValueError(
        "Some districts are missing monthly data."
    )

# ==========================================
# 6. CALCULATE ANNUAL RAINFALL
# ==========================================

# Monthly CHIRPS values represent monthly totals.
# Summing the 12 district monthly means gives an
# approximate district annual rainfall total.

annual_df = (
    monthly_df
    .groupby("district_name", as_index=False)
    .agg(
        annual_rainfall_mm=("rainfall_mm", "sum"),
        months_available=("month", "nunique"),
        minimum_monthly_pixels=(
            "valid_pixel_count", "min"
        )
    )
)

annual_df["annual_rainfall_mm"] = (
    annual_df["annual_rainfall_mm"].round(2)
)

annual_df["year"] = YEAR
annual_df["unit"] = "mm/year"
annual_df["source"] = SOURCE
annual_df["method"] = (
    "sum_of_12_district_monthly_raster_means"
)

# ==========================================
# 7. CREATE MONTHLY RAINFALL PATTERNS
# ==========================================

monthly_pattern = monthly_df.pivot(
    index="district_name",
    columns="month",
    values="rainfall_mm"
)

monthly_pattern.columns = [
    f"month_{month:02d}_mm"
    for month in monthly_pattern.columns
]

monthly_pattern = (
    monthly_pattern.reset_index()
)

annual_df = annual_df.merge(
    monthly_pattern,
    on="district_name",
    how="left",
    validate="one_to_one"
)

# ==========================================
# 8. SAVE OUTPUT FILES
# ==========================================

monthly_df = monthly_df.sort_values(
    ["district_name", "month"]
)

annual_df = annual_df.sort_values(
    "district_name"
)

monthly_df.to_csv(
    MONTHLY_OUTPUT, index=False
)

annual_df.to_csv(
    ANNUAL_OUTPUT, index=False
)

# ==========================================
# 9. DISPLAY RESULTS
# ==========================================

print("\n=== FINAL RAINFALL RESULTS ===")

print("Districts:", annual_df["district_name"].nunique())
print("Monthly records:", len(monthly_df))
print("Months processed:", len(files))

print("\nAnnual rainfall by district:")

print(
    annual_df[
        ["district_name", "annual_rainfall_mm"]
    ].to_string(index=False)
)

print("\n=== FILES SAVED ===")

print(MONTHLY_OUTPUT)
print(ANNUAL_OUTPUT)

print("\nIMPORTANT:")
print("These values represent rainfall in 2024 only.")
print("They are not multi-year climate averages.")
print("Original district master CSV remains unchanged.")
