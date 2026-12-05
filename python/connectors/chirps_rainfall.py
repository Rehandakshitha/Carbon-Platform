
from pathlib import Path
import csv
import math

import numpy as np
import rasterio

from rasterio.crs import CRS
from rasterio.warp import transform
from rasterio.windows import Window


# ==========================================
# DAY 8 - CHIRPS RAINFALL CONNECTOR
# ==========================================

ROOT = Path(__file__).resolve().parents[2]

RAINFALL_DIR = ROOT / "data" / "raw" / "rainfall"

OUTPUT_DIR = ROOT / "data" / "processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

YEAR = 2024

# Colombo representative test location
LATITUDE = 6.848237
LONGITUDE = 80.028636

OUTPUT_FILE = (
    OUTPUT_DIR / "day8_chirps_colombo_point_2024.csv"
)


# ==========================================
# 1. EXTRACT RAINFALL AT ONE POINT
# ==========================================

def extract_rainfall_point(
    raster_path,
    latitude,
    longitude,
):

    with rasterio.open(raster_path) as src:

        if src.crs is None:
            raise ValueError(
                f"Missing CRS: {raster_path.name}"
            )

        if src.count != 1:
            raise ValueError(
                "Expected a single-band raster"
            )

        # Convert WGS84 GPS coordinates into
        # the raster's coordinate system.
        xs, ys = transform(
            CRS.from_epsg(4326),
            src.crs,
            [longitude],
            [latitude],
        )

        x = xs[0]
        y = ys[0]

        # Find the raster cell containing
        # the requested geographic point.
        row, col = src.index(x, y)

        if not (
            0 <= row < src.height
            and 0 <= col < src.width
        ):
            raise ValueError(
                "Location is outside raster coverage"
            )

        # Read only one raster cell,
        # instead of loading the entire map.
        pixel = src.read(
            1,
            window=Window(col, row, 1, 1),
            masked=True,
        )[0, 0]

        # Reject cells marked as NoData.
        if np.ma.is_masked(pixel):
            raise ValueError(
                "Rainfall value is missing at this point"
            )

        rainfall = float(pixel)

        if not math.isfinite(rainfall):
            raise ValueError(
                "Invalid rainfall value"
            )

        # Zero rainfall is valid.
        # Negative rainfall is not.
        if rainfall < 0:
            raise ValueError(
                f"Unexpected negative rainfall: {rainfall}"
            )

        return rainfall, {
            "crs": str(src.crs),
            "width": src.width,
            "height": src.height,
            "nodata": src.nodata,
            "pixel_row": row,
            "pixel_column": col,
        }


# ==========================================
# 2. PROCESS ALL TWELVE MONTHS
# ==========================================

def main():

    print("=== DAY 8: CHIRPS RAINFALL EXTRACTION ===")
    print("Location: Colombo test point")
    print("Latitude:", LATITUDE)
    print("Longitude:", LONGITUDE)
    print("Year:", YEAR)

    records = []

    for month in range(1, 13):

        filename = (
            f"chirps-v3.0.{YEAR}.{month:02d}.tif"
        )

        raster_path = RAINFALL_DIR / filename

        if not raster_path.exists():
            raise FileNotFoundError(
                f"Missing raster: {raster_path}"
            )

        rainfall, metadata = extract_rainfall_point(
            raster_path,
            LATITUDE,
            LONGITUDE,
        )

        if month == 1:
            print("\n=== RASTER INFORMATION ===")
            print("CRS:", metadata["crs"])
            print(
                "Dimensions:",
                metadata["width"],
                "x",
                metadata["height"],
            )
            print("NoData:", metadata["nodata"])

        records.append({
            "year_month": f"{YEAR}{month:02d}",
            "latitude": LATITUDE,
            "longitude": LONGITUDE,
            "rainfall_mm": round(rainfall, 3),
            "source": "CHIRPS v3.0",
            "extraction_method": "raster_cell_at_point",
            "review_status": "provisional",
        })

        print(
            f"{YEAR}-{month:02d}: "
            f"{rainfall:.2f} mm"
        )

    # ======================================
    # 3. VALIDATE RESULTS
    # ======================================

    if len(records) != 12:
        raise ValueError(
            "Expected 12 monthly records"
        )

    annual_rainfall = sum(
        record["rainfall_mm"]
        for record in records
    )

    # ======================================
    # 4. SAVE TO CSV
    # ======================================

    if OUTPUT_FILE.exists():
        raise FileExistsError(
            f"Output already exists: {OUTPUT_FILE}"
        )

    with OUTPUT_FILE.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(records[0].keys()),
        )

        writer.writeheader()
        writer.writerows(records)

    # ======================================
    # 5. FINAL RESULTS
    # ======================================

    print("\n=== FINAL RESULTS ===")

    print("Months processed:", len(records))
    print(
        "Annual point rainfall:",
        f"{annual_rainfall:.2f} mm"
    )

    print("Output:", OUTPUT_FILE)

    print(
        "\nSUCCESS: CHIRPS point extraction completed"
    )

    print("PostgreSQL database unchanged")


if __name__ == "__main__":
    main()
