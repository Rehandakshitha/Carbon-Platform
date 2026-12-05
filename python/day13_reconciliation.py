
"""
CARBON PLATFORM - DAY 13
STEP 5: TIER 2 vs TIER 3a RECONCILIATION

Purpose:
Compare estimates only when the
underlying quantities are compatible.

IMPORTANT:
- Synthetic demonstration only
- Scientific calibration is pending
- 30% review threshold is provisional
- Never compare NPP allocation directly
  with retained biomass stock change
- No net CO2 removal calculated
"""

import math

from day12_site_adjusted_growth import (
    calculate_site_adjusted_growth
)

from day13_lue_gpp import (
    calculate_lue_gpp
)

from day13_npp_model import (
    calculate_npp_from_gpp
)

from day13_biomass_allocation import (
    calculate_npp_allocation
)


SYNTHETIC = "SYNTHETIC_TEST_ONLY"

SUPPORTED_METRIC = (
    "annual_retained_living_biomass_stock_change"
)

SUPPORTED_POOL = (
    "living_above_belowground_biomass"
)

SUPPORTED_UNIT = "kg CO2/year"

REQUIRED_FIELDS = (
    "value",
    "quantity",
    "pool",
    "unit",
    "entity_id",
    "period_id",
    "provenance"
)


# ==========================================
# 1. INPUT VALIDATION
# ==========================================

def validate_record(record, label):

    if not isinstance(record, dict):
        raise ValueError(
            f"{label} must be a dictionary"
        )

    missing = [
        field for field in REQUIRED_FIELDS
        if field not in record
    ]

    if missing:
        raise ValueError(
            f"{label} missing fields: {missing}"
        )

    value = record["value"]

    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
    ):
        raise ValueError(
            f"{label} value must be finite"
        )

    for field in REQUIRED_FIELDS:

        if field == "value":
            continue

        item = record[field]

        if (
            not isinstance(item, str)
            or not item.strip()
        ):
            raise ValueError(
                f"{label} invalid {field}"
            )

    if record["provenance"] != SYNTHETIC:
        raise ValueError(
            "Only synthetic examples supported"
        )


# ==========================================
# 2. RECONCILIATION CHECK
# ==========================================

def reconcile_tiers(
    tier2,
    tier3,
    review_threshold_percent=30.0
):

    validate_record(tier2, "Tier 2")
    validate_record(tier3, "Tier 3a")

    threshold = review_threshold_percent

    if (
        isinstance(threshold, bool)
        or not isinstance(threshold, (int, float))
        or not math.isfinite(threshold)
        or not 0 < threshold <= 100
    ):
        raise ValueError(
            "Review threshold must be "
            "between 0 and 100"
        )

    issues = []

    # Verify that both records refer to
    # the same quantity and context.
    comparable_fields = (
        "quantity",
        "pool",
        "unit",
        "entity_id",
        "period_id"
    )

    for field in comparable_fields:

        if tier2[field] != tier3[field]:
            issues.append(
                f"{field} does not match"
            )

    # Only allow the intended target
    # metric for a numerical comparison.
    for label, record in (
        ("Tier 2", tier2),
        ("Tier 3a", tier3)
    ):

        if record["quantity"] != SUPPORTED_METRIC:
            issues.append(
                f"{label} lacks the supported "
                "retained-stock-change metric"
            )

        if record["pool"] != SUPPORTED_POOL:
            issues.append(
                f"{label} has an incompatible "
                "carbon pool"
            )

        if record["unit"] != SUPPORTED_UNIT:
            issues.append(
                f"{label} has an incompatible unit"
            )

    if issues:
        return {
            "status": "BLOCKED",
            "issues": issues,
            "percent_difference": None,
            "review_flag": None,
            "scientific_reconciliation_completed": False,
            "net_removal_calculated": False
        }

    a = float(tier2["value"])
    b = float(tier3["value"])

    # The relative percentage difference
    # is undefined when the Tier 2
    # reference value is zero and Tier 3a
    # is nonzero.
    if a == 0 and b != 0:
        return {
            "status": "BLOCKED",
            "issues": [
                "Tier 2 reference value is zero"
            ],
            "percent_difference": None,
            "review_flag": None,
            "scientific_reconciliation_completed": False,
            "net_removal_calculated": False
        }

    if a == 0 and b == 0:
        difference_percent = 0.0
    else:
        difference_percent = (
            abs(b - a) / abs(a) * 100.0
        )

    if not math.isfinite(difference_percent):
        raise ValueError(
            "Percentage difference is not finite"
        )

    review_flag = (
        "REVIEW"
        if difference_percent > threshold
        else "NO_FLAG"
    )

    return {
        "status": "SYNTHETIC_ARITHMETIC_ONLY",
        "issues": [],
        "percent_difference": difference_percent,
        "review_threshold_percent": float(threshold),
        "review_flag": review_flag,
        "scientific_reconciliation_completed": False,
        "net_removal_calculated": False
    }


# ==========================================
# 3. EXISTING MODEL DEMONSTRATION
# ==========================================

def build_existing_model_records():

    # Tier 2: living-biomass stock change
    growth = calculate_site_adjusted_growth(
        start_age_years=5,
        end_age_years=6,
        max_agb_kg=1000.0,
        growth_rate_per_year=0.10,
        shape_parameter=2.0,
        root_to_shoot_ratio=0.20,
        carbon_fraction=0.47,
        factors={
            "light": 0.95,
            "temperature": 1.00,
            "water": 0.85,
            "soil": 0.90,
            "stress": 0.90
        },
        growth_parameters_provenance=SYNTHETIC,
        factor_provenance=SYNTHETIC
    )

    # Tier 3a: photosynthetic productivity
    gpp = calculate_lue_gpp(
        par_mj_m2_day=8.0,
        fapar=0.60,
        epsilon_max_g_c_per_mj_apar=1.20,
        temperature_scalar=0.90,
        water_scalar=0.85,
        provenance=SYNTHETIC
    )

    npp = calculate_npp_from_gpp(
        gpp_g_c_m2_day=gpp["gpp_g_c_m2_day"],
        carbon_use_efficiency=0.50,
        provenance=SYNTHETIC
    )

    allocation = calculate_npp_allocation(
        daily_npp_g_c_m2=npp["npp_g_c_m2_day"],
        vegetation_area_m2=10.0,
        duration_days=365,
        allocation_fractions={
            "wood": 0.40,
            "foliage": 0.35,
            "roots": 0.25
        },
        provenance=SYNTHETIC
    )

    tier2 = {
        "value": growth["adjusted_co2_change_kg"],
        "quantity": (
            "annual_living_biomass_stock_change"
        ),
        "pool": "above_belowground_biomass",
        "unit": SUPPORTED_UNIT,
        "entity_id": "SYNTHETIC_TREE_001",
        "period_id": "AGE_5_TO_6",
        "provenance": SYNTHETIC
    }

    tier3 = {
        "value": allocation[
            "wood_co2_mass_equivalent_kg"
        ],
        "quantity": "wood_npp_allocation",
        "pool": "wood_production",
        "unit": "kg CO2/365 days",
        "entity_id": "SYNTHETIC_AREA_001",
        "period_id": "365_DAY_DEMO",
        "provenance": SYNTHETIC
    }

    return tier2, tier3


# ==========================================
# 4. MATCHED-METRIC ARITHMETIC EXAMPLE
# ==========================================

def make_matching_demo(value):

    # Manually constructed example values.
    # NOT derived from calibrated models.
    return {
        "value": value,
        "quantity": SUPPORTED_METRIC,
        "pool": SUPPORTED_POOL,
        "unit": SUPPORTED_UNIT,
        "entity_id": "ARITHMETIC_DEMO_001",
        "period_id": "SYNTHETIC_YEAR_1",
        "provenance": SYNTHETIC
    }


# ==========================================
# 5. MAIN DEMONSTRATION
# ==========================================

def main():

    print(
        "=== DAY 13: TIER 2 vs TIER 3a ==="
    )

    print("\nScientific status: NOT APPROVED")
    print("Inputs: SYNTHETIC")

    print("\n=== CASE 1: EXISTING MODEL OUTPUTS ===")

    tier2, tier3 = build_existing_model_records()

    print(
        "Tier 2 stock change:",
        round(tier2["value"], 2),
        "kg CO2/year"
    )

    print(
        "Tier 3a wood allocation:",
        round(tier3["value"], 2),
        "kg CO2 over 365 days"
    )

    result = reconcile_tiers(tier2, tier3)

    print("Reconciliation status:", result["status"])

    for issue in result["issues"]:
        print("Reason:", issue)

    print("Percentage difference: NOT CALCULATED")

    print(
        "\n=== CASE 2: MATCHED ARITHMETIC EXAMPLE ==="
    )

    a = make_matching_demo(100.0)
    b = make_matching_demo(120.0)

    result2 = reconcile_tiers(a, b)

    print("Synthetic Tier 2 value: 100")
    print("Synthetic Tier 3a value: 120")

    print(
        "Difference:",
        round(result2["percent_difference"], 2),
        "%"
    )

    print("Review flag:", result2["review_flag"])

    print(
        "\n=== CASE 3: LARGE DIFFERENCE ==="
    )

    c = make_matching_demo(145.0)

    result3 = reconcile_tiers(a, c)

    print(
        "Difference:",
        round(result3["percent_difference"], 2),
        "%"
    )

    print("Review flag:", result3["review_flag"])

    print("\nReview threshold: 30% (PROPOSED)")
    print("Scientific reconciliation: NOT COMPLETED")
    print("Net CO2 removal: NOT CALCULATED")

    print(
        "\nSUCCESS: Reconciliation logic "
        "demonstration completed"
    )


if __name__ == "__main__":
    main()
