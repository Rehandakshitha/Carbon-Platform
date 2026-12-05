
from pathlib import Path
from datetime import datetime, timezone
import json
import math


# ==========================================
# DAY 8 - FINAL ENVIRONMENTAL INTEGRATION
# ==========================================

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "processed"

BASE_PROFILE = (
    DATA / "day8_colombo_environment_profile.json"
)

NDVI_SUMMARY = (
    DATA / "day8_modis_ndvi_summary_2024.json"
)

LAI_SUMMARY = (
    DATA / "day8_modis_lai_summary_2024.json"
)

OUTPUT = (
    DATA
    / "day8_colombo_environment_profile_v2_satellite.json"
)


def load_json(path):
    if not path.exists():
        raise FileNotFoundError(
            f"Required file not found: {path}"
        )

    with path.open("r", encoding="utf-8") as file:
        value = json.load(file)

    if not isinstance(value, dict):
        raise ValueError(f"Invalid JSON object: {path}")

    return value


def validate_satellite(summary, product, value_key):

    if summary.get("product") != product:
        raise ValueError(
            f"Unexpected satellite product: {product}"
        )

    if summary.get("year") != 2024:
        raise ValueError("Satellite year mismatch")

    if summary.get("review_status") != "provisional":
        raise ValueError("Unexpected review status")

    observations = summary.get("observations")
    good = summary.get("good_quality_observations")

    if (
        not isinstance(observations, int)
        or not isinstance(good, int)
        or good < 1
        or good > observations
    ):
        raise ValueError(
            f"Invalid observation counts: {product}"
        )

    value = summary.get(value_key)

    if (
        not isinstance(value, (int, float))
        or isinstance(value, bool)
        or not math.isfinite(value)
    ):
        raise ValueError(
            f"Invalid satellite value: {product}"
        )

    if product == "MOD13Q1" and not -1 <= value <= 1:
        raise ValueError("NDVI outside expected range")

    if product == "MOD15A2H" and not 0 <= value <= 10:
        raise ValueError("LAI outside expected range")

    return float(value), observations, good


def validate_location(profile, satellite):

    for field in ("latitude", "longitude"):

        a = profile.get(field)
        b = satellite.get(field)

        if not isinstance(a, (int, float)):
            raise ValueError(f"Invalid profile {field}")

        if not isinstance(b, (int, float)):
            raise ValueError(f"Invalid satellite {field}")

        if abs(a - b) > 0.000001:
            raise ValueError(
                f"Location mismatch for {field}"
            )

    if profile.get("year") != satellite.get("year"):
        raise ValueError("Year mismatch")


def main():

    print("=== DAY 8: FINAL PROFILE INTEGRATION ===")

    profile = load_json(BASE_PROFILE)
    ndvi = load_json(NDVI_SUMMARY)
    lai = load_json(LAI_SUMMARY)

    validate_location(profile, ndvi)
    validate_location(profile, lai)

    ndvi_value, ndvi_total, ndvi_good = (
        validate_satellite(
            ndvi,
            "MOD13Q1",
            "mean_good_quality_ndvi",
        )
    )

    lai_value, lai_total, lai_good = (
        validate_satellite(
            lai,
            "MOD15A2H",
            "mean_good_quality_lai",
        )
    )

    # --------------------------------------
    # UPDATE THE ENVIRONMENTAL PROFILE
    # --------------------------------------

    environment = profile["environment"]

    environment["ndvi"] = ndvi_value
    environment["lai"] = lai_value

    environment["ndvi_good_observations"] = ndvi_good
    environment["lai_good_observations"] = lai_good

    profile["sources"]["satellite"] = {
        "ndvi": {
            "provider": "NASA ORNL DAAC",
            "product": "MOD13Q1",
            "resolution_m_approx": 250,
            "composite_days": 16,
            "total_observations": ndvi_total,
            "good_observations": ndvi_good,
            "aggregation": (
                "Mean of accepted observations"
            ),
        },
        "lai": {
            "provider": "NASA ORNL DAAC",
            "product": "MOD15A2H",
            "resolution_m_approx": 500,
            "composite_days": 8,
            "total_observations": lai_total,
            "good_observations": lai_good,
            "aggregation": (
                "Mean of accepted observations"
            ),
        },
    }

    # --------------------------------------
    # PRESERVE SCIENTIFIC QUALITY FLAGS
    # --------------------------------------

    flags = profile["quality_flags"]

    flags["satellite_data_missing"] = False
    flags["soil_ph_missing"] = (
        environment.get("soil_ph_0_5cm") is None
    )
    flags["point_not_plot_average"] = True
    flags["satellite_resolution_mismatch"] = True
    flags["limited_quality_observations"] = True
    flags["scientific_review_required"] = True

    profile["profile_version"] = "v2_satellite"

    profile["review_status"] = "provisional"

    profile["satellite_limitations"] = (
        "NDVI and LAI represent different MODIS "
        "pixel footprints and temporal composites. "
        "Both are arithmetic means of accepted "
        "observations, not complete annual means "
        "or plot-wide measurements."
    )

    profile["updated_at_utc"] = datetime.now(
        timezone.utc
    ).isoformat()

    # --------------------------------------
    # SAVE NEW PROFILE
    # --------------------------------------

    if OUTPUT.exists():
        raise FileExistsError(
            f"Final profile already exists: {OUTPUT}"
        )

    OUTPUT.write_text(
        json.dumps(profile, indent=2),
        encoding="utf-8",
    )

    # --------------------------------------
    # DISPLAY FINAL RESULTS
    # --------------------------------------

    print("\n=== COMBINED ENVIRONMENTAL PROFILE ===")

    print("Location:", profile["location_name"])

    print(
        "Annual rainfall:",
        environment["annual_rainfall_mm"],
        "mm",
    )

    print(
        "Elevation:",
        environment["elevation_m"],
        "m",
    )

    print(
        "Soil pH:",
        environment["soil_ph_0_5cm"]
    )

    print(
        f"NDVI: {ndvi_value} "
        f"({ndvi_good}/{ndvi_total} good)"
    )

    print(
        f"LAI: {lai_value} "
        f"({lai_good}/{lai_total} good)"
    )

    print("\nQuality flags:", flags)

    print("\n=== OUTPUT ===")
    print(OUTPUT)

    print("\nSUCCESS: Final test-point profile created")
    print("Review status: PROVISIONAL")
    print("Plot-level validation: STILL REQUIRED")
    print("PostgreSQL database unchanged")


if __name__ == "__main__":
    main()
