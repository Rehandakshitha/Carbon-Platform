
from pathlib import Path

import numpy as np
import rasterio


# ==========================================
# DAY 8 - SOILGRIDS RASTER DIAGNOSTICS
# ==========================================

ROOT = Path(__file__).resolve().parent.parent

RASTER_FILE = (
    ROOT
    / "data"
    / "raw"
    / "soilgrids"
    / "colombo_soil_ph_0_5cm.tif"
)

LATITUDE = 6.848237
LONGITUDE = 80.028636


print("=== SOILGRIDS RASTER DIAGNOSTICS ===")

if not RASTER_FILE.exists():
    raise FileNotFoundError(RASTER_FILE)

with rasterio.open(RASTER_FILE) as src:

    data = src.read(1)
    mask = src.read_masks(1)

    print("\n=== RASTER INFORMATION ===")
    print("CRS:", src.crs)
    print("Width:", src.width)
    print("Height:", src.height)
    print("Data type:", src.dtypes[0])
    print("NoData:", src.nodata)
    print("Resolution:", src.res)
    print("Bounds:", src.bounds)

    print("\n=== PIXEL STATISTICS ===")

    print("Total pixels:", data.size)
    print("Zero pixels:", np.count_nonzero(data == 0))
    print("Positive pixels:", np.count_nonzero(data > 0))
    print("Negative pixels:", np.count_nonzero(data < 0))

    print("Minimum value:", np.min(data))
    print("Maximum value:", np.max(data))

    print(
        "Unique values:",
        np.unique(data)[:30]
    )

    print(
        "Pixels marked valid by raster mask:",
        np.count_nonzero(mask > 0)
    )

    print("\n=== COLOMBO TEST POINT ===")

    row, col = src.index(
        LONGITUDE,
        LATITUDE
    )

    print("Pixel row:", row)
    print("Pixel column:", col)

    if (
        0 <= row < src.height
        and 0 <= col < src.width
    ):
        raw_value = float(data[row, col])

        print("Raw pixel value:", raw_value)
        print("Raster mask:", mask[row, col])

        if raw_value <= 0:
            print(
                "WARNING: Invalid or missing "
                "soil pH prediction."
            )
        else:
            soil_ph = raw_value / 10

            print("Converted pH:", soil_ph)
    else:
        print("ERROR: Point outside raster")

    print("\n=== CENTER PIXEL SAMPLE ===")

    center_row = src.height // 2
    center_col = src.width // 2

    sample = data[
        max(0, center_row - 2):center_row + 3,
        max(0, center_col - 2):center_col + 3
    ]

    print(sample)

    print("\n=== RASTER METADATA ===")
    print(src.tags())

print("\nDiagnostics complete.")
print("No database changes were made.")
