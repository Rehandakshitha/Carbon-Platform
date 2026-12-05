
"""
CARBON PLATFORM - DAY 12
STEP 2: ENVIRONMENTAL MODIFIERS

Purpose:
Combine environmental growth multipliers.

GROWTH MODIFIER =
light * temperature * water * soil * stress

SCIENTIFIC STATUS:
- Demonstration only
- No calibrated species coefficients
- No production estimates
- No automatic conversion from climate data
- No net CO2 removal calculated

Each individual factor must be between
0 and 1.2, as provisionally proposed
in the Day 5 model design.
"""

import math


REQUIRED_FACTORS = (
    "light",
    "temperature",
    "water",
    "soil",
    "stress"
)


# ==========================================
# 1. VALIDATE ONE FACTOR
# ==========================================

def validate_modifier(value, name):

    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
    ):
        raise ValueError(
            f"{name} must be a number"
        )

    value = float(value)

    if not math.isfinite(value):
        raise ValueError(
            f"{name} must be finite"
        )

    if value < 0 or value > 1.2:
        raise ValueError(
            f"{name} must be between 0 and 1.2"
        )

    return value


# ==========================================
# 2. COMBINE ENVIRONMENTAL FACTORS
# ==========================================

def calculate_environmental_modifier(
    *,
    factors,
    provenance
):

    # Only synthetic tests are supported
    # until real calibration is approved.
    if provenance != "SYNTHETIC_TEST_ONLY":
        raise ValueError(
            "Only synthetic demonstration "
            "factors are supported"
        )

    if not isinstance(factors, dict):
        raise ValueError(
            "Factors must be a dictionary"
        )

    missing = [
        name for name in REQUIRED_FACTORS
        if name not in factors
    ]

    extra = [
        name for name in factors
        if name not in REQUIRED_FACTORS
    ]

    if missing or extra:
        raise ValueError(
            f"Invalid factor fields. "
            f"Missing: {missing}, Extra: {extra}"
        )

    validated = {}
    combined = 1.0

    for name in REQUIRED_FACTORS:

        value = validate_modifier(
            factors[name], name
        )

        validated[name] = value
        combined *= value

    if not math.isfinite(combined):
        raise ValueError(
            "Combined modifier is not finite"
        )

    # Important: Do not silently cap the
    # combined factor. The 0-1.2 proposed
    # range applies to each component.
    return {
        "status": "SYNTHETIC_DEMONSTRATION",
        "factors": validated,
        "combined_modifier": combined,
        "provenance": provenance,
        "calibrated": False,
        "scientifically_approved": False,
        "net_removal_calculated": False
    }


# ==========================================
# 3. DEMONSTRATION
# ==========================================

def main():

    print(
        "=== DAY 12: ENVIRONMENTAL MODIFIERS ==="
    )

    print("\nScientific status: NOT APPROVED")
    print("Input factors: SYNTHETIC")

    factors = {
        "light": 0.95,
        "temperature": 1.00,
        "water": 0.85,
        "soil": 0.90,
        "stress": 0.90
    }

    result = calculate_environmental_modifier(
        factors=factors,
        provenance="SYNTHETIC_TEST_ONLY"
    )

    print("\n=== INPUT FACTORS ===")

    for name, value in result["factors"].items():
        print(f"{name}: {value:.2f}")

    print("\n=== CALCULATION RESULT ===")

    combined = result["combined_modifier"]

    print(
        "Combined modifier:",
        round(combined, 6)
    )

    print(
        "Percentage of baseline growth:",
        round(combined * 100, 2),
        "%"
    )

    print(
        "\nCalibration: NOT COMPLETED"
    )

    print(
        "Annual net CO2 removal: NOT CALCULATED"
    )

    print(
        "\nSUCCESS: Environmental modifier "
        "demonstration completed"
    )


if __name__ == "__main__":
    main()
