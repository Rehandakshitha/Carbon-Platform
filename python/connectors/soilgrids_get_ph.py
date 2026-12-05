
from pathlib import Path
import os

from dotenv import load_dotenv
from datetime import datetime, timezone
import json
import math

import requests
import rasterio
from rasterio.io import MemoryFile
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


# ==========================================
# DAY 8 - SOILGRIDS SOIL PH EXTRACTION
# ==========================================

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env", override=False)

OUTPUT_DIR = ROOT / "data" / "raw" / "soilgrids"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

WCS_URL = os.environ.get(
    "CARBON_SOILGRIDS_WCS_URL",
    "https://maps.isric.org/mapserv"
)

COVERAGE = "phh2o_0-5cm_mean"

CRS_URI = (
    "http://www.opengis.net/def/crs/EPSG/0/4326"
)

# Colombo representative test point.
LATITUDE = 6.848237
LONGITUDE = 80.028636

# Small bounding box around the location.
BUFFER_DEGREES = 0.015

WEST = LONGITUDE - BUFFER_DEGREES
EAST = LONGITUDE + BUFFER_DEGREES
SOUTH = LATITUDE - BUFFER_DEGREES
NORTH = LATITUDE + BUFFER_DEGREES

OUTPUT_TIF = OUTPUT_DIR / "colombo_soil_ph_0_5cm.tif"
OUTPUT_JSON = OUTPUT_DIR / "colombo_soil_ph_metadata.json"


def create_session():
    session = requests.Session()

    retry = Retry(
        total=2,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
    )

    session.mount(
        "https://",
        HTTPAdapter(max_retries=retry)
    )

    return session


def extract_soil_ph():

    print("=== DAY 8: SOILGRIDS PH EXTRACTION ===")

    # Repeated SUBSET parameters are required
    # for the two geographic axes.
    params = [
        ("map", "/map/phh2o.map"),
        ("SERVICE", "WCS"),
        ("VERSION", "2.0.1"),
        ("REQUEST", "GetCoverage"),
        ("COVERAGEID", COVERAGE),
        ("FORMAT", "GEOTIFF_INT16"),
        (
            "SUBSET",
            f"long({WEST:.6f},{EAST:.6f})"
        ),
        (
            "SUBSET",
            f"lat({SOUTH:.6f},{NORTH:.6f})"
        ),
        ("SUBSETTINGCRS", CRS_URI),
        ("OUTPUTCRS", CRS_URI),
    ]

    print("Location: Colombo test point")
    print("Coverage:", COVERAGE)
    print("Requesting small GeoTIFF subset...")

    with create_session() as session:
        response = session.get(
            WCS_URL,
            params=params,
            timeout=90,
        )

        response.raise_for_status()

    content = response.content

    # Reject XML service errors or HTML pages.
    tiff_signatures = (
        b"II*\x00",
        b"MM\x00*",
        b"II+\x00",
        b"MM\x00+",
    )

    if not content.startswith(tiff_signatures):
        print("Unexpected server response:")
        print(content[:1000].decode(
            "utf-8", errors="replace"
        ))
        raise RuntimeError(
            "SoilGrids did not return a GeoTIFF"
        )

    # Validate the raster before saving it.
    with MemoryFile(content) as memfile:
        with memfile.open() as src:

            print("Raster CRS:", src.crs)
            print("Raster dimensions:",
                  src.width, "x", src.height)
            print("Raster bounds:", src.bounds)
            print("NoData value:", src.nodata)

            if src.count != 1:
                raise ValueError(
                    "Expected a single raster band"
                )

            if src.crs is None:
                raise ValueError(
                    "Raster has no coordinate system"
                )

            # We requested EPSG:4326 output.
            if src.crs.to_epsg() != 4326:
                raise ValueError(
                    "Unexpected raster CRS. "
                    "Coordinate transformation is required."
                )

            if not (
                src.bounds.left <= LONGITUDE <= src.bounds.right
                and src.bounds.bottom <= LATITUDE <= src.bounds.top
            ):
                raise ValueError(
                    "Test point falls outside raster bounds"
                )

            # Find the raster cell containing the point.
            row, col = src.index(
                LONGITUDE,
                LATITUDE
            )

            band = src.read(1, masked=True)

            pixel = band[row, col]

            if hasattr(pixel, "mask") and pixel.mask:
                raise ValueError(
                    "SoilGrids returned NoData at the point"
                )

            raw_value = float(pixel)

            if not math.isfinite(raw_value):
                raise ValueError(
                    "Non-finite soil pH raster value"
                )

            # SoilGrids pH is stored as pH x 10.
            soil_ph = raw_value / 10.0

            if not 0 <= soil_ph <= 14:
                raise ValueError(
                    f"Unexpected soil pH: {soil_ph}"
                )

    # Save only after validation succeeds.
    OUTPUT_TIF.write_bytes(content)

    metadata = {
        "source": "ISRIC SoilGrids",
        "coverage": COVERAGE,
        "depth_cm": "0-5",
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "raw_raster_value": raw_value,
        "scale_factor": 10,
        "soil_ph": soil_ph,
        "fetched_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "review_status": "provisional",
        "method": "WCS raster cell sampling",
        "limitation": (
            "Modelled soil prediction at one "
            "location; not a laboratory measurement "
            "or plot-wide average."
        ),
    }

    OUTPUT_JSON.write_text(
        json.dumps(metadata, indent=2),
        encoding="utf-8",
    )

    print("\n=== SOIL PH RESULT ===")
    print("Raw raster value:", raw_value)
    print("Converted soil pH:", soil_ph)

    print("\nGeoTIFF saved:", OUTPUT_TIF)
    print("Metadata saved:", OUTPUT_JSON)

    print("\nSUCCESS: Soil pH extraction completed")
    print("PostgreSQL database unchanged")


if __name__ == "__main__":
    extract_soil_ph()
