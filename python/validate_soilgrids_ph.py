
from pathlib import Path
from datetime import datetime, timezone
import json
import math

import numpy as np
import rasterio


# ==========================================
# DAY 8 - SOILGRIDS PH QUALITY CONTROL
# ==========================================

ROOT = Path(__file__).resolve().parent.parent

RASTER_FILE = (
    ROOT / "data" / "raw" / "soilgrids"
    / "colombo_soil_ph_0_5cm.tif"
)

OUTPUT_FILE = (
    ROOT / "data" / "raw" / "soilgrids"
    / "colombo_soil_ph_metadata.json"
)

LATITUDE = 6.848237
LONGITUDE = 80.028636

print("=== SOILGRIDS PH QUALITY VALIDATION ===")

if not RASTER_FILE.exists():
    raise FileNotFoundError(RASTER_FILE)

with rasterio.open(RASTER_FILE) as src:

    if src.crs is None or src.crs.to_epsg() != 4326:
        raise ValueError("Expected EPSG:4326 raster")

    if src.count != 1:
        raise ValueError("Expected one raster band")

    data = src.read(1)

    # For this pH layer, zero is not a
    # usable soil-pH prediction.
    valid_pixels = (
        np.isfinite(data)
        & (data > 0)
        & (data <= 140)
    )

    total_pixels = data.size
    valid_count = int(valid_pixels.sum())
    unavailable_count = total_pixels - valid_count

    print("\n=== RASTER QUALITY ===")
    print("Total pixels:", total_pixels)
    print("Valid pH pixels:", valid_count)
    print("Unavailable/invalid pixels:", unavailable_count)

    if valid_count:
        valid_ph = data[valid_pixels] / 10.0

        print("Minimum valid pH:", valid_ph.min())
        print("Maximum valid pH:", valid_ph.max())

    # Identify the cell containing our test point.
    if not (
        src.bounds.left <= LONGITUDE <= src.bounds.right
        and src.bounds.bottom <= LATITUDE <= src.bounds.top
    ):
        raise ValueError("Test point outside raster")

    row, col = src.index(LONGITUDE, LATITUDE)

    raw_value = float(data[row, col])

    print("\n=== COLOMBO POINT ===")
    print("Latitude:", LATITUDE)
    print("Longitude:", LONGITUDE)
    print("Raw value:", raw_value)

    if valid_pixels[row, col]:
        soil_ph = raw_value / 10.0
        status = "provisional_prediction"
        print("Soil pH:", soil_ph)
    else:
        soil_ph = None
        status = "missing_or_invalid_prediction"

        print("Soil pH: UNAVAILABLE")
        print("Reason: Zero or invalid raster value")

    # Find the nearest valid pixel for diagnostics.
    # Do NOT substitute it for the requested point.
    nearest = None

    if valid_count:
        locations = np.argwhere(valid_pixels)

        nearest_index = np.argmin(
            (locations[:, 0] - row) ** 2
            + (locations[:, 1] - col) ** 2
        )

        nearest_row, nearest_col = locations[
            nearest_index
        ]

        nearest_lon, nearest_lat = src.xy(
            int(nearest_row),
            int(nearest_col)
        )

        nearest_raw = float(
            data[nearest_row, nearest_col]
        )

        nearest = {
            "latitude": nearest_lat,
            "longitude": nearest_lon,
            "soil_ph": nearest_raw / 10.0,
        }

        print("\n=== NEAREST VALID PIXEL ===")
        print("Latitude:", round(nearest_lat, 6))
        print("Longitude:", round(nearest_lon, 6))
        print("Soil pH:", nearest["soil_ph"])
        print(
            "NOTE: This is a different location, "
            "not a replacement for Colombo's value."
        )

# ==========================================
# SAVE CORRECTED METADATA
# ==========================================

metadata = {
    "source": "ISRIC SoilGrids",
    "coverage": "phh2o_0-5cm_mean",
    "latitude": LATITUDE,
    "longitude": LONGITUDE,
    "raw_value": raw_value,
    "soil_ph": soil_ph,
    "review_status": status,
    "total_pixels": total_pixels,
    "valid_pixels": valid_count,
    "unavailable_pixels": unavailable_count,
    "nearest_valid_pixel_diagnostic": nearest,
    "note": (
        "Zero is treated as unavailable. "
        "Nearby predictions are not substituted."
    ),
    "validated_at_utc": datetime.now(
        timezone.utc
    ).isoformat(),
}

OUTPUT_FILE.write_text(
    json.dumps(metadata, indent=2),
    encoding="utf-8"
)

print("\n=== FINAL RESULT ===")
print("Status:", status)
print("Corrected soil pH:", soil_ph)
print("Metadata updated:", OUTPUT_FILE)
print("Original GeoTIFF unchanged")
print("PostgreSQL unchanged")

print("\nSUCCESS: Soil pH quality check completed")
