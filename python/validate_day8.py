
from pathlib import Path
from datetime import datetime, timezone
import csv
import json
import math
from statistics import mean


# ==========================================
# DAY 8 - FINAL DATA VALIDATION
# ==========================================

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "processed"
DOCS = ROOT / "docs"

DOCS.mkdir(parents=True, exist_ok=True)

PROFILE_FILE = (
    DATA / "day8_colombo_environment_profile_v2_satellite.json"
)

RAINFALL_FILE = (
    DATA / "day8_colombo_rainfall_profile.csv"
)

NDVI_FILE = (
    DATA / "day8_modis_ndvi_colombo_2024.csv"
)

NDVI_SUMMARY_FILE = (
    DATA / "day8_modis_ndvi_summary_2024.json"
)

LAI_FILE = (
    DATA / "day8_modis_lai_colombo_2024.csv"
)

LAI_SUMMARY_FILE = (
    DATA / "day8_modis_lai_summary_2024.json"
)

REPORT_FILE = (
    DOCS / "day8_environmental_connectors_handover.md"
)


def load_json(path):
    if not path.exists():
        raise FileNotFoundError(path)

    return json.loads(
        path.read_text(encoding="utf-8")
    )


def load_csv(path):
    if not path.exists():
        raise FileNotFoundError(path)

    with path.open(
        "r", newline="", encoding="utf-8"
    ) as file:
        return list(csv.DictReader(file))


def check_close(actual, expected, name, tolerance=0.00011):
    if not math.isclose(
        float(actual),
        float(expected),
        rel_tol=0,
        abs_tol=tolerance,
    ):
        raise ValueError(
            f"{name} mismatch: {actual} vs {expected}"
        )

    print(f"PASS: {name}")


def validate_satellite(
    rows,
    summary,
    product,
    value_column,
    summary_column,
    quality_column,
):
    if summary["product"] != product:
        raise ValueError("Wrong satellite product")

    if len(rows) != summary["observations"]:
        raise ValueError(
            f"{product}: observation count mismatch"
        )

    dates = [row["calendar_date"] for row in rows]

    if len(set(dates)) != len(dates):
        raise ValueError(
            f"{product}: duplicate observation dates"
        )

    if any(not date.startswith("2024-") for date in dates):
        raise ValueError(
            f"{product}: unexpected observation year"
        )

    good_rows = [
        row for row in rows
        if row[quality_column] == "GOOD"
    ]

    if len(good_rows) != summary["good_quality_observations"]:
        raise ValueError(
            f"{product}: quality count mismatch"
        )

    values = []

    for row in rows:
        value_text = row[value_column]

        if row[quality_column] == "GOOD":
            if value_text == "":
                raise ValueError(
                    f"{product}: missing accepted value"
                )

            value = float(value_text)

            if not math.isfinite(value):
                raise ValueError(
                    f"{product}: non-finite value"
                )

            values.append(value)

        elif value_text != "":
            raise ValueError(
                f"{product}: excluded observation "
                "contains an accepted value"
            )

    if not values:
        raise ValueError(
            f"{product}: no good-quality observations"
        )

    calculated_mean = mean(values)

    check_close(
        calculated_mean,
        summary[summary_column],
        f"{product} mean",
    )

    print(
        f"PASS: {product} observations "
        f"({len(values)}/{len(rows)} good)"
    )

    return calculated_mean, len(values), len(rows)


def main():
    print("=== DAY 8: FINAL VALIDATION ===")

    profile = load_json(PROFILE_FILE)
    rainfall = load_csv(RAINFALL_FILE)

    ndvi_rows = load_csv(NDVI_FILE)
    ndvi_summary = load_json(NDVI_SUMMARY_FILE)

    lai_rows = load_csv(LAI_FILE)
    lai_summary = load_json(LAI_SUMMARY_FILE)

    environment = profile["environment"]
    flags = profile["quality_flags"]

    # --------------------------------------
    # 1. RAINFALL VALIDATION
    # --------------------------------------

    print("\n=== RAINFALL ===")

    months = [row["year_month"] for row in rainfall]

    expected_months = [
        f"2024{month:02d}"
        for month in range(1, 13)
    ]

    if sorted(months) != expected_months:
        raise ValueError(
            "Rainfall months are missing or duplicated"
        )

    rainfall_values = [
        float(row["rainfall_mm"])
        for row in rainfall
    ]

    if any(
        not math.isfinite(value) or value < 0
        for value in rainfall_values
    ):
        raise ValueError("Invalid rainfall measurement")

    annual_rainfall = sum(rainfall_values)

    check_close(
        annual_rainfall,
        environment["annual_rainfall_mm"],
        "Annual rainfall",
        tolerance=0.03,
    )

    print("PASS: All 12 rainfall months present")

    # --------------------------------------
    # 2. SATELLITE VALIDATION
    # --------------------------------------

    print("\n=== SATELLITE DATA ===")

    ndvi_mean, ndvi_good, ndvi_total = (
        validate_satellite(
            ndvi_rows,
            ndvi_summary,
            "MOD13Q1",
            "ndvi_good_quality",
            "mean_good_quality_ndvi",
            "quality_label",
        )
    )

    lai_mean, lai_good, lai_total = (
        validate_satellite(
            lai_rows,
            lai_summary,
            "MOD15A2H",
            "lai_good_quality",
            "mean_good_quality_lai",
            "quality_status",
        )
    )

    check_close(
        ndvi_mean,
        environment["ndvi"],
        "Integrated NDVI",
    )

    check_close(
        lai_mean,
        environment["lai"],
        "Integrated LAI",
    )

    # --------------------------------------
    # 3. PROFILE QUALITY FLAGS
    # --------------------------------------

    print("\n=== QUALITY FLAGS ===")

    if profile["location_type"] != "test_point":
        raise ValueError(
            "Location must remain classified as a test point"
        )

    if profile["year"] != 2024:
        raise ValueError("Wrong profile year")

    for summary in (ndvi_summary, lai_summary):
        if (
            abs(summary["latitude"] - profile["latitude"]) > 0.000001
            or abs(summary["longitude"] - profile["longitude"]) > 0.000001
        ):
            raise ValueError(
                "Satellite coordinate mismatch"
            )

    if environment["soil_ph_0_5cm"] is not None:
        raise ValueError(
            "Colombo soil pH should remain unavailable"
        )

    required_flags = {
        "point_not_plot_average": True,
        "soil_ph_missing": True,
        "satellite_data_missing": False,
        "satellite_resolution_mismatch": True,
        "scientific_review_required": True,
    }

    for name, expected in required_flags.items():
        if flags.get(name) is not expected:
            raise ValueError(
                f"Unexpected quality flag: {name}"
            )

    if profile["review_status"] != "provisional":
        raise ValueError(
            "Profile must remain provisional"
        )

    print("PASS: Location and year")
    print("PASS: Missing soil data preserved")
    print("PASS: Scientific quality flags")
    print("PASS: Provisional review status")

    # --------------------------------------
    # 4. GENERATE HANDOVER DOCUMENT
    # --------------------------------------

    report = f"""# Day 8 — Environmental Connectors Handover

Generated: {datetime.now(timezone.utc).isoformat()}

## Project
Carbon Platform — District-Level Tree CO₂ Absorption Model

## Test Location
- Name: {profile['location_name']}
- Latitude: {profile['latitude']}
- Longitude: {profile['longitude']}
- Year: 2024
- Geometry: Single test point, not an actual farm plot

## Extracted Environmental Data

| Variable | Result | Source |
|---|---:|---|
| Annual precipitation | {annual_rainfall:.2f} mm | CHIRPS v3 |
| Point elevation | {environment['elevation_m']} m | SRTM via Open Topo Data |
| Soil pH (0–5 cm) | Unavailable | SoilGrids WCS |
| Accepted NDVI mean | {ndvi_mean:.4f} | MOD13Q1 |
| Accepted LAI mean | {lai_mean:.4f} | MOD15A2H |

## Satellite Quality Checks

- NDVI: {ndvi_good}/{ndvi_total} observations accepted.
- LAI: {lai_good}/{lai_total} observations accepted.
- NDVI uses approximately 250 m pixels.
- LAI uses approximately 500 m pixels.
- Reported means are based on accepted observations only.
- These are not time-weighted annual means.

## Connector Status

- SoilGrids WCS connection: Tested.
- SoilGrids pH extraction: Tested; exact test point unavailable.
- CHIRPS raster extraction: Tested, 12 monthly rasters.
- SRTM elevation API: Tested, including caching.
- MODIS NDVI fallback: Tested.
- MODIS LAI fallback: Tested.
- Point-based environmental integration: Tested.

## Validation

- Monthly rainfall data consistency: PASS.
- NDVI CSV and summary consistency: PASS.
- LAI CSV and summary consistency: PASS.
- Satellite and profile coordinate consistency: PASS.
- Missing-data preservation: PASS.
- Quality-flag validation: PASS.

## Important Limitations

1. This is a point-based prototype, not plot-wide extraction.
2. No real farm or plot polygon has been supplied or tested.
3. SoilGrids pH at the requested coordinate is unavailable.
4. NDVI and LAI come from different MODIS pixel footprints.
5. Satellite quality filtering reduces the temporal sample.
6. Soil estimates and remote-sensing measurements require scientific review.
7. SoilGrids numeric properties beyond pH have not been extracted.
8. A true local DEM raster has not been processed for slope or aspect.
9. No 48-hour unattended Day 8 connector test has been performed.
10. PostgreSQL has not been modified.

## Remaining Work

- Build a reusable GeoJSON polygon-based plot extraction script.
- Test with a real farm/plot boundary.
- Define plot-wide versus point-proxy spatial aggregation.
- Implement or document missing SoilGrids numeric properties.
- Perform mentor review and appropriate operational testing.

## Final Status

POINT-BASED CONNECTORS: VALIDATED LOCALLY

PLOT-LEVEL EXTRACTION: NOT YET COMPLETE

SCIENTIFIC REVIEW: REQUIRED

All results remain PROVISIONAL.
"""

    REPORT_FILE.write_text(
        report,
        encoding="utf-8",
    )

    print("\n=== HANDOVER REPORT ===")
    print("Saved:", REPORT_FILE)

    print("\nSUCCESS: DAY 8 POINT PROFILE VALIDATED")
    print("Plot-level extraction: STILL PENDING")
    print("PostgreSQL database unchanged")


if __name__ == "__main__":
    main()
