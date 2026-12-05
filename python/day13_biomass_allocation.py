
"""
CARBON PLATFORM - DAY 13
STEP 4: NPP BIOMASS ALLOCATION

Purpose:
Allocate NPP carbon into:
- Wood
- Foliage
- Roots

Units:
NPP: g C/m2/day
Area: m2
Duration: days
Allocated carbon: kg C

IMPORTANT:
- Synthetic demonstration only
- No species-specific calibration
- Carbon allocation is NOT automatically
  retained carbon stock
- No atmospheric net CO2 removal
"""

import math

from day13_lue_gpp import (
    calculate_lue_gpp
)

from day13_npp_model import (
    calculate_npp_from_gpp
)


SYNTHETIC = "SYNTHETIC_TEST_ONLY"

ALLOCATION_POOLS = (
    "wood",
    "foliage",
    "roots"
)


# ==========================================
# 1. VALIDATE NUMERIC INPUTS
# ==========================================

def validate_number(value, name):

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

    return value


# ==========================================
# 2. ALLOCATE NPP CARBON
# ==========================================

def calculate_npp_allocation(
    *,
    daily_npp_g_c_m2,
    vegetation_area_m2,
    duration_days,
    allocation_fractions,
    provenance
):

    if provenance != SYNTHETIC:
        raise ValueError(
            "Only synthetic demonstration "
            "inputs are supported"
        )

    npp = validate_number(
        daily_npp_g_c_m2,
        "Daily NPP"
    )

    area = validate_number(
        vegetation_area_m2,
        "Vegetation area"
    )

    if npp < 0:
        raise ValueError(
            "Daily NPP cannot be negative"
        )

    if area <= 0:
        raise ValueError(
            "Vegetation area must be positive"
        )

    if (
        isinstance(duration_days, bool)
        or not isinstance(duration_days, int)
        or duration_days <= 0
    ):
        raise ValueError(
            "Duration must be a positive "
            "integer number of days"
        )

    if not isinstance(
        allocation_fractions, dict
    ):
        raise ValueError(
            "Allocation fractions must "
            "be a dictionary"
        )

    if set(allocation_fractions) != set(
        ALLOCATION_POOLS
    ):
        raise ValueError(
            "Allocation must contain exactly "
            "wood, foliage and roots"
        )

    fractions = {}

    for name in ALLOCATION_POOLS:

        value = validate_number(
            allocation_fractions[name],
            f"{name} allocation fraction"
        )

        if not 0 <= value <= 1:
            raise ValueError(
                f"{name} fraction must "
                "be between 0 and 1"
            )

        fractions[name] = value

    fraction_sum = math.fsum(
        fractions.values()
    )

    if not math.isclose(
        fraction_sum,
        1.0,
        rel_tol=0,
        abs_tol=1e-9
    ):
        raise ValueError(
            "Allocation fractions must "
            "sum to 1"
        )

    # ======================================
    # 3. TOTAL NPP CARBON OVER THE PERIOD
    # ======================================

    total_carbon_g = (
        npp * area * duration_days
    )

    total_carbon_kg = (
        total_carbon_g / 1000.0
    )

    # ======================================
    # 4. CARBON ALLOCATION
    # ======================================

    allocated = {
        name: total_carbon_kg * fraction
        for name, fraction in fractions.items()
    }

    allocated_total = math.fsum(
        allocated.values()
    )

    wood_carbon = allocated["wood"]

    # Molecular-mass conversion.
    # This is NOT an atmospheric removal
    # or verified stock-change estimate.
    wood_co2_mass_equivalent = (
        wood_carbon * 44.0 / 12.0
    )

    if not all(
        math.isfinite(value)
        for value in (
            total_carbon_kg,
            allocated_total,
            wood_co2_mass_equivalent
        )
    ):
        raise ValueError(
            "Calculation produced "
            "a non-finite result"
        )

    return {
        "status": "SYNTHETIC_DEMONSTRATION",
        "daily_npp_g_c_m2": npp,
        "vegetation_area_m2": area,
        "duration_days": duration_days,
        "fractions": fractions,
        "total_npp_carbon_kg_c": (
            total_carbon_kg
        ),
        "allocated_carbon_kg_c": allocated,
        "allocated_total_kg_c": (
            allocated_total
        ),
        "wood_carbon_kg_c": wood_carbon,
        "wood_co2_mass_equivalent_kg": (
            wood_co2_mass_equivalent
        ),
        "scientifically_approved": False,
        "calibrated": False,
        "retained_stock_change_calculated": False,
        "net_removal_calculated": False
    }


# ==========================================
# 5. SYNTHETIC DEMONSTRATION
# ==========================================

def main():

    print(
        "=== DAY 13: BIOMASS ALLOCATION ==="
    )

    print("\nScientific status: NOT APPROVED")
    print("Inputs: SYNTHETIC")

    # Step 1: Calculate GPP.
    gpp_result = calculate_lue_gpp(
        par_mj_m2_day=8.0,
        fapar=0.60,
        epsilon_max_g_c_per_mj_apar=1.20,
        temperature_scalar=0.90,
        water_scalar=0.85,
        provenance=SYNTHETIC
    )

    # Step 2: Calculate NPP.
    npp_result = calculate_npp_from_gpp(
        gpp_g_c_m2_day=(
            gpp_result["gpp_g_c_m2_day"]
        ),
        carbon_use_efficiency=0.50,
        provenance=SYNTHETIC
    )

    # Step 3: Allocate NPP.
    result = calculate_npp_allocation(
        daily_npp_g_c_m2=(
            npp_result["npp_g_c_m2_day"]
        ),
        vegetation_area_m2=10.0,
        duration_days=365,
        allocation_fractions={
            "wood": 0.40,
            "foliage": 0.35,
            "roots": 0.25
        },
        provenance=SYNTHETIC
    )

    print("\n=== INPUTS ===")

    print(
        "Daily NPP:",
        result["daily_npp_g_c_m2"],
        "g C/m2/day"
    )

    print(
        "Vegetation area:",
        result["vegetation_area_m2"],
        "m2"
    )

    print(
        "Duration:",
        result["duration_days"],
        "days"
    )

    print("\n=== TOTAL NPP CARBON ===")

    print(
        "Total carbon:",
        round(
            result["total_npp_carbon_kg_c"],
            6
        ),
        "kg C"
    )

    print("\n=== ALLOCATION RESULTS ===")

    for name, value in result[
        "allocated_carbon_kg_c"
    ].items():

        print(
            f"{name}: {value:.6f} kg C"
        )

    print("\n=== WOOD CARBON ===")

    print(
        "Wood carbon allocation:",
        round(
            result["wood_carbon_kg_c"],
            6
        ),
        "kg C"
    )

    print(
        "CO2 mass equivalent:",
        round(
            result[
                "wood_co2_mass_equivalent_kg"
            ],
            6
        ),
        "kg CO2"
    )

    print(
        "\nRetained carbon stock change: "
        "NOT CALCULATED"
    )

    print(
        "Net CO2 removal: NOT CALCULATED"
    )

    print(
        "\nSUCCESS: Biomass allocation "
        "demonstration completed"
    )


if __name__ == "__main__":
    main()
