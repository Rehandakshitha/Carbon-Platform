
from pathlib import Path

import geopandas as gpd
import pandas as pd
import numpy as np
import rasterio

from rasterio.mask import mask
from shapely.geometry import mapping

# 1. Define project directories
ROOT = Path(__file__).resolve().parent.parent

GIS = ROOT / "data" / "raw" / "gis"
RAINFALL = ROOT / "data" / "raw" / "rainfall"
OUTPUT = ROOT / "data" / "processed"

OUTPUT.mkdir(parents=True, exist_ok=True)

# 2. File paths
district_file = GIS / "district_boundaries.geojson"

rainfall_file = (
    RAINFALL / "chirps-v3.0.2024.01.tif"
)

output_file = (
    OUTPUT / "rainfall_january_2024_districts.csv"
)

# 3. Check files
for file in [district_file, rainfall_file]:
    if not file.exists():
        raise FileNotFoundError(f"Missing: {file}")

# 4. Load district boundaries
districts = gpd.read_file(district_file)

if len(districts) != 25:
    raise ValueError("Expected 25 districts.")

districts["geometry"] = (
    districts.geometry.make_valid()
)

results = []

# 5. Open rainfall raster
with rasterio.open(rainfall_file) as src:

    print("=== RAINFALL RASTER INFORMATION ===")
    print("Raster CRS:", src.crs)
    print("Raster width:", src.width)
    print("Raster height:", src.height)
    print("Raster bands:", src.count)
    print("Raster NoData:", src.nodata)

    if src.crs is None:
        raise ValueError("Raster CRS is missing.")

    if src.count != 1:
        raise ValueError("Expected a single rainfall band.")

    # Match district coordinates to rainfall raster
    districts = districts.to_crs(src.crs)

    print("\n=== EXTRACTING DISTRICT RAINFALL ===")

    for _, row in districts.iterrows():

        district_name = row["district_name"]
        geometry = row.geometry

        # Extract raster cells inside district boundary
        try:
            clipped, transform = mask(
                src,
                [mapping(geometry)],
                crop=True,
                filled=False,
                all_touched=False
            )

        except ValueError:
            print(
                f"WARNING: No raster overlap for "
                f"{district_name}"
            )
            continue

        # First rainfall band
        rainfall_values = clipped[0]

        # Remove missing and invalid rainfall values
        rainfall_values = np.ma.masked_invalid(
            rainfall_values
        )

        rainfall_values = np.ma.masked_where(
            rainfall_values < 0,
            rainfall_values
        )

        valid_count = int(
            rainfall_values.count()
        )

        if valid_count == 0:
            print(
                f"WARNING: No valid rainfall pixels "
                f"for {district_name}"
            )
            continue

        # Approximate mean rainfall across raster cells
        mean_rainfall = float(
            rainfall_values.mean()
        )

        results.append({
            "district_name": district_name,
            "year": 2024,
            "month": 1,
            "mean_rainfall_mm": round(
                mean_rainfall, 2
            ),
            "valid_pixel_count": valid_count,
            "source": "CHIRPS v3 Final",
            "source_file": rainfall_file.name,
            "method": "raster_cell_mean"
        })

        print(
            f"{district_name}: "
            f"{mean_rainfall:.2f} mm"
        )

# 6. Create dataframe
df = pd.DataFrame(results)

# Standardize district spelling
if not df.empty:
    df["district_name"] = (
        df["district_name"].replace({
            "Moneragala": "Monaragala"
        })
    )

# 7. Save rainfall data
df.to_csv(output_file, index=False)

# 8. Validation
print("\n=== VALIDATION RESULTS ===")
print("Districts processed:", len(df))
print("Expected districts: 25")

if len(df) == 25:
    print("SUCCESS: All 25 districts processed.")
else:
    print("WARNING: Some districts need review.")

print("\nSaved:", output_file)

print(
    "\nNOTE: This is January 2024 rainfall only, "
    "not annual rainfall."
)

print("Original district master CSV unchanged.")
