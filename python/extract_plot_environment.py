
from pathlib import Path
from datetime import datetime, timezone
import argparse
import csv
import json
import math
import re

import numpy as np
import rasterio

from rasterio.windows import Window, from_bounds, bounds
from shapely.geometry import shape, box
from shapely.ops import transform as transform_geometry
from pyproj import Transformer

from connectors.srtm_elevation import fetch_srtm_elevation


# ==========================================
# DAY 8 - PLOT ENVIRONMENTAL EXTRACTION
# ==========================================

ROOT = Path(__file__).resolve().parent.parent

PLOTS_DIR = ROOT / "data" / "plots"
RAINFALL_DIR = ROOT / "data" / "raw" / "rainfall"
RAW_SOIL_DIR = ROOT / "data" / "raw" / "soilgrids"
OUTPUT_DIR = ROOT / "data" / "processed"

for folder in (PLOTS_DIR, OUTPUT_DIR):
    folder.mkdir(parents=True, exist_ok=True)

YEAR = 2024

# Synthetic demonstration geometry.
# This is NOT a real farm boundary.
DEMO_LAT = 6.848237
DEMO_LON = 80.028636

DEMO_FILE = PLOTS_DIR / "day8_demo_plot.geojson"


# ==========================================
# 1. PREPARE DEMONSTRATION PLOT
# ==========================================

def create_demo_plot():

    if DEMO_FILE.exists():
        return

    delta = 0.0004

    west = DEMO_LON - delta
    east = DEMO_LON + delta
    south = DEMO_LAT - delta
    north = DEMO_LAT + delta

    feature = {
        "type": "Feature",
        "properties": {
            "plot_id": "DAY8_SYNTHETIC_DEMO",
            "is_synthetic": True,
        },
        "geometry": {
            "type": "Polygon",
            "coordinates": [[
                [west, south],
                [east, south],
                [east, north],
                [west, north],
                [west, south],
            ]],
        },
    }

    DEMO_FILE.write_text(
        json.dumps(feature, indent=2),
        encoding="utf-8",
    )

    print("Created synthetic test plot:", DEMO_FILE)


# ==========================================
# 2. LOAD GEOJSON PLOT
# ==========================================

def load_plot(path):

    payload = json.loads(
        path.read_text(encoding="utf-8")
    )

    crs = payload.get("crs")

    if crs is not None:
        raise ValueError(
            "Use standard WGS84 GeoJSON "
            "without a custom CRS field."
        )

    if payload.get("type") == "FeatureCollection":

        features = payload.get("features", [])

        if len(features) != 1:
            raise ValueError(
                "Provide exactly one plot feature."
            )

        feature = features[0]

    elif payload.get("type") == "Feature":
        feature = payload

    else:
        raise ValueError(
            "Expected a GeoJSON Feature "
            "or FeatureCollection."
        )

    geometry = shape(feature["geometry"])

    if geometry.geom_type not in (
        "Polygon",
        "MultiPolygon",
    ):
        raise ValueError(
            "Plot geometry must be a polygon."
        )

    if geometry.is_empty or not geometry.is_valid:
        raise ValueError(
            "Plot polygon is empty or invalid."
        )

    west, south, east, north = geometry.bounds

    if not (
        -180 <= west < east <= 180
        and -90 <= south < north <= 90
    ):
        raise ValueError(
            "Plot coordinates must be WGS84 "
            "longitude/latitude."
        )

    properties = feature.get("properties") or {}

    plot_id = str(
        properties.get("plot_id", "UNNAMED_PLOT")
    )

    safe_id = re.sub(
        r"[^A-Za-z0-9_-]+", "_", plot_id
    ).strip("_")

    if not safe_id:
        safe_id = "UNNAMED_PLOT"

    return geometry, plot_id, safe_id


# ==========================================
# 3. AREA-WEIGHTED CHIRPS EXTRACTION
# ==========================================

def extract_polygon_rainfall(
    raster_path,
    geometry,
    area_transformer,
    plot_area_m2,
):

    with rasterio.open(raster_path) as src:

        if src.crs is None or src.crs.to_epsg() != 4326:
            raise ValueError(
                "Expected CHIRPS raster in EPSG:4326"
            )

        if src.count != 1:
            raise ValueError(
                "Expected single-band CHIRPS raster"
            )

        window = from_bounds(
            *geometry.bounds,
            transform=src.transform,
        )

        col_start = max(
            0, math.floor(window.col_off) - 1
        )

        row_start = max(
            0, math.floor(window.row_off) - 1
        )

        col_end = min(
            src.width,
            math.ceil(window.col_off + window.width) + 1,
        )

        row_end = min(
            src.height,
            math.ceil(window.row_off + window.height) + 1,
        )

        if (
            row_start >= row_end
            or col_start >= col_end
        ):
            raise ValueError(
                "Plot outside CHIRPS raster coverage"
            )

        cells_to_check = (
            (row_end - row_start)
            * (col_end - col_start)
        )

        if cells_to_check > 100000:
            raise ValueError(
                "Plot raster window is too large "
                "for this prototype."
            )

        weighted_sum = 0.0
        valid_area = 0.0
        valid_cells = 0

        raster_data = src.read(
            1,
            window=Window(
                col_start,
                row_start,
                col_end - col_start,
                row_end - row_start,
            ),
            masked=True,
        )

        for row in range(row_start, row_end):
            for col in range(col_start, col_end):

                pixel_bounds = bounds(
                    Window(col, row, 1, 1),
                    src.transform,
                )

                pixel_polygon = box(*pixel_bounds)

                intersection = geometry.intersection(
                    pixel_polygon
                )

                if intersection.is_empty:
                    continue

                overlap_area = transform_geometry(
                    area_transformer.transform,
                    intersection,
                ).area

                if overlap_area <= 0:
                    continue

                pixel = raster_data[
                    row - row_start,
                    col - col_start,
                ]

                if np.ma.is_masked(pixel):
                    continue

                value = float(pixel)

                # Zero rainfall is valid.
                # Negative and non-finite values
                # are treated as unavailable.
                if (
                    not math.isfinite(value)
                    or value < 0
                ):
                    continue

                weighted_sum += value * overlap_area
                valid_area += overlap_area
                valid_cells += 1

        if valid_area <= 0:
            raise ValueError(
                f"No valid rainfall pixels: {raster_path}"
            )

        rainfall_mm = weighted_sum / valid_area

        coverage_pct = min(
            100.0,
            valid_area / plot_area_m2 * 100,
        )

        return {
            "rainfall_mm": rainfall_mm,
            "coverage_pct": coverage_pct,
            "valid_raster_cells": valid_cells,
        }


# ==========================================
# 4. LOAD EXISTING POINT MEASUREMENTS
# ==========================================

def load_matching_point_data(
    path,
    latitude,
    longitude,
    year=None,
):

    if not path.exists():
        return None

    data = json.loads(
        path.read_text(encoding="utf-8")
    )

    if not isinstance(data, dict):
        return None

    if year is not None and data.get("year") != year:
        return None

    for field, expected in (
        ("latitude", latitude),
        ("longitude", longitude),
    ):

        value = data.get(field)

        if (
            not isinstance(value, (int, float))
            or abs(value - expected) > 0.000001
        ):
            return None

    return data


def get_satellite_value(
    path,
    latitude,
    longitude,
    product,
    value_key,
):

    data = load_matching_point_data(
        path,
        latitude,
        longitude,
        YEAR,
    )

    if data is None:
        return None, "not_available_for_this_point"

    if data.get("product") != product:
        return None, "product_mismatch"

    if data.get("good_quality_observations", 0) < 1:
        return None, "no_accepted_observations"

    value = data.get(value_key)

    if (
        not isinstance(value, (int, float))
        or not math.isfinite(value)
    ):
        return None, "invalid_or_missing_value"

    return float(value), "matching_point_proxy"


# ==========================================
# 5. BUILD PLOT ENVIRONMENTAL PROFILE
# ==========================================

def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--plot",
        type=Path,
        default=None,
        help="Path to one WGS84 GeoJSON plot.",
    )

    args = parser.parse_args()

    print("=== DAY 8: PLOT EXTRACTION ===")

    if args.plot is None:
        create_demo_plot()
        plot_path = DEMO_FILE
    else:
        plot_path = args.plot

    if not plot_path.exists():
        raise FileNotFoundError(plot_path)

    geometry, plot_id, safe_id = load_plot(
        plot_path
    )

    # EPSG:6933 is a global equal-area CRS.
    area_transformer = Transformer.from_crs(
        "EPSG:4326",
        "EPSG:6933",
        always_xy=True,
    )

    plot_area_m2 = transform_geometry(
        area_transformer.transform,
        geometry,
    ).area

    if plot_area_m2 <= 0:
        raise ValueError("Invalid plot area")

    # A point guaranteed to lie inside
    # the plot geometry.
    point = geometry.representative_point()

    latitude = round(point.y, 6)
    longitude = round(point.x, 6)

    print("Plot:", plot_id)
    print("Plot area:", round(plot_area_m2, 2), "m²")
    print("Sample latitude:", latitude)
    print("Sample longitude:", longitude)

    # --------------------------------------
    # CHIRPS POLYGON RAINFALL
    # --------------------------------------

    print("\n=== CHIRPS PLOT RAINFALL ===")

    monthly = []

    for month in range(1, 13):

        raster_path = (
            RAINFALL_DIR
            / f"chirps-v3.0.{YEAR}.{month:02d}.tif"
        )

        if not raster_path.exists():
            raise FileNotFoundError(raster_path)

        result = extract_polygon_rainfall(
            raster_path,
            geometry,
            area_transformer,
            plot_area_m2,
        )

        monthly.append({
            "year_month": f"{YEAR}-{month:02d}",
            "rainfall_mm": round(
                result["rainfall_mm"], 3
            ),
            "coverage_pct": round(
                result["coverage_pct"], 3
            ),
            "valid_raster_cells": (
                result["valid_raster_cells"]
            ),
        })

        print(
            f"{YEAR}-{month:02d}: "
            f"{result['rainfall_mm']:.2f} mm "
            f"({result['valid_raster_cells']} cells)"
        )

    annual_rainfall = round(
        sum(row["rainfall_mm"] for row in monthly),
        2,
    )

    minimum_coverage = min(
        row["coverage_pct"] for row in monthly
    )

    # --------------------------------------
    # SRTM POINT ELEVATION
    # --------------------------------------

    print("\n=== SRTM POINT ELEVATION ===")

    elevation_result = fetch_srtm_elevation(
        latitude=latitude,
        longitude=longitude,
    )

    elevation_m = elevation_result["elevation_m"]

    print("Elevation:", elevation_m, "m")

    # --------------------------------------
    # SOILGRIDS POINT DATA
    # --------------------------------------

    soil_path = (
        RAW_SOIL_DIR
        / "colombo_soil_ph_metadata.json"
    )

    soil_data = load_matching_point_data(
        soil_path,
        latitude,
        longitude,
    )

    soil_ph = None
    soil_status = "not_extracted_for_this_point"

    if soil_data is not None:
        candidate = soil_data.get("soil_ph")

        if (
            isinstance(candidate, (int, float))
            and math.isfinite(candidate)
            and 0 < candidate <= 14
        ):
            soil_ph = float(candidate)

        soil_status = soil_data.get(
            "review_status",
            "unknown",
        )

    # --------------------------------------
    # PREVIOUS SATELLITE POINT DATA
    # --------------------------------------

    ndvi, ndvi_status = get_satellite_value(
        OUTPUT_DIR / "day8_modis_ndvi_summary_2024.json",
        latitude,
        longitude,
        "MOD13Q1",
        "mean_good_quality_ndvi",
    )

    lai, lai_status = get_satellite_value(
        OUTPUT_DIR / "day8_modis_lai_summary_2024.json",
        latitude,
        longitude,
        "MOD15A2H",
        "mean_good_quality_lai",
    )

    # --------------------------------------
    # SAVE PROFILE
    # --------------------------------------

    profile = {
        "plot_id": plot_id,
        "plot_geojson": str(plot_path),
        "plot_area_m2": round(plot_area_m2, 2),
        "year": YEAR,
        "representative_point": {
            "latitude": latitude,
            "longitude": longitude,
        },
        "environment": {
            "annual_rainfall_mm": annual_rainfall,
            "srtm_point_elevation_m": elevation_m,
            "soil_ph_0_5cm_point": soil_ph,
            "ndvi_point_proxy": ndvi,
            "lai_point_proxy": lai,
        },
        "source_status": {
            "rainfall": (
                "area_weighted_polygon_raster_extraction"
            ),
            "elevation": (
                "point_proxy_not_plot_average"
            ),
            "soil": soil_status,
            "ndvi": ndvi_status,
            "lai": lai_status,
        },
        "quality_flags": {
            "rainfall_coverage_below_99_pct": (
                minimum_coverage < 99
            ),
            "rainfall_coarse_resolution": True,
            "elevation_not_plot_average": True,
            "soil_missing": soil_ph is None,
            "satellite_not_plot_average": True,
            "scientific_review_required": True,
        },
        "limitations": (
            "CHIRPS is a coarse gridded product. "
            "Rainfall is weighted by plot-pixel overlap. "
            "SRTM elevation is sampled at one point. "
            "Soil and satellite values are used only "
            "when existing point data match that point. "
            "No true plot-wide soil or vegetation "
            "aggregation has been implemented."
        ),
        "review_status": "provisional",
        "created_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),
    }

    json_output = (
        OUTPUT_DIR
        / f"day8_plot_{safe_id}_environment.json"
    )

    csv_output = (
        OUTPUT_DIR
        / f"day8_plot_{safe_id}_rainfall.csv"
    )

    json_output.write_text(
        json.dumps(profile, indent=2),
        encoding="utf-8",
    )

    with csv_output.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(monthly[0].keys()),
        )

        writer.writeheader()
        writer.writerows(monthly)

    print("\n=== PLOT ENVIRONMENTAL PROFILE ===")

    print("Annual rainfall:", annual_rainfall, "mm")
    print("Minimum rainfall coverage:", minimum_coverage, "%")
    print("Point elevation:", elevation_m, "m")
    print("Point soil pH:", soil_ph)
    print("NDVI point proxy:", ndvi)
    print("LAI point proxy:", lai)

    print("\nJSON saved:", json_output)
    print("CSV saved:", csv_output)

    print("\nSUCCESS: Plot extraction prototype completed")
    print("Review status: PROVISIONAL")
    print("Full plot-wide extraction: NOT YET COMPLETE")
    print("PostgreSQL database unchanged")


if __name__ == "__main__":
    main()
