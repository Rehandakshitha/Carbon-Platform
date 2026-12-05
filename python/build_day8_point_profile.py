
from pathlib import Path
from datetime import datetime, timezone
import json
import math

import pandas as pd

from connectors.chirps_rainfall import extract_rainfall_point
from connectors.srtm_elevation import fetch_srtm_elevation


# ==========================================
# DAY 8 - COMBINED ENVIRONMENTAL PROFILE
# ==========================================

ROOT = Path(__file__).resolve().parent.parent

RAINFALL_DIR = ROOT / "data" / "raw" / "rainfall"

SOIL_METADATA = (
    ROOT / "data" / "raw" / "soilgrids"
    / "colombo_soil_ph_metadata.json"
)

OUTPUT_DIR = ROOT / "data" / "processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Representative Colombo test point.
# This is NOT a registered farm plot.
LOCATION_NAME = "Colombo_Test_Point"
LATITUDE = 6.848237
LONGITUDE = 80.028636
YEAR = 2024

PROFILE_OUTPUT = (
    OUTPUT_DIR / "day8_colombo_environment_profile.json"
)

MONTHLY_OUTPUT = (
    OUTPUT_DIR / "day8_colombo_rainfall_profile.csv"
)


# ==========================================
# 1. EXTRACT CHIRPS RAINFALL
# ==========================================

def collect_rainfall():

    print("\n=== CHIRPS RAINFALL ===")

    records = []

    for month in range(1, 13):

        raster_path = (
            RAINFALL_DIR
            / f"chirps-v3.0.{YEAR}.{month:02d}.tif"
        )

        if not raster_path.exists():
            raise FileNotFoundError(raster_path)

        rainfall, _ = extract_rainfall_point(
            raster_path,
            LATITUDE,
            LONGITUDE,
        )

        if not math.isfinite(rainfall) or rainfall < 0:
            raise ValueError("Invalid CHIRPS rainfall")

        records.append({
            "year_month": f"{YEAR}{month:02d}",
            "rainfall_mm": round(rainfall, 3),
        })

    annual_total = round(
        sum(row["rainfall_mm"] for row in records),
        2,
    )

    print("Months collected:", len(records))
    print("Annual rainfall:", annual_total, "mm")

    return records, annual_total


# ==========================================
# 2. COLLECT SRTM ELEVATION
# ==========================================

def collect_elevation():

    print("\n=== SRTM ELEVATION ===")

    result = fetch_srtm_elevation(
        latitude=LATITUDE,
        longitude=LONGITUDE,
    )

    elevation = result["elevation_m"]

    if not math.isfinite(elevation):
        raise ValueError("Invalid SRTM elevation")

    print("Elevation:", elevation, "m")
    print("Cache hit:", result["cache_hit"])

    return result


# ==========================================
# 3. LOAD VALIDATED SOIL STATUS
# ==========================================

def collect_soil():

    print("\n=== SOILGRIDS SOIL DATA ===")

    if not SOIL_METADATA.exists():
        raise FileNotFoundError(SOIL_METADATA)

    soil = json.loads(
        SOIL_METADATA.read_text(encoding="utf-8")
    )

    if (
        abs(soil["latitude"] - LATITUDE) > 0.000001
        or abs(soil["longitude"] - LONGITUDE) > 0.000001
    ):
        raise ValueError(
            "Soil metadata location does not match"
        )

    soil_ph = soil.get("soil_ph")
    soil_status = soil.get("review_status")

    if soil_ph is not None:
        if (
            not isinstance(soil_ph, (int, float))
            or not math.isfinite(soil_ph)
            or not 0 < soil_ph <= 14
        ):
            raise ValueError("Invalid soil pH")

    print("Soil pH:", soil_ph)
    print("Status:", soil_status)

    return soil_ph, soil_status


# ==========================================
# 4. BUILD COMBINED PROFILE
# ==========================================

def main():

    print("=== DAY 8: ENVIRONMENTAL INTEGRATION ===")

    print("Location:", LOCATION_NAME)
    print("Latitude:", LATITUDE)
    print("Longitude:", LONGITUDE)

    monthly_rainfall, annual_rainfall = (
        collect_rainfall()
    )

    elevation = collect_elevation()

    soil_ph, soil_status = collect_soil()

    profile = {
        "location_name": LOCATION_NAME,
        "location_type": "test_point",
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "year": YEAR,

        "environment": {
            "annual_rainfall_mm": annual_rainfall,
            "elevation_m": elevation["elevation_m"],
            "soil_ph_0_5cm": soil_ph,
            "soil_ph_status": soil_status,
            "ndvi": None,
            "lai": None,
        },

        "sources": {
            "rainfall": {
                "provider": "CHIRPS",
                "version": "v3.0",
                "method": "raster_cell_at_point",
            },
            "elevation": {
                "provider": "Open Topo Data",
                "dataset": "SRTM 30m",
                "method": "bilinear_interpolation",
            },
            "soil": {
                "provider": "ISRIC SoilGrids",
                "coverage": "phh2o_0-5cm_mean",
                "status": soil_status,
            },
            "satellite": {
                "status": "not_yet_collected",
            },
        },

        "quality_flags": {
            "point_not_plot_average": True,
            "soil_ph_missing": soil_ph is None,
            "satellite_data_missing": True,
            "scientific_review_required": True,
        },

        "review_status": "provisional",

        "created_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),
    }

    # ======================================
    # 5. VALIDATE AND SAVE
    # ======================================

    if len(monthly_rainfall) != 12:
        raise ValueError("Incomplete rainfall series")

    if PROFILE_OUTPUT.exists():
        raise FileExistsError(PROFILE_OUTPUT)

    if MONTHLY_OUTPUT.exists():
        raise FileExistsError(MONTHLY_OUTPUT)

    PROFILE_OUTPUT.write_text(
        json.dumps(profile, indent=2),
        encoding="utf-8",
    )

    pd.DataFrame(monthly_rainfall).to_csv(
        MONTHLY_OUTPUT,
        index=False,
    )

    # ======================================
    # 6. DISPLAY RESULTS
    # ======================================

    print("\n=== COMBINED PROFILE ===")

    print("Location:", LOCATION_NAME)
    print("Rainfall:", annual_rainfall, "mm")
    print("Elevation:", elevation["elevation_m"], "m")
    print("Soil pH:", soil_ph)
    print("NDVI:", None)
    print("LAI:", None)

    print("\n=== FILES SAVED ===")
    print(PROFILE_OUTPUT)
    print(MONTHLY_OUTPUT)

    print("\nSUCCESS: Environmental profile created")
    print("Status: PROVISIONAL")
    print("PostgreSQL database unchanged")


if __name__ == "__main__":
    main()
