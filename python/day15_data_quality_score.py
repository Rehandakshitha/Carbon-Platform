
"""
CARBON PLATFORM - DAY 15
STEP 6: DATA QUALITY SCORING

Provisional internal rubric: 0-100

Factors:
1. Model tier: maximum 20
2. Sensor coverage: maximum 25
3. Measurement freshness: maximum 20
4. Gap filling: maximum 15
5. Approved parameters: maximum 20

IMPORTANT:
- Weights are illustrative.
- A higher tier does not guarantee accuracy.
- Missing evidence receives zero points.
- All examples are synthetic.
- Production quality scores are NOT issued.
- Not an assessment of verified CO2 removal.
"""

import json
import math
from pathlib import Path

from day15_monte_carlo import (
    OUTPUT_DIRECTORY,
    SYNTHETIC
)


TIER_POINTS = {
    "TIER1": 5.0,
    "TIER2": 10.0,
    "TIER3A": 15.0,
    "TIER3B": 20.0
}

MAX_SENSOR_POINTS = 25.0
MAX_FRESHNESS_POINTS = 20.0
MAX_GAP_POINTS = 15.0
MAX_APPROVAL_POINTS = 20.0

OUTPUT_PATH = (
    OUTPUT_DIRECTORY
    / "day15_data_quality_score.json"
)


# ==========================================
# 1. VALIDATE OPTIONAL FRACTIONS
# ==========================================

def validate_fraction(value, name):

    # Missing information is not
    # silently treated as measured data.
    if value is None:
        return None

    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
    ):
        raise ValueError(
            f"{name} must be numeric or None"
        )

    value = float(value)

    if not math.isfinite(value):
        raise ValueError(
            f"{name} must be finite"
        )

    if not 0.0 <= value <= 1.0:
        raise ValueError(
            f"{name} must be between 0 and 1"
        )

    return value


# ==========================================
# 2. MEASUREMENT FRESHNESS POINTS
# ==========================================

def calculate_freshness_points(age_days):

    if age_days is None:
        return 0.0

    if (
        isinstance(age_days, bool)
        or not isinstance(age_days, int)
        or age_days < 0
    ):
        raise ValueError(
            "Measurement age must be "
            "a nonnegative integer or None"
        )

    # Illustrative age thresholds.
    if age_days <= 30:
        return 20.0

    if age_days <= 365:
        return 15.0

    if age_days <= 1095:
        return 8.0

    return 0.0


# ==========================================
# 3. CALCULATE QUALITY SCORE
# ==========================================

def calculate_data_quality_score(
    *,
    model_tier,
    sensor_coverage_fraction,
    measurement_age_days,
    gapfilled_fraction,
    approved_parameter_fraction,
    provenance
):

    if provenance != SYNTHETIC:
        raise ValueError(
            "Only synthetic test metadata "
            "is supported in this prototype"
        )

    if model_tier not in TIER_POINTS:
        raise ValueError(
            "Invalid model tier"
        )

    sensor = validate_fraction(
        sensor_coverage_fraction,
        "Sensor coverage"
    )

    gapfilled = validate_fraction(
        gapfilled_fraction,
        "Gap-filled fraction"
    )

    approved = validate_fraction(
        approved_parameter_fraction,
        "Approved parameter fraction"
    )

    freshness_points = (
        calculate_freshness_points(
            measurement_age_days
        )
    )

    tier_points = TIER_POINTS[model_tier]

    # None means unknown evidence,
    # and receives no points.
    sensor_points = (
        MAX_SENSOR_POINTS * sensor
        if sensor is not None
        else 0.0
    )

    gap_points = (
        MAX_GAP_POINTS * (1.0 - gapfilled)
        if gapfilled is not None
        else 0.0
    )

    approval_points = (
        MAX_APPROVAL_POINTS * approved
        if approved is not None
        else 0.0
    )

    components = {
        "model_tier": tier_points,
        "sensor_coverage": sensor_points,
        "measurement_freshness": freshness_points,
        "gap_filling": gap_points,
        "parameter_approval": approval_points
    }

    total_score = math.fsum(
        components.values()
    )

    if not 0 <= total_score <= 100:
        raise ValueError(
            "Quality score outside 0-100"
        )

    return {
        "status": "SYNTHETIC_RUBRIC_DEMONSTRATION",
        "model_tier": model_tier,
        "provenance": provenance,
        "inputs": {
            "sensor_coverage_fraction": sensor,
            "measurement_age_days": (
                measurement_age_days
            ),
            "gapfilled_fraction": gapfilled,
            "approved_parameter_fraction": approved
        },
        "score_components": components,
        "demonstration_score_0_100": round(
            total_score, 2
        ),
        "validated_quality_score_0_100": None,
        "rubric_scientifically_approved": False,
        "input_evidence_independently_verified": False,
        "production_use_permitted": False,
        "net_co2_removal_verified": False
    }


# ==========================================
# 4. SAVE RESULTS
# ==========================================

def save_quality_score(result, destination):

    path = Path(destination)

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with path.open(
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            result,
            file,
            indent=2
        )

    return path


# ==========================================
# 5. MAIN
# ==========================================

def main():

    print(
        "=== DAY 15: DATA QUALITY SCORING ==="
    )

    print("\nScientific status: NOT APPROVED")
    print("Rubric: PROVISIONAL")
    print("Input evidence: SYNTHETIC / INCOMPLETE")

    # Our Tier 2 numerical model works,
    # but field-based sensor coverage,
    # measurement freshness and data
    # gap-filling rates are not confirmed.
    #
    # We currently have no approved
    # model-parameter set.
    #
    # None = missing evidence.
    result = calculate_data_quality_score(
        model_tier="TIER2",
        sensor_coverage_fraction=None,
        measurement_age_days=None,
        gapfilled_fraction=None,
        approved_parameter_fraction=0.0,
        provenance=SYNTHETIC
    )

    print("\n=== SCORING BREAKDOWN ===")

    for name, points in result[
        "score_components"
    ].items():

        print(
            f"{name}: {points:.2f} points"
        )

    print("\n=== FINAL DEMONSTRATION ===")

    print(
        "Illustrative score:",
        result["demonstration_score_0_100"],
        "/ 100"
    )

    print(
        "Validated quality score:",
        "NOT AVAILABLE"
    )

    print(
        "Rubric scientifically approved:",
        "NO"
    )

    print(
        "Production use permitted:",
        "NO"
    )

    saved = save_quality_score(
        result,
        OUTPUT_PATH
    )

    print("\nSaved:", saved)

    print(
        "\nSUCCESS: Data quality scoring "
        "demonstration completed"
    )


if __name__ == "__main__":
    main()
