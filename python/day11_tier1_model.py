
"""
CARBON PLATFORM - DAY 11
STEP 6: TIER 1 LITERATURE-FACTOR MODEL

Tier 1 calculates an annual estimate using
a species/age-class factor multiplied by
the number of trees.

IMPORTANT:
- Real literature factors are not approved.
- No default factor is invented.
- Production estimates are blocked unless
  required information is provided and
  marked approved.
- Synthetic demonstration factors must
  never be treated as scientific evidence.
"""

import math


def validate_factor(value, name):

    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
    ):
        raise ValueError(
            f"{name} must be numeric"
        )

    value = float(value)

    if not math.isfinite(value):
        raise ValueError(
            f"{name} must be finite"
        )

    if value < 0:
        raise ValueError(
            f"{name} cannot be negative"
        )

    return value


def calculate_tier1_estimate(
    *,
    species_name,
    age_class,
    tree_count,
    lower_factor=None,
    median_factor=None,
    upper_factor=None,
    factor_source=None,
    review_status="candidate",
    mode="production"
):

    if not isinstance(species_name, str) or not species_name.strip():
        raise ValueError("Species name is required")

    if not isinstance(age_class, str) or not age_class.strip():
        raise ValueError("Age class is required")

    if (
        isinstance(tree_count, bool)
        or not isinstance(tree_count, int)
        or tree_count < 0
    ):
        raise ValueError(
            "Tree count must be a nonnegative integer"
        )

    if mode not in (
        "production",
        "synthetic_demo"
    ):
        raise ValueError("Invalid calculation mode")

    if review_status not in (
        "candidate",
        "approved",
        "rejected"
    ):
        raise ValueError("Invalid review status")

    def blocked(reason):
        return {
            "status": "BLOCKED",
            "reason": reason,
            "tier": 1,
            "net_removal_calculated": False
        }

    # Never use unapproved factors
    # in production calculations.
    if (
        mode == "production"
        and review_status != "approved"
    ):
        return blocked(
            "Approved literature factor unavailable"
        )

    if any(
        value is None
        for value in (
            lower_factor,
            median_factor,
            upper_factor
        )
    ):
        return blocked(
            "Missing annual factor or factor range"
        )

    if (
        not isinstance(factor_source, str)
        or not factor_source.strip()
    ):
        return blocked(
            "Factor provenance is required"
        )

    if mode == "production" and (
        factor_source == "SYNTHETIC_TEST_ONLY"
    ):
        return blocked(
            "Synthetic factors cannot be "
            "used in production"
        )

    if mode == "synthetic_demo" and (
        factor_source != "SYNTHETIC_TEST_ONLY"
    ):
        raise ValueError(
            "Synthetic demonstration requires "
            "SYNTHETIC_TEST_ONLY provenance"
        )

    lower = validate_factor(
        lower_factor, "Lower factor"
    )

    median = validate_factor(
        median_factor, "Median factor"
    )

    upper = validate_factor(
        upper_factor, "Upper factor"
    )

    if not (
        lower <= median <= upper
    ):
        raise ValueError(
            "Factors must satisfy "
            "lower <= median <= upper"
        )

    return {
        "status": (
            "SYNTHETIC_DEMONSTRATION"
            if mode == "synthetic_demo"
            else "PROVISIONAL_ESTIMATE"
        ),
        "tier": 1,
        "species_name": species_name,
        "age_class": age_class,
        "tree_count": tree_count,
        "lower_kg_co2_per_year": (
            lower * tree_count
        ),
        "median_kg_co2_per_year": (
            median * tree_count
        ),
        "upper_kg_co2_per_year": (
            upper * tree_count
        ),
        "factor_source": factor_source,
        "review_status": review_status,
        "statistical_interval_validated": False,
        "net_removal_calculated": False
    }


def main():

    print("=== DAY 11: TIER 1 MODEL ===")

    print("\nTEST 1: Production without approval")

    blocked = calculate_tier1_estimate(
        species_name="Mango",
        age_class="10-15 years",
        tree_count=20
    )

    print("Status:", blocked["status"])
    print("Reason:", blocked["reason"])

    print("\nTEST 2: Synthetic demonstration")

    # These three factors are fictional.
    # They are NOT sourced from literature.
    result = calculate_tier1_estimate(
        species_name="Mango",
        age_class="10-15 years",
        tree_count=20,
        lower_factor=10.0,
        median_factor=15.0,
        upper_factor=20.0,
        factor_source="SYNTHETIC_TEST_ONLY",
        review_status="candidate",
        mode="synthetic_demo"
    )

    print("Status:", result["status"])
    print("Trees:", result["tree_count"])

    print("\n=== ILLUSTRATIVE FACTOR RANGE ===")

    print(
        "Lower:",
        result["lower_kg_co2_per_year"],
        "kg CO2/year"
    )

    print(
        "Central:",
        result["median_kg_co2_per_year"],
        "kg CO2/year"
    )

    print(
        "Upper:",
        result["upper_kg_co2_per_year"],
        "kg CO2/year"
    )

    print("\nScientific approval: PENDING")
    print("Net CO2 removal: NOT VERIFIED")

    print(
        "\nSUCCESS: Tier 1 logic "
        "demonstration completed"
    )


if __name__ == "__main__":
    main()
