
"""
CARBON PLATFORM - DAY 13
STEP 2: LIGHT-USE EFFICIENCY AND GPP

Purpose:
Calculate Gross Primary Productivity (GPP)
from absorbed photosynthetically active
radiation (APAR).

APAR = PAR * fAPAR

GPP = APAR * epsilon_max
      * temperature_scalar
      * water_scalar

INPUT UNITS:
PAR: MJ / m2 / day
fAPAR: fraction between 0 and 1
epsilon_max: g C / MJ APAR
temperature_scalar: 0 to 1
water_scalar: 0 to 1

OUTPUT UNITS:
GPP: g C / m2 / day

Scientific restrictions:
- Synthetic demonstration only
- Not calibrated for any species
- Does not calculate NPP
- Does not calculate annual CO2 removal
- Total solar radiation must not be
  passed directly as PAR
"""

import math


SYNTHETIC = "SYNTHETIC_TEST_ONLY"


# ==========================================
# 1. NUMERIC VALIDATION
# ==========================================

def validate_number(
    value,
    name,
    minimum=0.0,
    maximum=None
):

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

    if value < minimum:
        raise ValueError(
            f"{name} must be >= {minimum}"
        )

    if maximum is not None and value > maximum:
        raise ValueError(
            f"{name} must be <= {maximum}"
        )

    return value


# ==========================================
# 2. CALCULATE LIGHT-USE EFFICIENCY
# ==========================================

def calculate_lue_gpp(
    *,
    par_mj_m2_day,
    fapar,
    epsilon_max_g_c_per_mj_apar,
    temperature_scalar,
    water_scalar,
    provenance
):

    # Restrict the prototype to
    # explicitly synthetic inputs.
    if provenance != SYNTHETIC:
        raise ValueError(
            "Only synthetic demonstration "
            "inputs are supported"
        )

    par = validate_number(
        par_mj_m2_day,
        "PAR"
    )

    absorbed_fraction = validate_number(
        fapar,
        "fAPAR",
        minimum=0.0,
        maximum=1.0
    )

    epsilon = validate_number(
        epsilon_max_g_c_per_mj_apar,
        "Maximum GPP light-use efficiency"
    )

    if epsilon <= 0:
        raise ValueError(
            "Maximum GPP light-use efficiency "
            "must be greater than zero"
        )

    temperature = validate_number(
        temperature_scalar,
        "Temperature scalar",
        minimum=0.0,
        maximum=1.0
    )

    water = validate_number(
        water_scalar,
        "Water scalar",
        minimum=0.0,
        maximum=1.0
    )

    # ======================================
    # 3. ABSORBED RADIATION
    # ======================================

    apar = par * absorbed_fraction

    # ======================================
    # 4. EFFECTIVE GPP EFFICIENCY
    # ======================================

    effective_epsilon = (
        epsilon * temperature * water
    )

    # ======================================
    # 5. GROSS PRIMARY PRODUCTIVITY
    # ======================================

    gpp_g_c_m2_day = (
        apar * effective_epsilon
    )

    if not all(
        math.isfinite(value)
        for value in (
            apar,
            effective_epsilon,
            gpp_g_c_m2_day
        )
    ):
        raise ValueError(
            "Calculation produced "
            "a non-finite result"
        )

    return {
        "status": "SYNTHETIC_DEMONSTRATION",
        "par_mj_m2_day": par,
        "fapar": absorbed_fraction,
        "apar_mj_m2_day": apar,
        "epsilon_max_g_c_per_mj_apar": epsilon,
        "effective_epsilon_g_c_per_mj_apar": (
            effective_epsilon
        ),
        "gpp_g_c_m2_day": gpp_g_c_m2_day,
        "gpp_kg_c_m2_day": (
            gpp_g_c_m2_day / 1000.0
        ),
        "provenance": provenance,
        "scientifically_approved": False,
        "calibrated": False,
        "npp_calculated": False,
        "net_removal_calculated": False
    }


# ==========================================
# 6. SYNTHETIC DEMONSTRATION
# ==========================================

def main():

    print(
        "=== DAY 13: LIGHT-USE EFFICIENCY ==="
    )

    print("\nScientific status: NOT APPROVED")
    print("Inputs: SYNTHETIC")

    # Fictional demonstration inputs.
    # NOT measured for any actual district.
    result = calculate_lue_gpp(
        par_mj_m2_day=8.0,
        fapar=0.60,
        epsilon_max_g_c_per_mj_apar=1.20,
        temperature_scalar=0.90,
        water_scalar=0.85,
        provenance=SYNTHETIC
    )

    print("\n=== SYNTHETIC INPUTS ===")

    print(
        "PAR:",
        result["par_mj_m2_day"],
        "MJ/m2/day"
    )

    print("fAPAR:", result["fapar"])

    print(
        "Maximum GPP efficiency:",
        result["epsilon_max_g_c_per_mj_apar"],
        "g C/MJ"
    )

    print("Temperature scalar: 0.90")
    print("Water scalar: 0.85")

    print("\n=== ABSORBED LIGHT ===")

    print(
        "APAR:",
        round(result["apar_mj_m2_day"], 4),
        "MJ/m2/day"
    )

    print("\n=== LIGHT-USE EFFICIENCY ===")

    print(
        "Effective efficiency:",
        round(
            result[
                "effective_epsilon_g_c_per_mj_apar"
            ],
            4
        ),
        "g C/MJ"
    )

    print("\n=== GROSS PRIMARY PRODUCTIVITY ===")

    print(
        "Daily GPP:",
        round(result["gpp_g_c_m2_day"], 4),
        "g C/m2/day"
    )

    print(
        "Daily GPP:",
        round(result["gpp_kg_c_m2_day"], 7),
        "kg C/m2/day"
    )

    print("\nNPP: NOT CALCULATED")
    print("Annual net CO2 removal: NOT CALCULATED")

    print(
        "\nSUCCESS: LUE and GPP "
        "demonstration completed"
    )


if __name__ == "__main__":
    main()
